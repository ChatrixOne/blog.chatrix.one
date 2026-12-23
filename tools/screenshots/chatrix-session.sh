#!/bin/bash
# Runs inside NUC CT 140 as root. A clean start for Chatrix.One app shots in
# one language: wipes the fake chatrix.one, sets up the cast and logs Maria in
# on the blog phone (emulator must be running: emu.sh start a).
#   chatrix-session.sh en|bg
# Upstream Conversations on the same phone is switched off for the session
# (pm disable-user): logged in as Maria too, it would rejoin its old groups and
# create them again on the fresh server. Undo: pm enable eu.siacs.conversations
set -euo pipefail
L=${1:?en|bg}
[[ $L == en || $L == bg ]] || { echo "en|bg" >&2; exit 1; }
S=/srv/blog-screens
T=$S/tools
APK=$S/chatrix-2.21.5-cx1.11.apk
PKG=one.chatrix.app
as_audit() { su audit -s /bin/bash -c "cd $T && export APP=$PKG && $*"; }
adb_() { as_audit "/srv/android/sdk/platform-tools/adb -s emulator-5554 $*"; }

echo "== phone: other app off, Chatrix.One cleared"
adb_ shell am force-stop eu.siacs.conversations
adb_ shell pm disable-user --user 0 eu.siacs.conversations >/dev/null 2>&1 || true
# always (re)install: an older release may be left over (privacy part, update shot)
as_audit "./emu.sh install $APK" >/dev/null
adb_ shell am force-stop $PKG
adb_ shell pm clear $PKG >/dev/null

echo "== server: wiped, cast in $L"
systemctl stop blog-xmpp
rm -rf "${S:?}"/xmpp/db/* "${S:?}"/xmpp/upload/*
rm -f "$S"/omemo/*.json
bash "$T/server-setup.sh" >/dev/null
bash "$T/cast.sh" "$L"
for u in ivan elena georgi petar; do as_audit "../venv/bin/python seed.py omemo $u 2>&1 | grep -E ': ok|^[a-z]+:'"; done

echo "== phone: language $L, Maria logs in"
as_audit "bash phone-lang.sh $L"
as_audit "./emu.sh tidy"
adb_ shell cmd locale set-app-locales $PKG --locales "$L"
for p in POST_NOTIFICATIONS ACCESS_LOCAL_NETWORK; do adb_ shell pm grant $PKG android.permission.$p; done
adb_ shell dumpsys deviceidle whitelist +$PKG >/dev/null

echo "== block 2: welcome screen, light and dark"
install -d -o audit -g audit "$S/runs/shots/chatrix-one-android"
for mode in light dark; do
  adb_ shell cmd uimode night "$([[ $mode == dark ]] && echo yes || echo no)" >/dev/null
  sleep 3
  adb_ shell am force-stop $PKG
  adb_ shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
  as_audit "python3 ui.py wait register_chatrix 40" >/dev/null
  sleep 2
  as_audit "python3 ui.py wait register_chatrix 5" >/dev/null  # after any System UI dialog
  as_audit "/srv/android/sdk/platform-tools/adb -s emulator-5554 exec-out screencap -p > $S/runs/shots/chatrix-one-android/$L-02-welcome-$mode.png"
done
adb_ shell cmd uimode night no >/dev/null

as_audit "python3 ui.py login maria"
# Android dialogs after the first login: battery optimisation (Next, Allow)
for _ in 1 2 3 4; do
  sleep 3
  as_audit "python3 ui.py dump" | grep -q "id=button1" || break
  as_audit "python3 ui.py tap button1" >/dev/null
done
# avatars reach the phone only when published while the app is online
sleep 5
for u in maria ivan elena georgi; do as_audit "../venv/bin/python seed.py avatar $u 2>&1 | grep -E ': ok|^[a-z]+:'"; done
sleep 3
as_audit "python3 ui.py dump" | grep -E "conversation_name|fab" || true
echo "== ready ($L)"
