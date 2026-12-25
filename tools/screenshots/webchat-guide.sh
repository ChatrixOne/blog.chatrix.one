#!/bin/bash
# All pictures of the webchat guide (webchat-guide) in one language. In the CT, root,
# after server-setup.sh and "webchat.sh push": webchat-guide.sh en|bg (about 1 minute)
# Elena has a phone (her seed.py device); the browser is her second device.
# Shots: wc-<lang>-{login,add,old,chat,logout,private}.png
set -euo pipefail
L=${1:-}; D=chatrix.one; S=/srv/blog-screens; T=$S/tools
case $L in
en) IVAN=Ivan; MARIA=Maria; GEORGI=Georgi; PETAR=Petar
    A1="Here is one of the photos from Sunday."
    B1="It is beautiful! I will show it to my colleagues."
    A2="We are going again this Sunday. Are you coming?"
    B2="Of course! I will bring the tea."
    OLD="See you tomorrow at nine." ;;
bg) IVAN=Иван; MARIA=Мария; GEORGI=Георги; PETAR=Петър
    A1="Ето една от снимките от неделя."
    B1="Много е хубава! Ще я покажа на колегите."
    A2="В неделя пак ще ходим. Идваш ли?"
    B2="Разбира се! Аз ще донеса чая."
    OLD="До утре в девет." ;;
*) echo "usage: webchat-guide.sh en|bg" >&2; exit 1 ;;
esac
cd "$T"; PATH=$PATH:/usr/local/bin  # blogctl
as() { printf '%s\0' "$@" | su audit -s /bin/bash -c "cd $T && xargs -0 $S/venv/bin/python" 2>&1 | grep -vE 'Deprecat|identity|session started|: ok$' || true; }
w() { as webchat.py "$@"; }
pw() { awk -v u="$1" '$1==u{print $2}' "$S/accounts"; }
fill=("until:input[name=jid]" allow "field:input[name=jid]" type:elena "field:input[name=password]" "type:$(pw elena)")
send="click:button[type=submit],input[type=submit]"
say=(key:Enter wait:1)

for x in "ivan $IVAN" "maria $MARIA" "georgi $GEORGI"; do set -- $x
  blogctl add_rosteritem elena $D "$1" $D "$2" "" both >/dev/null
  blogctl remove_mam_for_user_with_peer elena $D "$1@$D" >/dev/null
done
blogctl delete_rosteritem elena $D petar $D >/dev/null 2>&1 || true

# Old browsers in her list would put red "Undecryptable OMEMO message" lines in chats
# with people who are offline (Converse.js 14.0.0, see the guide).
as seed.py forget elena; as seed.py omemo elena
as seed.py say georgi elena "$OLD"        # before the browser exists: only for her phone
bash webchat.sh start "$L" 1100x800
w "${fill[@]}" away "shot:wc-$L-login" "$send" until:.userinfo wait:4
as seed.py say ivan elena "$A1"; as seed.py file ivan elena "$S/media/hike-2.jpg"
w "text:$IVAN" wait:2 "click:textarea.chat-textarea" "type:$B1" "${say[@]}"
as seed.py say ivan elena "$A2"
w "click:textarea.chat-textarea" "type:$B2" "${say[@]}" away wait:2 "shot:wc-$L-chat"
w "text:$GEORGI" wait:3 away "shot:wc-$L-old"
w "text:$IVAN" wait:1 "click:converse-roster .dropdown-toggle" wait:1 "shot:wc-$L-menu" \
  "click:converse-roster .dropdown-menu.show a, converse-roster .dropdown-menu.show button" \
  "until:.modal.show input[name=jid]" wait:1 "click:.modal.show input[name=name]" "type:$PETAR" \
  "click:.modal.show input[name=jid]" type:petar@$D wait:1 "text:petar@$D" wait:1 away "shot:wc-$L-add" key:Escape wait:1
w "click:a.show-profile" "until:.modal.show .btn-danger" wait:1 away "shot:wc-$L-logout"
PRIVATE=1 bash webchat.sh start "$L" 1100x800
w "${fill[@]}" away "shot:wc-$L-private"
