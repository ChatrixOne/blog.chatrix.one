#!/bin/bash
# A real terminal (Alacritty) for screenshots of terminal programs, in the CT as root.
# The program runs as user audit in tmux, in a home of its own ($H) and in a private
# network: only the test server is there, as chatrix.one:5222 and :5443 (two socat
# bridges over unix sockets), so test logins can never reach the real one. "start"
# checks that and stops when anything else answers. (IPAddressDeny= does nothing in
# an unprivileged container.)
#   term.sh start [COLSxROWS]      default 108x30
#   term.sh key <tmux keys...>     e.g. key M-3, key Tab, key Enter
#   term.sh type <text>            literal text, no Enter
#   term.sh line <text>            literal text + Enter
#   term.sh text                   the screen as plain text
#   term.sh rows <N>               change the height of the window
#   term.sh tmux <args...>         any tmux command, e.g. split-window
#   term.sh shot <name>            /srv/blog-screens/runs/shots/<name>.png
#   term.sh stop
set -euo pipefail
S=/srv/blog-screens; T=$S/term; H=$T/home; U=audit; DPY=:8
run=(runuser -u $U -- env HOME=$H XDG_RUNTIME_DIR=$T/run DISPLAY=$DPY LANG=C.UTF-8)
tm() { "${run[@]}" tmux -S "$T/run/tmux" "$@"; }
unit() { local n=$1; shift; systemctl reset-failed "$n" 2>/dev/null || true
  systemd-run --quiet --unit="$n" --uid=$U \
    -E HOME=$H -E XDG_RUNTIME_DIR=$T/run -E DISPLAY=$DPY -E LANG=C.UTF-8 -E TZ=Europe/Sofia -E SHELL=/bin/bash \
    -E LIBGL_ALWAYS_SOFTWARE=1 --working-directory=$H "$@"; }
units="blog-term blog-tmux blog-term-x blog-out-5222 blog-out-5443 blog-in-5222 blog-in-5443"
stop() { # also waits until systemd forgot the units, or the next start fails
  systemctl stop $units 2>/dev/null || true; systemctl reset-failed $units 2>/dev/null || true
  for _ in $(seq 50); do
    [[ $(systemctl show -p LoadState --value $units | grep -c '^loaded') == 0 ]] && break; sleep 0.1
  done
  rm -f "$T"/run/*.sock; }
inside() { nsenter -t "$(systemctl show -p MainPID --value blog-tmux)" -n -m -- "$@"; }
case ${1:-} in
start)
  g=${2:-108x30}; stop
  install -d -o $U -g $U "$T" "$H" "$H/.config" "$H/.config/alacritty"; install -d -m700 -o $U -g $U "$T/run"
  cat > "$H/.config/alacritty/alacritty.toml" <<'EOT'
[window]
decorations = "None"
padding = { x = 18, y = 14 }
[font]
size = 15
normal = { family = "JetBrains Mono" }
[cursor]
style = { shape = "Beam", blinking = "Never" }
[colors.primary]
background = "#11151c"
foreground = "#d7dce2"
[colors.normal]
black = "#1b212b"
red = "#e06c75"
green = "#2eb88a"
yellow = "#e5c07b"
blue = "#61afef"
magenta = "#c678dd"
cyan = "#4fc1c9"
white = "#c8ced6"
[colors.bright]
black = "#5c6675"
red = "#ff7b86"
green = "#46d9a6"
yellow = "#ffd68a"
blue = "#7cc0ff"
magenta = "#da8ff0"
cyan = "#6fdbe2"
white = "#ffffff"
EOT
  cat > "$H/.tmux.conf" <<'EOT'
set -g default-terminal "tmux-256color"
set -ga terminal-overrides ",alacritty:RGB"
set -sg escape-time 0
set -g status off
EOT
  chown -R $U:$U "$H/.config" "$H/.tmux.conf"
  unit blog-term-x Xvfb $DPY -screen 0 2400x1700x24 -nolisten tcp
  printf '127.0.0.1 localhost chatrix.one conference.chatrix.one upload.chatrix.one\n' > "$T/hosts"
  install -m644 "$S/xmpp/conf/cert.pem" "$T/ca.pem"
  unit blog-tmux -p Type=forking -p PrivateNetwork=yes -p BindReadOnlyPaths="$T/hosts:/etc/hosts" \
    -p BindReadOnlyPaths="$T/ca.pem:/etc/ssl/certs/ca-certificates.crt" -E SSL_CERT_FILE="$T/ca.pem" tmux -S "$T/run/tmux" -f "$H/.tmux.conf" new-session -d -x "${g%x*}" -y "${g#*x}" 'exec bash --norc'
  for x in 5222:5322 5443:5443; do
    unit "blog-out-${x%:*}" socat "UNIX-LISTEN:$T/run/${x%:*}.sock,fork" "TCP:127.0.0.1:${x#*:}"
    systemctl reset-failed "blog-in-${x%:*}" 2>/dev/null || true
    systemd-run --quiet --unit="blog-in-${x%:*}" -p PrivateNetwork=yes -p JoinsNamespaceOf=blog-tmux.service \
      socat "TCP-LISTEN:${x%:*},bind=127.0.0.1,fork,reuseaddr" "UNIX-CONNECT:$T/run/${x%:*}.sock"
  done
  for a in 1.1.1.1/443 80.0.0.1/5222; do
    if inside timeout 3 bash -c "echo > /dev/tcp/$a" 2>/dev/null; then stop; echo "NOT isolated: $a answers" >&2; exit 1; fi
  done
  for _ in $(seq 40); do [[ -S /tmp/.X11-unix/X8 ]] && break; sleep 0.1; done
  unit blog-term alacritty -o "window.dimensions.columns=${g%x*}" -o "window.dimensions.lines=${g#*x}" \
    -e tmux -S "$T/run/tmux" attach
  sleep 2; tm send-keys "PS1='\\[\\e[32m\\]georgi@laptop\\[\\e[0m\\]:\\w\\$ '; clear" Enter
  systemctl is-active $units | tr '\n' ' '; echo ;;
key) shift; tm send-keys "$@" ;;
type) tm send-keys -l -- "$2" ;;
line) tm send-keys -l -- "$2"; tm send-keys Enter ;;
text) tm capture-pane -p ;;
rows)
  [[ $2 =~ ^[0-9]+$ ]] || { echo "bad number" >&2; exit 1; }
  w=$("${run[@]}" xdotool search --class Alacritty | tail -1)
  eval "$("${run[@]}" xdotool getwindowgeometry --shell "$w" | grep -E '^(WIDTH|HEIGHT)=[0-9]+$')"
  now=$(tm display -p '#{client_height}'); pad=28   # 2 x padding.y
  "${run[@]}" xdotool windowsize --sync "$w" "$WIDTH" $(( (HEIGHT - pad) / now * $2 + pad )); sleep 0.5 ;;
tmux) shift; tm "$@" ;;
shot)
  [[ $2 =~ ^[a-zA-Z0-9_-]+$ ]] || { echo "bad name" >&2; exit 1; }
  w=$("${run[@]}" xdotool search --class Alacritty | tail -1)
  "${run[@]}" import -window "$w" "$S/runs/shots/$2.png" ;;
stop) stop ;;
*) sed -n 2,19p "$0" >&2; exit 1 ;;
esac
