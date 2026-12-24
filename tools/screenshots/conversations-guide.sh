#!/bin/bash
# Runs inside NUC CT 140 as root. The screenshots of the Conversations guide,
# as a real new user: app reset, no permission granted in advance, an invite
# opened the way the button on chatrix.one does it, a contact, a first message.
#   conversations-guide.sh en|bg start    invite -> account -> questions -> main screen
#   conversations-guide.sh en|bg chat     welcome bot, first contact, first message
# Before it: server-setup.sh, emu.sh start, phone-lang.sh en|bg, emu.sh tidy.
# Pictures: runs/shots/conv-<lang>-<name>.png. Taps go by id, so it works in
# every language. The bot is a stand-in with the text of xmpp-verify-bot.
set -euo pipefail
export PATH=$PATH:/usr/local/bin
L=${1:-}; PART=${2:-}
[[ $L == en || $L == bg ]] && [[ $PART == start || $PART == chat ]] || { sed -n '2,12p' "$0" >&2; exit 1; }
cd /srv/blog-screens/tools
D=chatrix.one; APP=eu.siacs.conversations; NEW=viktor
A="/srv/android/sdk/platform-tools/adb -s ${SER:-emulator-5554}"
as() { runuser -u audit -- "$@" < /dev/null; }
U() { as python3 ui.py "$@"; }
shot() { U shot "conv-$L-$1" >/dev/null; echo "shot $1"; }
back() { as $A shell input keyevent BACK; sleep 1; }
# Back until the keyboard is gone: it leaves a black bar at the bottom, and in a
# form with suggestions the first Back closes only those
no_kb() { for _ in 1 2 3; do as $A shell dumpsys input_method | grep mInputShown=true >/dev/null || return 0; back; done; }
seed() { as env ${BOT_PW:+BOT_PW="$BOT_PW"} /srv/blog-screens/venv/bin/python "$@" 2>/dev/null; }

as ./emu.sh tidy >/dev/null  # the clock of this moment

if [[ $PART == start ]]; then
  blogctl unregister $NEW $D
  blogctl delete_rosteritem elena $D $NEW $D || true
  uri=$(blogctl generate_invite $D | head -1 | awk '{print $1}')
  [[ $uri =~ ^xmpp:chatrix\.one\?register\;preauth=[A-Za-z0-9]+$ ]] || { echo "odd invite: $uri" >&2; exit 1; }
  as $A shell pm clear $APP >/dev/null
  as $A shell dumpsys deviceidle whitelist -$APP >/dev/null
  # only because the fake server has a local address; chatrix.one needs no such permission
  as $A shell pm grant $APP android.permission.ACCESS_LOCAL_NETWORK
  as $A shell "am start -a android.intent.action.VIEW -d '$uri'" >/dev/null
  U wait username 20; U tap username; U type $NEW; no_kb; shot username
  U tap create_account; U wait text_input_end_icon 15; U tap text_input_end_icon; sleep 3; shot password
  U tap save_button; U wait button1 15; U tap button1   # self-signed test certificate
  U wait publish_button 20; shot avatar
  U tap cancel_button; sleep 3; shot battery           # app: battery optimisation
  U tap button1; sleep 3; shot background              # Android: run in the background
  U tap button1; U wait permission_allow_button 15; shot notifications
  U tap permission_allow_button; U wait fab 15; shot main
else
  BOT_PW=$(openssl rand -hex 12); export BOT_PW
  blogctl unregister welcome $D; blogctl register welcome $D "$BOT_PW" >/dev/null
  blogctl add_rosteritem $NEW $D welcome $D welcome "" both
  blogctl add_rosteritem welcome $D $NEW $D $NEW "" both
  seed welcome-bot.py $NEW ask
  U wait conversation_name 15; U tap conversation_name; U wait action_security 15; shot bot
  U tap action_security; sleep 1; shot lock
  U tap title 0; U tap text_input; U type lantern; no_kb; U tap textSendButton
  seed welcome-bot.py $NEW thanks; sleep 2; shot bot-done
  # the real bot takes itself off the contact list
  blogctl delete_rosteritem $NEW $D welcome $D; blogctl unregister welcome $D
  back; U tap fab; sleep 3
  # access to the phone's contacts, twice asked: Android's question, or the app's own first
  U tap button1 >/dev/null && sleep 2 || true
  U wait permission_allow_button 10; shot contacts
  U tap permission_deny_button || U tap permission_deny_and_dont_ask_again_button
  U wait sd_main_fab 10; U tap sd_main_fab; sleep 1; shot plus
  U tap sd_fab 0; U wait jid 10; U tap jid; U type elena@$D; no_kb; shot add
  U tap button1; U wait text_input 15
  # Elena accepts, writes first, Viktor answers
  case $L in en) V=Viktor; N=Elena; Q="Viktor, is that you? 😊"; R="Yes! It took me less than five minutes." ;;
             bg) V=Виктор; N=Елена; Q="Викторе, ти ли си? 😊"; R="Аз съм! Отне ми по-малко от пет минути." ;; esac
  blogctl add_rosteritem elena $D $NEW $D "$V" "" both; blogctl add_rosteritem $NEW $D elena $D "$N" "" both
  seed seed.py avatar elena  # her picture reaches the phone now that they know each other
  seed seed.py say elena $NEW "$Q"; sleep 2
  U say "$N" "$R"; sleep 2; shot chat
fi
