#!/usr/bin/env python3
"""Screenshots of the Chatrix.One app posts (NUC CT 140, user audit).
Run after chatrix-session.sh <lang> and chatrix-scene.py <lang>.

  chatrix-shots.py en|bg <post> [block ...]   default: all blocks of the post, in order
  <post>: chatrix-one-android (overview), chatrix-one-gestures-reactions,
          chatrix-one-voice-links, chatrix-one-privacy, or "parts" (the three
          deep dives one after the other, on one scene)

Each block makes <lang>-<NN>-<name>-light.png and -dark.png in runs/shots/<post>/
(motion blocks: .webp, animated). Blocks change the chats (reactions, read
markers, background), so the order matters: run a post's blocks on a fresh scene.
"""
import os
import re
import subprocess
import sys
import time

os.environ.setdefault("APP", "one.chatrix.app")
import motion  # noqa: E402
import ui  # noqa: E402  (reads APP and SER at import)

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = "/srv/blog-screens"
PY = f"{HOME}/venv/bin/python"
OUT = f"{HOME}/runs/shots/chatrix-one-android"  # set per post in main()
APP = os.environ["APP"]
PREFS = f"/data/data/{APP}/shared_prefs/{APP}_preferences.xml"

sys.path.insert(0, HERE)
from importlib import import_module  # noqa: E402
SCENE = import_module("chatrix-scene").TEXT  # the chat texts, one place

LABEL = {
    "en": {"settings": "Settings", "privacy": "Privacy", "interface": "Interface",
           "language": "Language", "more": "More options", "background": "Chat background",
           "custom": "My own picture…", "drive": "Can you drive on Sunday? 🚗",
           "updates": "Check for updates", "overflow": "More options",
           "notifications": "Notifications", "connection": "Connection",
           "swipe_right": "Swipe right on a message", "quick": "Quick reaction emoji",
           "gestures": "Message gestures", "conn_notif": "Connection status notification",
           "plain": "Plain", "crash": "Send crash reports", "tor": "Connect via Tor",
           "links": "Link previews"},
    "bg": {"settings": "Настройки", "privacy": "Поверителност", "interface": "Интерфейс",
           "language": "Език", "more": "Още настройки", "background": "Фон на чата",
           "custom": "Моя снимка…", "drive": "Ще караш ли в неделя? 🚗",
           "updates": "Проверка за нова версия", "overflow": "Още опции",
           "notifications": "Известия", "connection": "Връзка",
           "swipe_right": "Плъзгане надясно", "quick": "Бърза реакция",
           "gestures": "Жестове върху съобщения",
           "conn_notif": "Известие за състоянието на връзката",
           "plain": "Обикновен", "crash": "Изпращане на доклади за сривове",
           "tor": "Свързване през Тор", "links": "Преглед на връзки"},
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


def record(name, action, seconds=4, gesture=False):
    """Short screen video around action(), as a looping animated WebP.
    gesture=True: film long enough for the slow emulator (seconds is ignored),
    then trim to the movement and its result; motion.CutOff if that is missing."""
    if gesture:
        seconds = 9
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
                    "-quality", "90" if gesture else "60", "-compression_level", "6",
                    f"{OUT}/{name}.webp"], check=True, timeout=120)
    if gesture:
        frames, durs = zip(*motion.trim(*motion.load(f"{OUT}/{name}.webp")))
        frames[0].save(f"{OUT}/{name}.webp", "WEBP", save_all=True, append_images=frames[1:],
                       duration=list(durs), loop=0, quality=90, method=4)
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


def swipe(x1, y, x2):
    adb("shell", "input", "swipe", str(x1), str(y), str(x2), str(y), "250")


def reactions_under(text):
    """How many 👍 stand between this message and the next text below it."""
    ns = ui.nodes_clear()
    y = next((n["y"] for n in ns if n["text"] == text), None)
    if y is None:
        sys.exit(f"not on screen: {text!r}")
    return sum("👍" in n["text"] + n["desc"] and 0 < n["y"] - y < 170 for n in ns)


def film_swipe_right(name, text):
    """Swipe right on a message without a reaction; the film must end with one."""
    for _ in range(3):
        if reactions_under(text):  # from an earlier run: swiping again takes it back
            x, y = at(text)
            swipe(x - 250, y, x + 250)
            time.sleep(4)
            continue
        # find the message BEFORE filming: a UI dump takes seconds
        x, y = at(text)
        try:
            record(name, lambda: (time.sleep(0.8), swipe(x - 250, y, x + 250)), gesture=True)
        except motion.CutOff as e:
            print(f"{name}: {e}, again")
            continue
        if reactions_under(text):
            return
    sys.exit(f"{name}: no film with a reaction after 3 tries")


