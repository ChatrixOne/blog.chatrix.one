#!/bin/bash
# Runs on chatrix.eu as root. Copies the ejabberd release (program only: no
# conf, no database, no logs, so no keys or passwords) and these scripts into
# NUC CT 140, where server-setup.sh builds the fake chatrix.one.
# Usage: tools/screenshots/sync-to-nuc.sh [--dry-run]
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOTFS=/tank/subvol-140-disk-0          # CT 140 root disk on the NUC host (unprivileged: CT root = host uid 100000)
extra=()
[[ ${1:-} == --dry-run ]] && extra+=(--dry-run --itemize-changes)

# Fail closed: the release folder must hold only the program.
for d in /opt/ejabberd-26.09/*; do
  case ${d##*/} in bin|erts-*|lib|releases) ;; *) echo "unexpected $d" >&2; exit 1 ;; esac
done
rsync -a --delete "${extra[@]}" --chown=100000:100000 -e ssh /opt/ejabberd-26.09/ "nuc:$ROOTFS/opt/ejabberd-26.09/"
rsync -a --delete "${extra[@]}" --chown=100000:100000 -e ssh \
  --rsync-path="mkdir -p $ROOTFS/srv/blog-screens/tools && chown 100000:100000 $ROOTFS/srv/blog-screens && rsync" \
  "$HERE/" "nuc:$ROOTFS/srv/blog-screens/tools/"
