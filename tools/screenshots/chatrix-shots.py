#!/usr/bin/env python3
"""Screenshots of the Chatrix.One app post blocks (NUC CT 140, user audit).
Run after chatrix-session.sh <lang> and chatrix-scene.py <lang>.

  chatrix-shots.py en|bg [block ...]     default: all blocks, in the order below

Each block makes <lang>-<NN>-<name>-light.png and -dark.png in runs/shots/cx/
(motion blocks: .webp, animated). Blocks change the chats (reactions, read
markers, background), so the order matters: run all of them on a fresh scene.
"""
import os
import re
import subprocess
import sys
import time

os.environ.setdefault("APP", "one.chatrix.app")
import ui  # noqa: E402  (reads APP and SER at import)

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = "/srv/blog-screens"
PY = f"{HOME}/venv/bin/python"
OUT = f"{HOME}/runs/shots/cx"
APP = os.environ["APP"]
PREFS = f"/data/data/{APP}/shared_prefs/{APP}_preferences.xml"

sys.path.insert(0, HERE)
from importlib import import_module  # noqa: E402
SCENE = import_module("chatrix-scene").TEXT  # the chat texts, one place

LABEL = {
    "en": {"settings": "Settings", "privacy": "Privacy", "interface": "Interface",
           "language": "Language", "more": "More options", "background": "Chat background",
           "custom": "My own picture…", "drive": "Can you drive on Sunday? 🚗",
           "updates": "Check for updates", "overflow": "More options"},
    "bg": {"settings": "Настройки", "privacy": "Поверителност", "interface": "Интерфейс",
           "language": "Език", "more": "Още настройки", "background": "Фон на чата",
           "custom": "Моя снимка…", "drive": "Ще караш ли в неделя? 🚗",
           "updates": "Проверка за нова версия", "overflow": "Още опции"},
}


def adb(*a):
    return ui.adb(*a, check=False)


def bot(*args):
    r = subprocess.run([PY, "seed.py", *args], cwd=HERE, capture_output=True, text=True,
                       timeout=180)
    if r.returncode:
        sys.exit(f"seed.py {' '.join(args)[:80]}: {r.stdout[-200:]}{r.stderr[-200:]}")


def theme(mode):
    adb("shell", "cmd", "uimode", "night", "yes" if mode == "dark" else "no")
    time.sleep(4)


def shot(name):
    ui.OUT = OUT
    ui.shot(name)


def at(text):
    """Centre of the first node with this text (exact, then substring), or exit."""
    found = ui.find(text)
    if not found:
        sys.exit(f"not on screen: {text!r}")
    return found[0]["x"], found[0]["y"]


def in_front():
    """Whether our app has the focused window (not the launcher or a system screen)."""
    win = adb("shell", "dumpsys", "window", "displays")
    return any("mCurrentFocus" in l and APP in l for l in win.splitlines())


def to_list():
    """Back to the chat list: BACK inside the app, relaunch when we left it."""
    for _ in range(8):
        if ui.find("fab"):
            return
        if in_front():
            adb("shell", "input", "keyevent", "BACK")
        else:
            adb("shell", "monkey", "-p", APP, "-c", "android.intent.category.LAUNCHER", "1")
            time.sleep(3)
        time.sleep(1.5)
    sys.exit("chat list not reached")


def open_chat(name):
    to_list()
    if not ui.tap(name):
        sys.exit(f"no chat {name}")
    ui.wait("text_input", 15)
    time.sleep(2)


