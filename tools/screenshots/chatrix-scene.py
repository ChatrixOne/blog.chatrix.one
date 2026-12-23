#!/usr/bin/env python3
"""The chats on Maria's phone for the Chatrix.One app posts (NUC CT 140, user audit).
Run after chatrix-session.sh <lang> (fresh server, Maria logged in).

  chatrix-scene.py en|bg

Sends, oldest first so the chat list ends up: Sunday Hikes, Ivan, Elena,
Georgi, Petar. Bots speak through seed.py (OMEMO), Maria through ui.py say
(the app on the phone), so her messages are real sent messages.
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = "/srv/blog-screens"
PY = f"{HOME}/venv/bin/python"
MEDIA = f"{HOME}/media"
ROOM = "sunday-hikes@conference.chatrix.one"

TEXT = {
    "en": {
        "names": {"ivan": "Ivan", "elena": "Elena", "georgi": "Georgi", "petar": "Petar"},
        "group": "Sunday Hikes",
        "petar": "Happy holidays, Maria! 🎄",
        "georgi": "Do you still have my trekking poles? 😄",
        "maria_georgi": "Yes! I'll bring them on Sunday.",
        "elena": "Read this before Sunday, it explains group chats: "
                 "https://blog.chatrix.one/en/posts/xmpp-group-chats/",
        "ivan_1": "Did you see the photos from the lake?",
        "maria_ivan_1": "Yes, they are beautiful!",
        "ivan_2": "That's the plan for Sunday 🙂",
        "maria_ivan_2": "Perfect, see you at 8!",
        "g_georgi_1": "Sunday looks sunny ☀️ Lake trail again?",
        "g_ivan": "This was the view last time. Worth the climb!",
        "g_elena": "I'm in! I'll bring tea 🍵",
        "g_maria": "Count me in too. 8:00 at the parking?",
        "g_georgi_2": "8:00 works 👍",
        # sent later by chatrix-shots.py (part 2: the large link card), not by the scene
        "elena_2": "And this is the server we all use: https://chatrix.one/",
        "voice": ("en-us", "Hi Maria! So, the plan for Sunday. We meet at eight at the parking, "
                           "then about two hours up to the lake. Bring warm clothes, it gets cold "
                           "up there. See you!"),
    },
    "bg": {
        "names": {"ivan": "Иван", "elena": "Елена", "georgi": "Георги", "petar": "Петър"},
        "group": "Неделен преход",
        "petar": "Весели празници, Мария! 🎄",
        "georgi": "Още ли са у теб щеките ми? 😄",
        "maria_georgi": "Да! Ще ги донеса в неделя.",
        "elena": "Прочети това преди неделя, обяснява груповите разговори: "
                 "https://blog.chatrix.one/posts/xmpp-group-chats/",
        "ivan_1": "Видя ли снимките от езерото?",
        "maria_ivan_1": "Да, прекрасни са!",
        "ivan_2": "Това е планът за неделя 🙂",
        "maria_ivan_2": "Чудесно, ще се видим в 8!",
        "g_georgi_1": "В неделя ще е слънчево ☀️ Пак ли към езерото?",
        "g_ivan": "Това беше гледката миналия път. Струваше си изкачването!",
        "g_elena": "Идвам! Ще донеса чай 🍵",
        "g_maria": "И аз идвам. В 8:00 на паркинга?",
        "g_georgi_2": "8:00 е добре 👍",
        "elena_2": "А това е сървърът, който всички ползваме: https://chatrix.one/bg/",
        "voice": ("bg", "Здравей, Мария! Значи, планът за неделя. Срещаме се в осем на паркинга, "
                        "после около два часа нагоре до езерото. Вземи си топли дрехи, горе е "
                        "студено. До скоро!"),
    },
}


def run(*cmd, tries=2):
    for i in range(tries):
        r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, timeout=180)
        lines = [l for l in (r.stdout + r.stderr).splitlines() if "ask" not in l.lower()]
        if r.returncode == 0:
            print("   ", (lines or ["ok"])[-1])
            return
        print("    failed:", (lines or ["?"])[-1][:200])
        time.sleep(5)
    sys.exit(f"step failed: {' '.join(cmd)[:120]}")


def bot(*args):
    run(PY, "seed.py", *args)


def maria(chat, text):
    run("python3", "ui.py", "say", chat, text)
    time.sleep(2)


def voice_file(lang, t):
    out = f"{MEDIA}/voice-{lang}.m4a"
    if not os.path.exists(out):
        wav = f"{MEDIA}/voice-{lang}.wav"
        subprocess.run(["espeak-ng", "-v", t["voice"][0], "-s", "150", "-w", wav, t["voice"][1]],
                       check=True, timeout=60)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-ac", "1", "-c:a", "aac",
                        "-b:a", "48k", out], check=True, timeout=60)
        os.remove(wav)
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in TEXT:
        sys.exit(__doc__)
    lang = sys.argv[1]
    t = TEXT[lang]
    n = t["names"]
    os.environ["APP"] = "one.chatrix.app"
    voice = voice_file(lang, t)

    print("== Petar, Georgi")
    bot("say", "petar", "maria", t["petar"])
    bot("say", "georgi", "maria", t["georgi"])
    time.sleep(3)
    maria(n["georgi"], t["maria_georgi"])

    print("== Elena: a link")
    bot("say", "elena", "maria", t["elena"])

    print("== Ivan: voice message")
    bot("say", "ivan", "maria", t["ivan_1"])
    time.sleep(3)
    maria(n["ivan"], t["maria_ivan_1"])
    bot("file", "ivan", "maria", voice)
    bot("say", "ivan", "maria", t["ivan_2"])
    time.sleep(3)
    maria(n["ivan"], t["maria_ivan_2"])

    print("== group", t["group"])
    bot("group", "ivan", ROOM, t["group"], "maria", "elena", "georgi")
    for u in ("elena", "georgi"):
        bot("join", u, ROOM)
    bot("roomavatar", "ivan", ROOM)
    time.sleep(5)
    r = "room:" + ROOM
    bot("say", "georgi", r, t["g_georgi_1"])
    bot("file", "ivan", r, f"{MEDIA}/hike-2.jpg")
    bot("say", "ivan", r, t["g_ivan"])
    bot("say", "elena", r, t["g_elena"])
    bot("file", "elena", r, f"{MEDIA}/hike-3.jpg")
    time.sleep(3)
    maria(t["group"], t["g_maria"])
    time.sleep(5)
    bot("say", "georgi", r, t["g_georgi_2"])
    run("python3", "ui.py", "key", "HOME")
    print("== scene ready")


if __name__ == "__main__":
    main()
