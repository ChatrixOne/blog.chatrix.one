#!/usr/bin/env python3
"""Make the blog's people act on the fake chatrix.one (NUC CT 140, user audit).
Run with /srv/blog-screens/venv/bin/python (slixmpp, slixmpp-omemo, oldmemo).

  seed.py avatar <user>                    publish avatars/<user>.jpg (and a nickname)
  seed.py omemo <user>                     log in once so the OMEMO keys exist
  seed.py forget <user>                    remove every published OMEMO device (old browsers);
                                           "omemo <user>" then publishes the kept one again
  seed.py online <user> <seconds> [<room jid>]
                                           stay online (at most 300 s; run it in the background)
  seed.py say <user> <to> <text>           send one OMEMO-encrypted message
      <to> = name (ivan) for a chat, or room:<room jid> for a group chat
  seed.py join <user> <room jid>           join a group chat once (no message)
  seed.py roomavatar <user> <room jid>     set avatars/room-mountain.jpg as the group's
                                           picture (<user> must be an owner of the room)
  seed.py group <owner> <room jid> <title> <member> [member ...]
                                           create a private group (members only, not
                                           anonymous: OMEMO works), add the members and
                                           send each a direct invitation
  seed.py file <user> <to> <path>          send a photo or voice message, OMEMO-encrypted
                                           (aesgcm:// link, as Conversations does)
  seed.py mark <user> <name> received|displayed
                                           delivery receipt or read marker for the LAST
                                           message <name> sent to <user>
  seed.py call <user> <name> ring|stop     ring <name> with an audio call (Jingle Message
                                           Initiation propose), or take it back
  seed.py react <user> <name> <emojis>     react in the chat with <name> to the LAST message
                                           <name> sent there (found in <user>'s archive);
                                           emojis space-separated, "" takes them back

Reactions only in one-to-one chats: in group chats Conversations needs occupant
ids (XEP-0421, ejabberd mod_muc_occupantid), which the real chatrix.one does not
enable, so this test server does not either.

Each person keeps ONE OMEMO device (state in /srv/blog-screens/omemo/<user>.json),
so the phone sees the same key every time, as with a real person. Maria never
gets a bot device: OMEMO is refused for her (the phone is her only device).
"""
import asyncio
import hashlib
import json
import os
import ssl
import sys
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, FrozenSet, Optional

import slixmpp
from slixmpp import JID
from slixmpp.plugins import register_plugin
from oldmemo import oldmemo
from omemo import SessionManager
from omemo.storage import Just, Maybe, Nothing, Storage
from omemo.types import DeviceInformation, JSONType
from slixmpp_omemo import XEP_0384

DOMAIN = "chatrix.one"
HOME = "/srv/blog-screens"
HERE = os.path.dirname(os.path.abspath(__file__))
PEOPLE = {"maria": "Maria", "ivan": "Ivan", "elena": "Elena", "georgi": "Georgi", "petar": "Petar"}
ROOM_MEMBERS = ["maria", "ivan", "elena", "georgi"]  # who reads the group chat
TIMEOUT = 90  # seconds for any one command


class JSONStorage(Storage):
    def __init__(self, path: str) -> None:
        super().__init__()
        self.path = path
        self.data: Dict[str, JSONType] = {}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self.data = json.load(f)

    def _save(self) -> None:
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f)
        os.replace(tmp, self.path)

    async def _load(self, key: str) -> Maybe[JSONType]:
        return Just(self.data[key]) if key in self.data else Nothing()

    async def _store(self, key: str, value: JSONType) -> None:
        self.data[key] = value
        self._save()

    async def _delete(self, key: str) -> None:
        self.data.pop(key, None)
        self._save()


class Omemo(XEP_0384):
    default_config = {"fallback_message": "This message is OMEMO encrypted.",
                      "json_file": None}

    def plugin_init(self) -> None:
        self._storage = JSONStorage(self.json_file)
        super().plugin_init()

    @property
    def storage(self) -> Storage:
        return self._storage

    @property
    def _btbv_enabled(self) -> bool:
        return True  # like Conversations: trust new keys until verified

    async def _devices_blindly_trusted(self, blindly_trusted: FrozenSet[DeviceInformation],
                                       identifier: Optional[str]) -> None:
        pass

    async def _prompt_manual_trust(self, manually_trusted: FrozenSet[DeviceInformation],
                                   identifier: Optional[str]) -> None:
        sm = await self.get_session_manager()
        for d in manually_trusted:
            await sm.set_trust(d.bare_jid, d.identity_key, "BLINDLY_TRUSTED")


register_plugin(Omemo)

# The library also publishes keys for OMEMO 2, which Conversations does not. The
# webchat prefers OMEMO 2, rejects this library's keys for it ("Invalid signature",
# Converse.js 14.0.0) and then silently leaves the person out. So: only the format
# that Conversations uses.
_create = SessionManager.create.__func__


