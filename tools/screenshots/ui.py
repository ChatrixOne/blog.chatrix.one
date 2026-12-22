#!/usr/bin/env python3
"""Drive Conversations or Chatrix.One (APP=one.chatrix.app) on a blog emulator (NUC CT 140, user audit), one step per call.
Based on the app audit's ui.py (conversations/notes/audit/ct/ui.py).

  ui.py dump                        list visible texts / ids / descriptions
  ui.py tap <text|id|desc> [n]      tap the n-th match (exact, then substring)
  ui.py wait <text|id|desc> [sec]   wait until it appears (default 30 s)
  ui.py type <text>                 type into the focused field
  ui.py key <BACK|ENTER|HOME|...>   press a key
  ui.py shot <name>                 full-size PNG for the blog + 360 px preview
  ui.py open                        start (or bring up) Conversations
  ui.py login <user>                log in as <user>@chatrix.one, accept the test cert
  ui.py say <chat name> <text>      send text as the phone's owner (any language, emoji)
Which phone: env SER (default emulator-5554). Exit 1 if not found.
"""
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ADB = "/srv/android/sdk/platform-tools/adb"
SER = os.environ.get("SER", "emulator-5554")
OUT = "/srv/blog-screens/runs/shots"
# which app to drive: Conversations (default) or Chatrix.One (APP=one.chatrix.app)
APP = os.environ.get("APP", "eu.siacs.conversations")
APP_NAMES = ("Conversations", "Chatrix.One")
DOMAIN = "chatrix.one"
MAX_XML = 5_000_000  # a UI dump is ~50 KB; refuse anything absurd


def adb(*args, check=True):
    return subprocess.run([ADB, "-s", SER, *args], capture_output=True, text=True,
                          check=check, timeout=60).stdout