def set_prefs(**prefs):
    """Booleans straight into the app's settings file (adb root): the same in
    every language, no menu walking. The app is stopped while the file changes."""
    adb("shell", "am", "force-stop", APP)
    xml = adb("shell", "cat", PREFS)
    for k, v in prefs.items():
        line = f'<boolean name="{k}" value="{str(v).lower()}" />'
        if f'name="{k}"' in xml:
            xml = "\n".join(line if f'name="{k}"' in l else l for l in xml.splitlines())
        else:
            xml = xml.replace("</map>", f"    {line}\n</map>")
    tmp = "/data/local/tmp/prefs.xml"
    p = subprocess.run([ui.ADB, "-s", ui.SER, "shell", f"cat > {tmp}"], input=xml, text=True,
                       timeout=30)
    owner = adb("shell", "stat", "-c", "%U:%G", PREFS).strip()
    adb("shell", f"cp {tmp} {PREFS} && chown {owner} {PREFS} && rm {tmp}")
    adb("shell", "monkey", "-p", APP, "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(8)
    return p.returncode == 0


def record(name, action, seconds=4):
    """Short screen video around action(), as a looping animated WebP."""
    mp4 = "/sdcard/rec.mp4"
    rec = subprocess.Popen([ui.ADB, "-s", ui.SER, "shell", "screenrecord", "--time-limit",
                            str(seconds), "--size", "540x1200", "--bit-rate", "6000000", mp4])
    time.sleep(0.8)
    action()
    rec.wait(timeout=seconds + 20)
    time.sleep(1)
    local = f"{OUT}/{name}.mp4"
    subprocess.run([ui.ADB, "-s", ui.SER, "pull", mp4, local], check=True, capture_output=True,
                   timeout=60)
    # 432 px wide: sharp at the blog's phone size (260 css px) on 1.7x screens
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", local, "-vf",
                    "fps=12,scale=432:-2:flags=lanczos", "-loop", "0", "-c:v", "libwebp",
                    "-quality", "60", "-compression_level", "6", f"{OUT}/{name}.webp"],
                   check=True, timeout=120)
    if os.path.getsize(f"{OUT}/{name}.webp") < 10_000:
        sys.exit(f"{name}: recording failed (empty video)")
    os.remove(local)
    print(f"{OUT}/{name}.webp")


def pair(lang, name, before=None, after=None):
    for mode in ("light", "dark"):
        theme(mode)
        if before:
            before()
        shot(f"{lang}-{name}-{mode}")
        if after:
            after()


# ---- blocks -------------------------------------------------------------------

def b01_chats(lang, t, l):
    to_list()
    pair(lang, "01-chats")


def b03_look(lang, t, l):
    open_chat(t["group"])
    pair(lang, "03-look")


def b09_voice(lang, t, l):
    open_chat(t["names"]["ivan"])
    if not ui.tap("1×"):
        sys.exit("no speed chip")
    pair(lang, "09-voice")


def swipe_right(text):
    x, y = at(text)
    adb("shell", "input", "swipe", str(x - 250), str(y), str(x + 250), str(y), "250")


def b04_swipe(lang, t, l):
    open_chat(t["names"]["ivan"])
    for mode in ("light", "dark"):
        theme(mode)
        if mode == "dark":  # the light run added the 👍: take it back, then film again
            swipe_right(t["ivan_2"])
            time.sleep(2)
        record(f"{lang}-04-swipe-{mode}", lambda: (time.sleep(0.7), swipe_right(t["ivan_2"])))


def b05_longpress(lang, t, l):
    open_chat(t["names"]["ivan"])

    def press():
        x, y = at(t["ivan_1"])
        adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900")
        time.sleep(2)

    pair(lang, "05-longpress", before=press,
         after=lambda: (adb("shell", "input", "keyevent", "BACK"), time.sleep(1)))


def quiet_tray():
    """Snooze what a real phone would not show: the emulator's own notices
    (serial console, keyboard), the app's permanent connection notification and
    missed calls left over from the call block."""
    out = adb("shell", "dumpsys", "notification", "--noredact")
    keys = set()
    for line in out.splitlines():
        if "NotificationRecord(" in line and any(k in line for k in (
                "pkg=android ", "channel=foreground ", "channel=missed_calls ")):
            m = re.search(r"key=(\S+?): Notification\(", line)
            if m:
                keys.add(m.group(1))
    for k in keys:
        adb("shell", "cmd", "notification", "snooze", "--for", "7200000", f'"{k}"')


def b07_notify(lang, t, l):
    set_prefs(chatrix_notify_reactions=True)
    to_list()
    adb("shell", "input", "keyevent", "HOME")
    time.sleep(2)
    bot("react", "ivan", "maria", "❤️ 😂 🎉 🔥 👏 😮")
    time.sleep(6)
    quiet_tray()
    ui.adb("shell", "cmd", "statusbar", "expand-notifications")

    def shade():
        adb("shell", "cmd", "statusbar", "expand-notifications")
        time.sleep(3)

    pair(lang, "07-notify", before=shade,
         after=lambda: (adb("shell", "cmd", "statusbar", "collapse"), time.sleep(1)))


def b06_row(lang, t, l):
    open_chat(t["names"]["ivan"])
    pair(lang, "06-row")


def b08_ticks(lang, t, l):
    bot("mark", "ivan", "maria", "displayed")
    to_list()
    if not ui.say(t["names"]["ivan"], l["drive"]):
        sys.exit("say failed")
    time.sleep(3)
    bot("mark", "ivan", "maria", "received")
    time.sleep(3)
    pair(lang, "08-ticks")


