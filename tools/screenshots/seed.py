#!/usr/bin/env python3
"""Make the blog's people act on the fake chatrix.one (NUC CT 140, user audit).
Run with /srv/blog-screens/venv/bin/python (slixmpp, slixmpp-omemo, oldmemo).

  seed.py avatar <user>                    publish avatars/<user>.jpg (and a nickname)
  seed.py omemo <user>                     log in once so the OMEMO keys exist
  seed.py say <user> <to> <text>           send one OMEMO-encrypted message
      <to> = name (ivan) for a chat, or room:<room jid> for a group chat
  seed.py join <user> <room jid>           join a group chat once (no message)
  seed.py roomavatar <user> <room jid>     set avatars/room-mountain.jpg as the group's
                                           picture (<user> must be an owner of the room)

Each person keeps ONE OMEMO device (state in /srv/blog-screens/omemo/<user>.json),
so the phone sees the same key every time, as with a real person. Maria never
gets a bot device: OMEMO is refused for her (the phone is her only device).
"""
import asyncio
import hashlib
import json
import os
import sys
from typing import Any, Dict, FrozenSet, Optional

import slixmpp
from slixmpp import JID
from slixmpp.plugins import register_plugin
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


def password(user: str) -> str:
    with open(f"{HOME}/accounts") as f:
        for line in f:
            u, _, p = line.strip().partition(" ")
            if u == user:
                return p
    sys.exit(f"no account {user}")


class Person(slixmpp.ClientXMPP):
    def __init__(self, user: str, task, omemo: bool) -> None:
        super().__init__(f"{user}@{DOMAIN}/seed", password(user))
        self.user, self.task, self.error = user, task, None
        # loopback test server with a self-signed certificate
        self.ssl_context.check_hostname = False
        import ssl
        self.ssl_context.verify_mode = ssl.CERT_NONE
        for p in ("xep_0030", "xep_0045", "xep_0054", "xep_0060", "xep_0084", "xep_0163", "xep_0172",
                  "xep_0199", "xep_0280", "xep_0334", "xep_0359"):
            self.register_plugin(p)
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
    enc, errors = await p.plugin["xep_0384"].encrypt_message(msg, recipients)
    if enc is None:
        raise RuntimeError(f"nothing to send: {errors}")
    enc["to"], enc["type"] = mto, mtype
    enc.send()
    await asyncio.sleep(2)  # let it leave before we disconnect
    del sm


def run(user: str, task, omemo: bool) -> None:
    p = Person(user, task, omemo)
    p.connect(host="127.0.0.1", port=5322)
    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(asyncio.wait_for(p.disconnected, TIMEOUT))
    except asyncio.TimeoutError:
        sys.exit(f"{user}: timed out after {TIMEOUT} s")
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
    elif cmd == "say" and len(a) == 4:
        run(user, lambda p: send(p, a[2], a[3]), omemo=True)
    elif cmd == "join" and len(a) == 3:
        run(user, lambda p: p.plugin["xep_0045"].join_muc_wait(JID(a[2]), PEOPLE[user], maxstanzas=0),
            omemo=False)
    elif cmd == "roomavatar" and len(a) == 3:
        run(user, lambda p: room_avatar(p, a[2]), omemo=False)
    else:
        sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
