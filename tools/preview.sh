#!/bin/bash
# Build the blog with drafts and future-dated posts into a new random, unlisted folder on chatrix.eu
# (same place and registry as the /link skill) and print the preview URLs.
#   tools/preview.sh [slug]     slug = post file name, for the printed links
#   remove later: /root/.claude/skills/link/link.sh --remove link-<hex>
#
# The templates load files from the site root (href="/css/styles.css"), which
# is right on blog.chatrix.one but points outside the preview folder, so the
# page would show unstyled. After the build, every root path in the HTML and
# CSS is rewritten into the folder. Protocol-relative "//host" is left alone.
set -euo pipefail
cd "$(dirname "$0")/.."
SITE=/var/www/chatrix.eu/site
REG=/root/.claude/skills/link/links.tsv
N=link-$(openssl rand -hex 16)
D=$SITE/$N
slug=${1:-}

hugo --quiet -D -F --baseURL "https://chatrix.eu/$N/" -d "$D"
find "$D" -name '*.html' -print0 | xargs -0 -r sed -i -E \
  "s#(href|src|srcset|poster|content|action)=\"/([^/\"])#\1=\"/$N/\2#g; s#(href|src|srcset|poster|content|action)=\"/\"#\1=\"/$N/\"#g"
# Hugo itself already puts the folder in front of some links: not twice
find "$D" -name '*.html' -print0 | xargs -0 -r sed -i "s#/$N/$N/#/$N/#g"
find "$D" -name '*.css' -print0 | xargs -0 -r sed -i -E \
  "s#url\((['\"]?)/([^/])#url(\1/$N/\2#g"
chmod -R a+rX "$D"
printf '%s\t%s\t%s\t%s\t%s\n' "$(date '+%Y-%m-%d %H:%M')" "$N" \
  "blog preview${slug:+: $slug} (en+bg, full hugo site with drafts)" "$PWD" live >> "$REG"

base=https://chatrix.eu/$N
urls=("$base/" "$base/css/styles.css")
[[ -n $slug ]] && urls+=("$base/en/posts/$slug/" "$base/posts/$slug/")
for u in "${urls[@]}"; do
  echo "$(curl -s -o /dev/null -w '%{http_code}' "$u") $u"
done