def b10_link(lang, t, l):
    set_prefs(chatrix_link_previews=True)
    open_chat(t["names"]["elena"])
    time.sleep(8)
    pair(lang, "10-link")


def b11_background(lang, t, l):
    pic = "/sdcard/Pictures/mountain-lake.jpg"
    adb("push", f"{HOME}/media/bg-lake.jpg", pic)
    adb("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
        "-d", f"file://{pic}")
    open_chat(t["names"]["georgi"])
    theme("light")
    for step in (l["overflow"], l["more"], l["background"], l["custom"]):
        if not ui.tap(step):
            sys.exit(f"background: no {step!r}")
        time.sleep(2)
    time.sleep(3)
    # Android's photo picker: the newest photo is the first thumbnail
    thumbs = [n for n in ui.nodes_clear() if n["desc"] and n["y"] > 1400 and n["x"] < 400]
    if not thumbs:
        sys.exit("background: no photo in the picker")
    adb("shell", "input", "tap", str(thumbs[0]["x"]), str(thumbs[0]["y"]))
    if not ui.wait("text_input", 20):
        sys.exit("background: chat did not come back")
    time.sleep(2)
    pair(lang, "11-background")


def animations(on):
    for k in ("window_animation_scale", "transition_animation_scale", "animator_duration_scale"):
        adb("shell", "settings", "put", "global", k, "1" if on else "0")


def b12_call(lang, t, l):
    """The full call screen shows when the phone is locked or asleep (unlocked,
    Android shows a small banner). Full-screen call alerts allowed, as the app
    asks on Android 14+; animations on, or the ring stands still on purpose."""
    adb("shell", "appops", "set", APP, "USE_FULL_SCREEN_INTENT", "allow")
    animations(True)
    try:
        for mode in ("light", "dark"):
            theme(mode)
            quiet_tray()
            adb("shell", "input", "keyevent", "SLEEP")
            time.sleep(3)
            bot("call", "ivan", "maria", "ring")
            for _ in range(10):
                time.sleep(1.5)
                if "RtpSessionActivity" in adb("shell", "dumpsys", "window", "displays"):
                    break
            else:
                sys.exit("call screen did not open")
            time.sleep(2)
            record(f"{lang}-12-call-{mode}", lambda: time.sleep(0.2), seconds=3)
            bot("call", "ivan", "maria", "stop")
            time.sleep(3)
            adb("shell", "input", "keyevent", "WAKEUP")
            adb("shell", "wm", "dismiss-keyguard")
            time.sleep(2)
    finally:
        animations(False)
        quiet_tray()


def settings(*path):
    to_list()
    adb("shell", "am", "start", "-n", f"{APP}/eu.siacs.conversations.ui.activity.SettingsActivity")
    time.sleep(3)
    for p in path:
        if not ui.tap(p):
            sys.exit(f"settings: no {p!r}")
        time.sleep(2)


def b13_privacy(lang, t, l):
    settings(l["privacy"])
    # scroll so that Link previews and Check for updates are both in view
    for _ in range(4):
        if ui.find(l["updates"]):
            break
        adb("shell", "input", "swipe", "540", "1700", "540", "900", "400")
        time.sleep(1.5)
    pair(lang, "13-privacy")


def b15_language(lang, t, l):
    settings(l["interface"])
    pair(lang, "15-language",
         before=lambda: (ui.tap(l["language"]), time.sleep(2)),
         after=lambda: (adb("shell", "input", "keyevent", "BACK"), time.sleep(1)))


BLOCKS = [b01_chats, b03_look, b09_voice, b04_swipe, b05_longpress, b07_notify, b06_row,
          b08_ticks, b10_link, b11_background, b12_call, b13_privacy, b15_language]


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in SCENE:
        sys.exit(__doc__)
    lang = sys.argv[1]
    want = sys.argv[2:]
    os.makedirs(OUT, exist_ok=True)
    adb("shell", "cmd", "statusbar", "collapse")
    subprocess.run(["./emu.sh", "tidy"], cwd=HERE, capture_output=True, timeout=60)
    for b in BLOCKS:
        if want and not any(w in b.__name__ for w in want):
            continue
        print(f"== {b.__name__}")
        b(lang, SCENE[lang], LABEL[lang])
    theme("light")
    to_list()
    print("== shots done")


if __name__ == "__main__":
    main()
