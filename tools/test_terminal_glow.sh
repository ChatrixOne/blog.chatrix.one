#!/bin/bash
# Test of static/files/terminal-glow.sh without network and without touching the system:
# every program that installs or changes something is replaced by a harmless stand-in.
#   tools/test_terminal_glow.sh [script]
set -euo pipefail
SCRIPT=$(realpath "${1:-$(dirname "$0")/../static/files/terminal-glow.sh}")
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir "$T/bin" "$T/home"
fake() { printf '#!/bin/bash\n%s\n' "$2" > "$T/bin/$1"; chmod +x "$T/bin/$1"; }
for c in apt-get apt-cache chsh ln tar chown; do fake "$c" 'exit 0'; done
fake sudo 'exec "$@"'
fake zsh 'exit 0'
fake getent 'echo "tester:x:1:1::'"$T"'/home:/bin/bash"'
fake git 'd="${@: -1}"; mkdir -p "$d"; touch "$d/powerlevel10k.zsh-theme" "$d/file"'
# stands in for the Oh My Zsh installer, which moves an old .zshrc away unless told to keep it
fake curl 'cat <<"X"
mkdir -p "$ZSH"; touch "$ZSH/oh-my-zsh.sh"
if [ "${KEEP_ZSHRC:-no}" != yes ] && [ -f "$HOME/.zshrc" ]; then mv "$HOME/.zshrc" "$HOME/.zshrc.pre-oh-my-zsh"; fi
[ -f "$HOME/.zshrc" ] || echo "# template" > "$HOME/.zshrc"
X'
run() { echo y | env -u SUDO_USER HOME="$T/home" USER="$(id -un)" PATH="$T/bin:$PATH" bash "$SCRIPT" > "$T/log" 2>&1 || { cat "$T/log"; exit 1; }; }
die() { echo "FAIL: $*"; exit 1; }

bash -n "$SCRIPT"
echo '# my old zshrc' > "$T/home/.zshrc"; echo '# my old p10k' > "$T/home/.p10k.zsh"; touch -d 2020-01-01 "$T/home/.zshrc"
run
grep -qx '# my old zshrc' "$T"/home/.zshrc.bak.* || die "the backup is not the user's own .zshrc"
grep -qx '# my old p10k' "$T"/home/.p10k.zsh.bak.* || die "the backup is not the user's own .p10k.zsh"
[[ $(stat -c %Y "$T"/home/.zshrc.bak.*) == $(date -d 2020-01-01 +%s) ]] || die "the backup lost its date and owner"
grep -q "alias reload='exec zsh'" "$T/home/.zshrc" || die "reload does not start a fresh Zsh"
sleep 1; run
[[ $(ls "$T"/home/.zshrc.bak.* | wc -l) == 2 ]] || die "a second run must keep the first backup"
echo OK
