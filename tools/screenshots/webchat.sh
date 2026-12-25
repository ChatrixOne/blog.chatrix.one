#!/bin/bash
# Webchat screenshots (Converse.js at https://chatrix.one/webchat/), NUC CT 140.
#
#   webchat.sh push                on chatrix.eu, root: copy the page and its files into the CT
#   webchat.sh start en|bg [WxH]   in the CT, root, after server-setup.sh: open the browser
#                                  PRIVATE=1: a private (incognito) window
#   webchat.sh stop                in the CT, root
#
# The page and every file are the real ones from https://chatrix.one/webchat/, the
# address bar is real, but the chat goes to the FAKE chatrix.one of server-setup.sh:
# nginx on 127.0.0.1:443 serves the files and passes /websocket to it. The browser
# can open chatrix.one and upload.chatrix.one on this machine and nothing else
# (--host-resolver-rules), so a test login can never reach the real server.
# Drive the browser with webchat.py.
set -euo pipefail
S=/srv/blog-screens; W=$S/webchat; D=chatrix.one
SITE=/var/www/chatrix.eu   # the same Converse.js release as on chatrix.one, checked in push

case ${1:-} in
push)
  t=$(mktemp -d -p /var/tmp); trap 'rm -rf "${t:?}"' EXIT
  mkdir -p "$t/webchat-theme" "$t/fonts"
  curl -fsS -m 20 "https://$D/webchat/" -o "$t/page.html"
  for f in favicon.svg favicon-light.svg favicon-dark.svg webchat-theme/theme.css fonts/IBMPlexSans-SemiBold.woff2; do
    curl -fsS -m 20 "https://$D/$f" -o "$t/$f"
  done
  curl -fsS -m 30 "https://$D/webchat/converse.min.js" | cmp -s - "$SITE/conversejs/converse.min.js" \
    || { echo "chatrix.eu and $D have different webchat versions" >&2; exit 1; }
  cp -r "$SITE/conversejs" "$t/webchat"
  find "$t/webchat" -name '*.map' -delete
  tar -C "$t" -cz . | ssh nuc "pct exec 140 -- bash -c 'mkdir -p $W/www && tar -xz -C $W/www'"
  echo pushed; exit 0 ;;
stop|start) [[ $(hostname) == android-test ]] || { echo "only in CT 140 android-test" >&2; exit 1; } ;;
*) echo "usage: webchat.sh push | start en|bg [WxH] | stop" >&2; exit 1 ;;
esac

systemctl stop blog-browser blog-wm blog-screen blog-web 2>/dev/null || true
[[ $1 == stop ]] && { echo stopped; exit 0; }

lang=${2:-}; size=${3:-1100x720}
[[ $lang == en || $lang == bg ]] || { echo "en or bg?" >&2; exit 1; }
[[ $size =~ ^([0-9]{3,4})x([0-9]{3,4})$ ]] || { echo "bad size $size" >&2; exit 1; }
w=${BASH_REMATCH[1]}; h=${BASH_REMATCH[2]}
systemctl is-active -q blog-xmpp || { echo "run server-setup.sh first" >&2; exit 1; }

cat > "$W/nginx.conf" <<CONF
daemon off; pid $W/nginx.pid; error_log $W/error.log; user www-data; worker_processes 1;
events {}
http {
  include /etc/nginx/mime.types; types { application/wasm wasm; } access_log $W/access.log;
  map \$http_upgrade \$up { default upgrade; '' close; }
  server {
    listen 127.0.0.1:443 ssl; server_name $D;
    ssl_certificate $S/xmpp/conf/server.pem; ssl_certificate_key $S/xmpp/conf/server.pem;
    root $W/www;
    location = /webchat { return 301 /webchat/; }
    location = /webchat/ { try_files /page.html =404; }
    location = /websocket {
      proxy_pass https://127.0.0.1:5443; proxy_ssl_verify off; proxy_http_version 1.1;
      proxy_set_header Host \$host; proxy_set_header Upgrade \$http_upgrade;
      proxy_set_header Connection \$up; proxy_read_timeout 1h;
    }
  }
}
CONF
chmod -R a+rX "$W/www"
run() { systemd-run --quiet --collect "$@"; }
run --unit=blog-web nginx -c "$W/nginx.conf"
# Two real pixels for each one, so the text stays sharp in the blog.
run --unit=blog-screen --uid=audit Xvfb :7 -screen 0 "$((w * 2))x$((h * 2))x24" -nolisten tcp
sleep 1
run --unit=blog-wm --uid=audit -E DISPLAY=:7 openbox

P=$W/home; rm -rf "${P:?}"; install -d -o audit -g audit "$P" "$P/.pki/nssdb"
su audit -s /bin/bash -c "certutil -N -d sql:$P/.pki/nssdb --empty-password &&
  certutil -A -d sql:$P/.pki/nssdb -n blog -t 'CP,,' -i /dev/stdin" < "$S/xmpp/conf/cert.pem"
# no "Save password?" bubble in the pictures
su audit -s /bin/bash -c "mkdir -p $P/profile/Default && cat > $P/profile/Default/Preferences" \
  <<< '{"credentials_enable_service":false,"profile":{"password_manager_enabled":false}}'
[[ $lang == bg ]] && { l=bg; loc=bg_BG.UTF-8; } || { l=en-US; loc=C.UTF-8; }
run --unit=blog-browser --uid=audit -E DISPLAY=:7 -E "HOME=$P" -E LANGUAGE="${l%-*}" -E LANG="$loc" -E TZ=Europe/Sofia \
  chromium --user-data-dir="$P/profile" --lang="$l" --accept-lang="$l" --no-first-run \
  --no-default-browser-check --no-sandbox --test-type --password-store=basic \
  --disable-features=Translate,PasswordManagerOnboarding --disable-background-networking \
  --disable-component-update --disable-sync --force-device-scale-factor=2 \
  --window-position=0,0 --window-size="$w,$h" --start-maximized \
  --host-resolver-rules="MAP $D 127.0.0.1,MAP upload.$D 127.0.0.1,MAP * ~NOTFOUND" \
  --remote-debugging-port=9333 --remote-allow-origins='*' ${PRIVATE:+--incognito} "https://$D/webchat/"
for _ in $(seq 20); do curl -fs -m 2 http://127.0.0.1:9333/json >/dev/null && break; sleep 0.5; done
echo "web: $(systemctl is-active blog-web), screen: $(systemctl is-active blog-screen), browser: $(systemctl is-active blog-browser)"