async def _legacy_only(cls, backends, *args, **kwargs):
    return await _create(cls, [b for b in backends if b.namespace == oldmemo.NAMESPACE],
                         *args, **kwargs)


SessionManager.create = classmethod(_legacy_only)
_update = SessionManager.update_device_list


async def _update_legacy_only(self, namespace, *args, **kwargs):
    if namespace == oldmemo.NAMESPACE:  # others (the webchat) publish both lists
        await _update(self, namespace, *args, **kwargs)


SessionManager.update_device_list = _update_legacy_only


def password(user: str) -> str:
    with open(f"{HOME}/accounts") as f:
        for line in f:
            u, _, p = line.strip().partition(" ")
            if u == user:
                return p
    sys.exit(f"no account {user}")


class Person(slixmpp.ClientXMPP):
    def __init__(self, user: str, task, omemo: bool, resource: str = "seed") -> None:
        super().__init__(f"{user}@{DOMAIN}/{resource}", password(user))
        self.user, self.task, self.error = user, task, None
        # loopback test server with a self-signed certificate
        self.ssl_context.check_hostname = False
        import ssl
        self.ssl_context.verify_mode = ssl.CERT_NONE
        for p in ("xep_0030", "xep_0045", "xep_0054", "xep_0060", "xep_0084", "xep_0163", "xep_0172",
                  "xep_0199", "xep_0249", "xep_0280", "xep_0313", "xep_0334", "xep_0359", "xep_0363",
                  "xep_0444", "xep_0454"):
            self.register_plugin(p)
        # slixmpp says "bot" by default, and Gajim then shows a robot next to the name
        self["xep_0030"].del_identity(category="client", itype="bot")
        self["xep_0030"].add_identity(category="client", itype="phone", name="Conversations")
        if omemo:
            os.makedirs(f"{HOME}/omemo", exist_ok=True)
            self.register_plugin("xep_0384", {"json_file": f"{HOME}/omemo/{user}.json"},
                                 module=sys.modules[__name__])
        self.add_event_handler("session_start", self.start)

    async def start(self, _event: Any) -> None:
        try:
            print("  session started", file=sys.stderr)
            self.send_presence()
            await self.get_roster(timeout=30)
            await self.task(self)
        except Exception as e:  # report, but always disconnect
            self.error = e
        finally:
            self.disconnect()


async def publish_avatar(p: Person) -> None:
    path = os.path.join(HERE, "avatars", f"{p.user}.jpg")
    if os.path.exists(path):
        with open(path, "rb") as f:
            data = f.read()
        if len(data) > 200_000:
            raise ValueError("avatar over 200 KB")
        print("  avatar data", file=sys.stderr)
        await p.plugin["xep_0084"].publish_avatar(data, timeout=30)
        print("  avatar metadata", file=sys.stderr)
        await p.plugin["xep_0084"].publish_avatar_metadata([{
            "id": hashlib.sha1(data).hexdigest(), "type": "image/jpeg",
            "bytes": str(len(data)), "width": "256", "height": "256"}], timeout=30)
    print("  nickname", file=sys.stderr)
    await p.plugin["xep_0172"].publish_nick(PEOPLE[p.user], timeout=30)


async def room_avatar(p: Person, room: str) -> None:
    with open(os.path.join(HERE, "avatars", "room-mountain.jpg"), "rb") as f:
        data = f.read()
    vcard = p.plugin["xep_0054"].make_vcard()
    vcard["PHOTO"]["TYPE"] = "image/jpeg"
    vcard["PHOTO"]["BINVAL"] = data
    iq = p.make_iq_set(ito=JID(room))
    iq.append(vcard)
    await iq.send(timeout=30)


async def omemo_ready(p: Person) -> None:
    await p.plugin["xep_0384"].get_session_manager()
    # the device list and key bundle are published in the background: give
    # them time before disconnecting, or other people cannot encrypt to us
    await asyncio.sleep(15)


async def delete_nodes(p: Person, *nodes: str) -> None:
    for node in nodes:
        try:
            await p.plugin["xep_0060"].delete_node(p.boundjid.bare, node)
        except slixmpp.exceptions.IqError as e:
            if e.condition != "item-not-found":
                raise