def b04_swipe(lang, t, l):
    open_chat(t["names"]["ivan"])
    for mode in ("light", "dark"):
        theme(mode)
        film_swipe_right(f"{lang}-04-swipe-{mode}", t["ivan_2"])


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


# ---- helpers for the deep dives ----------------------------------------------

def back(n=1):
    for _ in range(n):
        adb("shell", "input", "keyevent", "BACK")
        time.sleep(1)


def scroll_to(text, top=420, tries=6):
    """Scroll a settings list until <text> is on screen, then move it to y=top."""
    for _ in range(tries):
        found = ui.find(text)
        if found:
            y = found[0]["y"]
            if abs(y - top) > 60:
                adb("shell", "input", "swipe", "540", str(max(y, top + 200)), "540",
                    str(max(y, top + 200) - (y - top)), "900")
                time.sleep(1.5)
            return
        adb("shell", "input", "swipe", "540", "1800", "540", "1000", "500")
        time.sleep(1.5)
    sys.exit(f"scroll: {text!r} not found")


def chat_menu(*steps):
    """Toolbar menu > More options > ... in the open chat."""
    for step in steps:
        if not ui.tap(step):
            sys.exit(f"menu: no {step!r}")
        time.sleep(1.5)


def double_tap(text):
    x, y = at(text)
    adb("shell", f"input tap {x} {y}; sleep 0.1; input tap {x} {y}")


def box_text():
    return next((n["text"] for n in ui.nodes_clear() if n["id"] == "text_input"), "")


def clear_box():
    adb("shell", "input", "keycombination", "113", "29")  # Ctrl+A
    adb("shell", "input", "keyevent", "67")
    back()


# ---- part 1: gestures and reactions ------------------------------------------

def g01_swipe_right(lang, t, l):
    open_chat(t["names"]["ivan"])
    for mode in ("light", "dark"):
        theme(mode)
        film_swipe_right(f"{lang}-01-swipe-right-{mode}", t["ivan_2"])


def g02_swipe_left(lang, t, l):
    open_chat(t["names"]["ivan"])
    for mode in ("light", "dark"):
        theme(mode)
        name = f"{lang}-02-swipe-left-{mode}"
        # the emulator sometimes misses the swipe: film again (up to 3 times)
        # until the message is in the box, once, and the film shows it
        for _ in range(3):
            if box_text().startswith(">"):  # left from the last try
                clear_box()
            x, y = at(t["ivan_1"])
            try:
                record(name, lambda: (time.sleep(0.8), swipe(x + 250, y, x - 250)), gesture=True)
            except motion.CutOff as e:
                print(f"{name}: {e}, again")
                time.sleep(3)
                continue
            if box_text().count(">") == 1:
                clear_box()  # its BACK closes the keyboard; without one it would leave the chat
                break
        else:
            sys.exit("swipe left: no quote in the message box after 3 tries")


def g03_doubletap(lang, t, l):
    open_chat(t["names"]["ivan"])
    pair(lang, "03-doubletap", before=lambda: (double_tap(t["ivan_2"]), time.sleep(1.2)),
         after=lambda: time.sleep(4))


def g04_gestures(lang, t, l):
    settings(l["interface"])
    scroll_to(l["gestures"], top=430)
    pair(lang, "04-gestures")


def g05_actions(lang, t, l):
    settings(l["interface"])
    scroll_to(l["gestures"], top=430)
    pair(lang, "05-actions", before=lambda: (ui.tap(l["swipe_right"]), time.sleep(2)),
         after=back)


def g06_quick_emoji(lang, t, l):
    settings(l["interface"])
    scroll_to(l["gestures"], top=430)
    pair(lang, "06-quick-emoji", before=lambda: (ui.tap(l["quick"]), time.sleep(3)),
         after=back)


def g07_longpress(lang, t, l):
    open_chat(t["names"]["ivan"])

    def press():
        x, y = at(t["ivan_1"])
        adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900")
        time.sleep(2)

    pair(lang, "07-longpress", before=press, after=back)


