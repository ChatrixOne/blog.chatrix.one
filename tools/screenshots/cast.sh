#!/bin/bash
# Runs inside NUC CT 140 as root. Contact lists of the blog's people, with the
# names shown in the given language. Everyone has Maria; Ivan, Elena and Georgi
# also know each other. Petar knows only Maria (and has no picture).
# Usage: cast.sh en|bg
set -euo pipefail
D=chatrix.one
C=/usr/local/bin/blogctl
case ${1:-} in
  en) declare -A N=([maria]=Maria [ivan]=Ivan [elena]=Elena [georgi]=Georgi [petar]=Petar) ;;
  bg) declare -A N=([maria]=Мария [ivan]=Иван [elena]=Елена [georgi]=Георги [petar]=Петър) ;;
  *) echo "usage: cast.sh en|bg" >&2; exit 1 ;;
esac
pair() { # both directions, mutual subscription
  $C add_rosteritem "$1" $D "$2" $D "${N[$2]}" "" both >/dev/null
  $C add_rosteritem "$2" $D "$1" $D "${N[$1]}" "" both >/dev/null
}
for u in ivan elena georgi petar; do pair maria "$u"; done
pair ivan elena; pair ivan georgi; pair elena georgi
echo "maria's contacts: $($C get_roster maria $D 2>/dev/null | awk '{print $1}' | tr '\n' ' ')"