async def send(p: Person, to: str, text: str) -> None:
    sm = await p.plugin["xep_0384"].get_session_manager()
    if to.startswith("room:"):
        room = JID(to[5:])
        await p.plugin["xep_0045"].join_muc_wait(room, PEOPLE[p.user], maxstanzas=0)
        recipients = {JID(f"{u}@{DOMAIN}") for u in ROOM_MEMBERS if u != p.user}
        mto, mtype = room, "groupchat"
    else:
        recipients = {JID(f"{to}@{DOMAIN}")}
        mto, mtype = JID(f"{to}@{DOMAIN}"), "chat"
    await p.plugin["xep_0384"].refresh_device_lists(recipients, force_download=True)
    # Blind trust before verification, as Conversations does: the library leaves
    # keys of other bots UNDECIDED and then refuses to encrypt to them.
    for r in recipients:
        for d in await sm.get_device_information(r.bare):
            if d.trust_level_name == "UNDECIDED":
                await sm.set_trust(d.bare_jid, d.identity_key, "BLINDLY_TRUSTED")
    msg = p.make_message(mto=mto, mtype=mtype, mbody=text)
    msg["id"] = str(uuid.uuid4())  # the id others react to
    enc, errors = await p.plugin["xep_0384"].encrypt_message(msg, recipients)
    if enc is None:
        raise RuntimeError(f"nothing to send: {errors}")
    enc["to"], enc["type"], enc["id"] = mto, mtype, msg["id"]
    enc.send()
    await asyncio.sleep(2)  # let it leave before we disconnect
    del sm


async def group(p: Person, room: str, title: str, members: list) -> None:
    muc = p.plugin["xep_0045"]
    await muc.join_muc_wait(JID(room), PEOPLE[p.user], maxstanzas=0)
    form = await muc.get_room_config(room, timeout=30)
    want = {"muc#roomconfig_roomname": title, "muc#roomconfig_persistentroom": True,
            "muc#roomconfig_membersonly": True, "muc#roomconfig_whois": "anyone",
            "muc#roomconfig_publicroom": False, "muc#roomconfig_allowinvites": False,
            "mam": True}
    have = set(form.get_fields())
    form.set_values({k: v for k, v in want.items() if k in have})
    form["type"] = "submit"
    await muc.set_room_config(room, form, timeout=30)
    for m in members:
        await muc.set_affiliation(room, "member", jid=JID(f"{m}@{DOMAIN}"), timeout=30)
    for m in members:
        p.plugin["xep_0249"].send_invitation(JID(f"{m}@{DOMAIN}"), JID(room))
    print(f"  {room}: {title!r}, members {' '.join(members)}", file=sys.stderr)
    await asyncio.sleep(2)


MAX_FILE = 10_000_000  # the server allows 20 MB; our photos and voice are far below
TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
         ".webp": "image/webp", ".m4a": "audio/mp4", ".opus": "audio/ogg"}


async def send_file(p: Person, to: str, path: str) -> None:
    src = Path(path)
    ctype = TYPES.get(src.suffix.lower())
    if ctype is None:
        raise ValueError(f"unknown file type {src.suffix}")
    if not 0 < src.stat().st_size <= MAX_FILE:
        raise ValueError(f"file size not in 1..{MAX_FILE}")
    payload, fragment = p.plugin["xep_0454"].encrypt(filename=src)
    name = uuid.uuid4().hex + src.suffix.lower()
    slot = await p.plugin["xep_0363"].request_slot(
        JID(f"upload.{DOMAIN}"), name, len(payload), ctype, timeout=30)
    put, get = slot["http_upload_slot"]["put"]["url"], slot["http_upload_slot"]["get"]["url"]
    # upload.chatrix.one is the REAL server from inside this container: send the
    # bytes to the local test server, with the slot's host name in the header
    host = put.split("/")[2]
    if host.split(":")[0] != f"upload.{DOMAIN}":
        raise ValueError(f"unexpected upload host {host}")
    req = urllib.request.Request("https://127.0.0.1:5443/" + put.split("/", 3)[3], data=payload,
                                 method="PUT", headers={"Host": host, "Content-Type": ctype})
    ctx = ssl.create_default_context()
    ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE  # self-signed test server
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        if r.status not in (200, 201):
            raise RuntimeError(f"upload: HTTP {r.status}")
    await send(p, to, p.plugin["xep_0454"].format_url(get, fragment))


async def last_from(p: Person, other: JID) -> str:
    """Id of the last real message (not a reaction or marker) <other> sent to us."""
    async for m in p.plugin["xep_0313"].iterate(with_jid=other, reverse=True, total=20):
        fwd = m["mam_result"]["forwarded"]["stanza"]
        if fwd["from"].bare == other.bare and fwd["id"] and fwd.xml.find(
                "{urn:xmpp:reactions:0}reactions") is None and (
                fwd["body"] or fwd.xml.find("{eu.siacs.conversations.axolotl}encrypted") is not None):
            return fwd["id"]
    raise RuntimeError(f"no message from {other} in the archive")


async def mark(p: Person, name: str, kind: str) -> None:
    other = JID(f"{name}@{DOMAIN}")
    target = await last_from(p, other)
    ns = {"received": "urn:xmpp:receipts", "displayed": "urn:xmpp:chat-markers:0"}[kind]
    msg = p.make_message(mto=other, mtype="chat")
    msg.append(ET.Element(f"{{{ns}}}{kind}", {"id": target}))
    msg.send()
    print(f"  {kind} for {target}", file=sys.stderr)
    await asyncio.sleep(2)


