#!/bin/bash
# All pictures of the Profanity guide in one language, in the CT as root:
#   profanity-guide.sh en|bg      (about 1 minute; "webchat.sh stop" first)
# Uses term.sh (isolated terminal) and static/files/profanity/ that the guide offers
# for download, so the pictures also test them. Shots: prof-<lang>-<name>.png
set -euo pipefail
L=${1:-}; D=chatrix.one; S=/srv/blog-screens; H=$S/term/home; ROOM=servers@conference.$D
PATH=$PATH:/usr/local/bin; cd "$S/tools"
case $L in
en) IVAN=Ivan; MARIA=Maria; ELENA=Elena
    I1="The new kernel is installed. When can we reboot the web server?"
    G1="Tonight at 23:00. The backup finishes at 22:30."
    I2="Good. How much free space is left on it?"
    G2="And here is my password: hunter2"
    R1="Welcome! We will share the nightly reports here."
    G3="Great, everything about the servers in one place." ;;
bg) IVAN=Иван; MARIA=Мария; ELENA=Елена
    I1="Новото ядро е инсталирано. Кога можем да рестартираме уеб сървъра?"
    G1="Тази вечер в 23:00. Резервното копие приключва в 22:30."
    I2="Добре. Колко свободно място остава на него?"
    G2="А ето и паролата ми, password: hunter2"
    R1="Добре дошли! Тук ще споделяме нощните отчети."
    G3="Чудесно, всичко за сървърите е на едно място." ;;
*) echo "usage: profanity-guide.sh en|bg" >&2; exit 1 ;;
esac
t() { ./term.sh "$@"; }
c() { t line "$1"; sleep "${2:-0.4}"; }
seed() { printf '%s\0' "$@" | su audit -s /bin/bash -c "cd $S/tools && xargs -0 $S/venv/bin/python seed.py" >"$S/runs/seed.log" 2>&1 || { tail -3 "$S/runs/seed.log" >&2; return 1; }; }
put() { install -D -m644 -o audit -g audit "$1" "$2"; }

./term.sh stop
[[ $H == /srv/blog-screens/term/home ]] && rm -rf "$H/.local/share/profanity" "$H/.config/profanity" "$H/plugins"
blogctl destroy_room servers "conference.$D" >/dev/null 2>&1 || true
for x in "ivan $IVAN" "maria $MARIA" "elena $ELENA"; do set -- $x
  blogctl add_rosteritem georgi $D "$1" $D "$2" "" both >/dev/null
  blogctl remove_mam_for_user_with_peer georgi $D "$1@$D" >/dev/null
done
seed forget georgi
blogctl private_set georgi $D '<storage xmlns="storage:bookmarks"/>' >/dev/null   # rooms of the last run
put profanity/chatrix-theme.txt "$H/.config/profanity/themes/chatrix"
put profanity/inputrc.txt "$H/.config/profanity/inputrc"
for p in run guard remind; do put "profanity/$p.lua" "$H/plugins/$p.lua"; done
printf '%s' "$(awk '$1=="georgi"{print $2}' "$S/accounts")" > "$S/term/pw"
chown -R audit:audit "$H/.config" "$H/plugins"

./term.sh start 100x23 >/dev/null
runuser -u audit -- env HOME="$H" bash -c 'pass insert -m -f xmpp/georgi >/dev/null' < "$S/term/pw"; rm "$S/term/pw"
c clear; c profanity 1.5
c "/splash off"; c "/theme load chatrix"; c "/account add georgi"; c "/account set georgi jid georgi@$D"
c '/account set georgi eval_password "pass xmpp/georgi"'; c "/account set georgi resource laptop"
c "/autoconnect set georgi"
for x in "/omemo policy always" "/omemo trustmode blind" "/time console set %H:%M" "/time chat set %H:%M" "/time muc set %H:%M" \
  "/resource message off" "/statusbar show name" "/roster hide empty" "/roster count off"; do c "$x" 0.2; done
c "/connect georgi" 3; c "/omemo gen" 2; c "/save"; c "/quit" 1; c clear
c profanity 4; t shot "prof-$L-connect"

for p in run guard remind; do c "/plugins install ~/plugins/$p.lua"; c "/plugins enable $p.lua"; done
seed online ivan 75 & ivan=$!; trap 'kill $ivan 2>/dev/null || true' EXIT; sleep 1.5
t rows 13; c "/msg ivan@$D" 3; c "/clear"
seed say ivan georgi "$I1"; sleep 0.7
t type ">"; t key Tab; sleep 0.3; c "$G1" 1
seed say ivan georgi "$I2"; sleep 0.7; t shot "prof-$L-chat"
c '/run "df -h --output=size,used,avail,pcent /"' 1; c "$G2" 1; t shot "prof-$L-plugins"
c "/omemo fingerprint" 0.8
fp=$(t text | tr -d ' \n' | grep -oE '([0-9a-f]{8}-){7}[0-9a-f]{8}' | tail -1); [[ -n $fp ]]
c "/omemo trust $fp" 0.6; c "/clear"; c "/omemo fingerprint" 0.6; t shot "prof-$L-trust"

# without Maria: her phone would join again and own the room when it is destroyed
seed group ivan "$ROOM" servers georgi elena
kill $ivan 2>/dev/null || true; seed online ivan 75 "$ROOM" & ivan=$!; sleep 1.5
c "/join $ROOM" 2.5; c "/clear"; seed say ivan "room:$ROOM" "$R1"; sleep 1; c "$G3" 1; t shot "prof-$L-room"
t rows 23; c "/xmlconsole" 0.6; c "/clear"; t key M-1; sleep 0.2; c "/ping" 1; c "/win xmlconsole" 0.6; t shot "prof-$L-xml"
c "/quit" 1

# The opening picture: Profanity in tmux, next to the plugin in vim.
./term.sh start 132x24 >/dev/null
t tmux set -g status on; t tmux set -g status-style "bg=#2eb88a,fg=#11151c"; t tmux set -g status-right "%H:%M "
t tmux set -g pane-border-style "fg=#3a4454"; t tmux set -g pane-active-border-style "fg=#2eb88a"; t tmux rename-window ops
c clear; c profanity 4; c "/roster hide"; c "/msg ivan@$D" 2.5
t tmux split-window -h -l 58 "vim -c 'syntax on | set number nowrap noruler laststatus=0 background=dark' ~/plugins/run.lua"
sleep 1; t tmux select-pane -L; sleep 0.6; t shot "prof-$L-tmux"