def nodes():
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml", check=False)
    xml = adb("shell", "cat", "/sdcard/ui.xml", check=False)[:MAX_XML]
    start = xml.find("<?xml")
    if start < 0:
        return []
    root = ET.fromstring(xml[start:xml.rfind(">") + 1])
    out = []
    for n in root.iter("node"):
        b = re.findall(r"\d+", n.get("bounds", ""))
        if len(b) == 4:
            x1, y1, x2, y2 = map(int, b)
            out.append({"text": n.get("text", ""), "desc": n.get("content-desc", ""),
                        "id": n.get("resource-id", "").split("/")[-1],
                        "x": (x1 + x2) // 2, "y": (y1 + y2) // 2})
    return out


def nodes_clear():
    """nodes(), after pressing "Wait" on the slow emulator's own System UI ANR dialog.
    An ANR dialog about the app itself is left alone."""
    ns = nodes()
    for _ in range(3):
        title = " ".join(n["text"] for n in ns if n["id"] == "alertTitle")
        wait_btn = [n for n in ns if n["id"] == "aerr_wait"]
        # any language: the dialog is about the system unless it names the app
        if not wait_btn or any(a in title for a in APP_NAMES):
            return ns
        print(f"(emulator busy: {title!r}, pressing Wait)")
        adb("shell", "input", "tap", str(wait_btn[0]["x"]), str(wait_btn[0]["y"]))
        time.sleep(3)
        ns = nodes()
    return ns


def find(what):
    ns = nodes_clear()
    exact = [n for n in ns if what in (n["text"], n["desc"], n["id"])]
    if exact:
        return exact
    w = what.lower()
    return [n for n in ns if w in n["text"].lower() or w in n["desc"].lower()]


def tap(what, index=0):
    found = find(what)
    if len(found) <= index:
        print(f"NOT FOUND: {what}")
        return False
    n = found[index]
    adb("shell", "input", "tap", str(n["x"]), str(n["y"]))
    time.sleep(1.5)
    print(f"tapped {what!r} at {n['x']},{n['y']}")
    return True


def wait(what, seconds=30):
    end = time.time() + seconds
    while time.time() < end:
        if find(what):
            print(f"seen {what!r}")
            return True
        time.sleep(2)
    print(f"NOT SEEN after {seconds} s: {what}")
    return False


def type_text(text):
    # adb input text needs spaces as %s and shell specials escaped
    safe = re.sub(r"([\\'\"`$&|;<>()?*\[\]{}!#~])", r"\\\1", text).replace(" ", "%s")
    adb("shell", "input", "text", safe)


def shot(name):
    if not re.fullmatch(r"[a-z0-9-]{1,60}", name):
        sys.exit("shot name: a-z 0-9 - only")
    os.makedirs(OUT, exist_ok=True)
    png = subprocess.run([ADB, "-s", SER, "exec-out", "screencap", "-p"],
                         capture_output=True, timeout=60, check=True).stdout
    full, small = f"{OUT}/{name}.png", f"{OUT}/{name}.small.png"
    with open(full, "wb") as f:
        f.write(png)
    subprocess.run(["convert", full, "-resize", "360x", small], check=True, timeout=60)
    print(full)


def login(user):
    pw = None
    with open("/srv/blog-screens/accounts") as f:
        for line in f:
            u, _, p = line.strip().partition(" ")
            if u == user:
                pw = p
    if not pw:
        sys.exit(f"no account {user}")
    adb("shell", "monkey", "-p", APP, "-c", "android.intent.category.LAUNCHER", "1")
    # by id, so it works in every language (Conversations and Chatrix.One alike)
    wait("use_existing", 60)
    tap("use_existing")
    wait("account_jid", 20)
    tap("account_jid")
    type_text(f"{user}@{DOMAIN}")
    tap("account_password")
    type_text(pw)
    adb("shell", "input", "keyevent", "BACK")  # close the keyboard
    tap("save_button") or tap("Next")
    # self-signed test certificate: Conversations asks once (MemorizingTrustManager)
    for _ in range(15):
        time.sleep(2)
        if find("Always") and tap("Always"):
            break
        if not find("save_button") and not find("account_password"):
            break
    print("login steps done")


def say(chat, text):
    """Maria sends text in a chat, in any language: `adb input text` cannot type
    Cyrillic or emoji, so the text is shared into the app (Android's share
    sheet API), which puts it in the chat's message box; then Send is tapped."""
    if not 0 < len(text) <= 2000:
        sys.exit("say: text length 1..2000")
    adb("shell", "am", "start", "-a", "android.intent.action.SEND", "-t", "text/plain",
        "--es", "android.intent.extra.TEXT", "'" + text.replace("'", "'\\''") + "'",
        "-n", f"{APP}/eu.siacs.conversations.ui.ShareWithActivity")
    if not wait(chat, 20) or not tap(chat):
        return False
    if not wait("textSendButton", 20):
        return False
    box = [n for n in nodes_clear() if n["id"] == "text_input"]
    if not box or box[0]["text"] != text:
        print(f"say: message box holds {box[0]['text'] if box else None!r}, not sent")
        return False
    if not tap("textSendButton"):
        return False
    # first message in a group: the app asks to confirm the members' keys (Done)
    time.sleep(2)
    if find("Trust OMEMO") or any(n["id"] == "save_button" for n in nodes_clear()):
        tap("save_button")
    return True


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd, ok = a[0], True
    if cmd == "dump":
        for n in nodes():
            if n["text"] or n["desc"] or n["id"]:
                print(f"{n['x']:4},{n['y']:4} id={n['id']!s:28} text={n['text'][:50]!r} "
                      f"desc={n['desc'][:40]!r}")
    elif cmd == "tap":
        ok = tap(a[1], int(a[2]) if len(a) > 2 else 0)
    elif cmd == "wait":
        ok = wait(a[1], int(a[2]) if len(a) > 2 else 30)
    elif cmd == "type":
        type_text(a[1])
    elif cmd == "key":
        adb("shell", "input", "keyevent", a[1])
    elif cmd == "shot":
        shot(a[1])
    elif cmd == "open":
        adb("shell", "monkey", "-p", APP, "-c", "android.intent.category.LAUNCHER", "1")
        time.sleep(8)
    elif cmd == "say":
        ok = say(a[1], a[2])
    elif cmd == "login":
        login(a[1])
    else:
        sys.exit(__doc__)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