CALL_IDS = f"{HOME}/runs/calls"


async def call(p: Person, name: str, action: str) -> None:
    other = JID(f"{name}@{DOMAIN}")
    os.makedirs(CALL_IDS, exist_ok=True)
    idfile = f"{CALL_IDS}/{p.user}-{name}"
    jmi = "urn:xmpp:jingle-message:0"
    msg = p.make_message(mto=other, mtype="chat")
    if action == "ring":
        sid = uuid.uuid4().hex
        with open(idfile, "w") as f:
            f.write(sid)
        prop = ET.SubElement(msg.xml, f"{{{jmi}}}propose", {"id": sid})
        ET.SubElement(prop, "{urn:xmpp:jingle:apps:rtp:1}description", {"media": "audio"})
    else:
        with open(idfile) as f:
            sid = f.read().strip()
        ET.SubElement(msg.xml, f"{{{jmi}}}retract", {"id": sid})
    ET.SubElement(msg.xml, "{urn:xmpp:hints}store")
    msg.send()
    print(f"  call {action} {sid}", file=sys.stderr)
    await asyncio.sleep(2)


async def react(p: Person, name: str, emojis: list) -> None:
    other = JID(f"{name}@{DOMAIN}")
    target = await last_from(p, other)
    p.plugin["xep_0444"].send_reactions(other, target, emojis, mtype="chat")
    print(f"  reacted {' '.join(emojis) or '(none)'} to {target}", file=sys.stderr)
    await asyncio.sleep(2)


def run(user: str, task, omemo: bool, resource: str = "seed", timeout: int = TIMEOUT) -> None:
    p = Person(user, task, omemo, resource)
    p.connect(host="127.0.0.1", port=5322)
    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(asyncio.wait_for(p.disconnected, timeout))
    except asyncio.TimeoutError:
        sys.exit(f"{user}: timed out after {timeout} s")
    if p.error:
        sys.exit(f"{user}: {repr(p.error)[:300]}")
    print(f"{user}: ok")


def main(a) -> int:
    if len(a) < 2 or a[1] not in PEOPLE:
        sys.exit(__doc__)
    cmd, user = a[0], a[1]
    if cmd != "avatar" and user == "maria":
        sys.exit("maria is the phone: no bot OMEMO device for her")
    if cmd == "avatar":
        run(user, publish_avatar, omemo=False)
    elif cmd == "omemo":
        run(user, omemo_ready, omemo=True)
    elif cmd == "forget":
        run(user, lambda p: delete_nodes(p, oldmemo.NAMESPACE + ".devicelist", "urn:xmpp:omemo:2:devices",
                                         "urn:xmpp:omemo:2:bundles"), omemo=False)
    elif cmd == "online" and len(a) in (3, 4) and a[2].isdigit() and int(a[2]) <= 300:
        # own resource: the same one as "say" would be disconnected by it
        async def online(p: Person) -> None:
            if len(a) == 4:
                await p.plugin["xep_0045"].join_muc_wait(JID(a[3]), PEOPLE[user], maxstanzas=0)
            await asyncio.sleep(int(a[2]))
        run(user, online, omemo=False, resource="phone", timeout=int(a[2]) + 30)
    elif cmd == "say" and len(a) == 4:
        run(user, lambda p: send(p, a[2], a[3]), omemo=True)
    elif cmd == "join" and len(a) == 3:
        run(user, lambda p: p.plugin["xep_0045"].join_muc_wait(JID(a[2]), PEOPLE[user], maxstanzas=0),
            omemo=False)
    elif cmd == "group" and len(a) >= 5 and all(m in PEOPLE for m in a[4:]):
        run(user, lambda p: group(p, a[2], a[3], a[4:]), omemo=False)
    elif cmd == "file" and len(a) == 4:
        run(user, lambda p: send_file(p, a[2], a[3]), omemo=True)
    elif cmd == "mark" and len(a) == 4 and a[2] in PEOPLE and a[3] in ("received", "displayed"):
        run(user, lambda p: mark(p, a[2], a[3]), omemo=False)
    elif cmd == "call" and len(a) == 4 and a[2] in PEOPLE and a[3] in ("ring", "stop"):
        run(user, lambda p: call(p, a[2], a[3]), omemo=False)
    elif cmd == "react" and len(a) == 4 and a[2] in PEOPLE:
        run(user, lambda p: react(p, a[2], a[3].split()), omemo=False)
    elif cmd == "roomavatar" and len(a) == 3:
        run(user, lambda p: room_avatar(p, a[2]), omemo=False)
    else:
        sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