def g08_notification(lang, t, l):
    set_prefs(chatrix_notify_reactions=True)
    to_list()
    adb("shell", "input", "keyevent", "HOME")
    time.sleep(2)
    bot("react", "ivan", "maria", "❤️ 😂 🎉 🔥 👏 😮 🙌")
    time.sleep(6)
    quiet_tray()

    def shade():
        adb("shell", "cmd", "statusbar", "expand-notifications")
        time.sleep(3)

    pair(lang, "08-notification", before=shade,
         after=lambda: (adb("shell", "cmd", "statusbar", "collapse"), time.sleep(1)))


def g09_row(lang, t, l):
    open_chat(t["names"]["ivan"])
    pair(lang, "09-row")


def g10_notify_settings(lang, t, l):
    settings(l["notifications"])
    scroll_to(l["conn_notif"], top=1500)
    pair(lang, "10-notify-settings")


def g11_chat_menu(lang, t, l):
    open_chat(t["names"]["ivan"])
    pair(lang, "11-chat-menu", before=lambda: chat_menu(l["overflow"], l["more"]),
         after=back)


# ---- part 2: voice, links, backgrounds ---------------------------------------

RECORD_CANCEL = (322, 1362)  # the recording window is not in the UI dump


def v01_record(lang, t, l):
    open_chat(t["names"]["ivan"])
    adb("shell", "pm", "grant", APP, "android.permission.RECORD_AUDIO")

    def start():
        ui.tap("textSendButton")  # the microphone while the message box is empty
        time.sleep(5)

    def cancel():
        adb("shell", "input", "tap", *map(str, RECORD_CANCEL))
        time.sleep(2)

    pair(lang, "01-record", before=start, after=cancel)


def v02_speed(lang, t, l):
    open_chat(t["names"]["ivan"])
    for _ in range(3):  # 1x -> 1.5x -> 2x; by id: Bulgarian writes "1,5×"
        chip = [n for n in ui.nodes_clear() if n["id"] == "speed"]
        if not chip:
            sys.exit("no speed chip")
        if chip[0]["text"].startswith("2"):
            break
        adb("shell", "input", "tap", str(chip[0]["x"]), str(chip[0]["y"]))
        time.sleep(1.5)
    else:
        sys.exit("speed chip did not reach 2x")
    pair(lang, "02-speed")


def v03_links(lang, t, l):
    set_prefs(chatrix_link_previews=True)
    bot("say", "elena", "maria", t["elena_2"])
    open_chat(t["names"]["elena"])
    time.sleep(10)
    pair(lang, "03-links")


def v04_link_setting(lang, t, l):
    set_prefs(chatrix_link_previews=True)  # shown switched on, also when run alone
    settings(l["privacy"])
    scroll_to(l["links"], top=1000)  # the switch and its whole text in view
    pair(lang, "04-link-setting")


def v05_bg_menu(lang, t, l):
    open_chat(t["names"]["georgi"])
    pair(lang, "05-bg-menu",
         before=lambda: chat_menu(l["overflow"], l["more"], l["background"]),
         after=back)


def v06_bg_photo(lang, t, l):
    b11_background(lang, t, l)  # same steps, own file name below
    for mode in ("light", "dark"):
        os.replace(f"{OUT}/{lang}-11-background-{mode}.png", f"{OUT}/{lang}-06-bg-photo-{mode}.png")
        for f in (f"{OUT}/{lang}-11-background-{mode}.small.png",):
            if os.path.exists(f):
                os.remove(f)


def v07_bg_plain(lang, t, l):
    open_chat(t["names"]["elena"])
    chat_menu(l["overflow"], l["more"], l["background"], l["plain"])
    time.sleep(2)
    pair(lang, "07-bg-plain")


# ---- part 3: privacy -----------------------------------------------------------

def p01_connection(lang, t, l):
    settings(l["notifications"])
    scroll_to(l["conn_notif"], top=1500)
    pair(lang, "01-connection")


def p02_privacy(lang, t, l):
    settings(l["privacy"])
    scroll_to(l["crash"], top=900)
    pair(lang, "02-privacy")


def p03_tor(lang, t, l):
    settings(l["connection"])
    pair(lang, "03-tor")


def p04_clipboard(lang, t, l):
    open_chat(t["names"]["ivan"])
    pair(lang, "04-clipboard", before=lambda: (double_tap(t["ivan_1"]), time.sleep(1.2)),
         after=lambda: time.sleep(4))


OLD_APK = f"{HOME}/media/chatrix-2.21.5-cx1.10.apk"
NEW_APK = f"{HOME}/chatrix-2.21.5-cx1.11.apk"


def p05_update(lang, t, l):
    """The update notification: the previous release (data kept), clock 65 min
    ahead (WorkManager will not run the check before its first hour), the check
    forced, everything else in the tray snoozed. Undone at the end."""
    out = adb("install", "-r", "-d", OLD_APK)
    if "Success" not in out:
        sys.exit(f"update: downgrade failed: {out[-200:]}")
    try:
        adb("shell", "monkey", "-p", APP, "-c", "android.intent.category.LAUNCHER", "1")
        time.sleep(8)
        adb("shell", "input", "keyevent", "HOME")
        adb("shell", "settings", "put", "global", "auto_time", "0")
        now = int(adb("shell", "date", "+%s").strip())
        adb("shell", "date", time.strftime("%m%d%H%M%Y.%S", time.gmtime(now + 3900)))
        jobs = adb("shell", "dumpsys", "jobscheduler")
        m = re.search(r"JOB androidx\.work\.systemjobscheduler:\S+/(\d+): \S+ #UpdateCheckWorker#", jobs)
        if not m:
            sys.exit("update: no UpdateCheckWorker job")
        adb("shell", "cmd", "jobscheduler", "run", "-f", "-n", "androidx.work.systemjobscheduler",
            APP, m.group(1))
        time.sleep(15)
        if "chatrix_updates" not in adb("shell", "dumpsys", "notification", "--noredact"):
            sys.exit("update: no notification")
        # only the update notification stays in the tray
        out = adb("shell", "dumpsys", "notification", "--noredact")
        for line in out.splitlines():
            if "NotificationRecord(" in line and "channel=chatrix_updates " not in line:
                mm = re.search(r"key=(\S+?): Notification\(", line)
                if mm:
                    adb("shell", "cmd", "notification", "snooze", "--for", "7200000",
                        f'"{mm.group(1)}"')

        def shade():
            adb("shell", "cmd", "statusbar", "expand-notifications")
            time.sleep(3)

        pair(lang, "05-update", before=shade,
             after=lambda: (adb("shell", "cmd", "statusbar", "collapse"), time.sleep(1)))
    finally:
        adb("shell", "settings", "put", "global", "auto_time", "1")
        out = adb("install", "-r", NEW_APK)
        if "Success" not in out:
            sys.exit(f"update: reinstall of the current release failed: {out[-200:]}")
        adb("shell", "dumpsys", "deviceidle", "whitelist", f"+{APP}")


POSTS = {
    "chatrix-one-android": [b01_chats, b03_look, b09_voice, b04_swipe, b05_longpress,
                            b07_notify, b06_row, b08_ticks, b10_link, b11_background,
                            b12_call, b13_privacy, b15_language],
    "chatrix-one-gestures-reactions": [g01_swipe_right, g02_swipe_left, g03_doubletap,
                                       g04_gestures, g05_actions, g06_quick_emoji,
                                       g07_longpress, g08_notification, g09_row,
                                       g10_notify_settings, g11_chat_menu],
    "chatrix-one-voice-links": [v01_record, v02_speed, v03_links, v04_link_setting,
                                v05_bg_menu, v06_bg_photo, v07_bg_plain],
    "chatrix-one-privacy": [p01_connection, p02_privacy, p03_tor, p04_clipboard, p05_update],
}
PARTS = ["chatrix-one-gestures-reactions", "chatrix-one-voice-links", "chatrix-one-privacy"]



def main():
    global OUT
    if len(sys.argv) < 3 or sys.argv[1] not in SCENE or (
            sys.argv[2] not in POSTS and sys.argv[2] != "parts"):
        sys.exit(__doc__)
    lang, post, want = sys.argv[1], sys.argv[2], sys.argv[3:]
    adb("shell", "cmd", "statusbar", "collapse")
    subprocess.run(["./emu.sh", "tidy"], cwd=HERE, capture_output=True, timeout=60)
    for p in (PARTS if post == "parts" else [post]):
        OUT = f"{HOME}/runs/shots/{p}"
        os.makedirs(OUT, exist_ok=True)
        for b in POSTS[p]:
            if want and not any(w in b.__name__ for w in want):
                continue
            print(f"== {p}: {b.__name__}")
            b(lang, SCENE[lang], LABEL[lang])
    theme("light")
    to_list()
    print("== shots done")


if __name__ == "__main__":
    main()
