#!/bin/bash
# Runs inside NUC CT 140 as root. A FAKE chatrix.one for blog screenshots.
#
# - ejabberd (same release as production, copied by sync-to-nuc.sh) on
#   127.0.0.1 only, ports 5322 (STARTTLS), 5323 (direct TLS), 5443 (upload).
#   No server-to-server, so this fake domain never talks to the real network.
# - A second dnsmasq on 127.0.0.2 tells the blog emulator where "chatrix.one"
#   lives, but ONLY for the XMPP records (SRV) and upload.chatrix.one.
#   The website chatrix.one still resolves to the real server, so the
#   emulator's browser shows the real site. The audit DNS (127.0.0.1,
#   chatrix.test) is not touched.
# - Self-signed certificate, 90 days; its key never leaves this container.
# - People from the blog posts: maria (the reader, on the emulator), ivan,
#   elena, georgi, petar. Passwords in $S/accounts (test only).
# Idempotent: safe to run again.
set -euo pipefail
D=chatrix.one
S=/srv/blog-screens
E=/opt/ejabberd-26.09
X=$S/xmpp
[[ -x $E/bin/ejabberdctl ]] || { echo "no ejabberd in $E: run sync-to-nuc.sh first" >&2; exit 1; }
id ejabberd >/dev/null 2>&1 || useradd --system --home-dir "$X" --shell /usr/sbin/nologin ejabberd
mkdir -p "$X"/{conf,db,logs}
# folders the phone scripts (user audit) write to
install -d -o audit -g audit "$S/omemo" "$S/runs" "$S/runs/shots"

# Certificate with every name the app may ask for.
if [[ ! -s $X/conf/server.pem ]] || ! openssl x509 -checkend 604800 -noout -in "$X/conf/server.pem"; then
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 90 \
    -subj "/CN=$D" -addext "subjectAltName=DNS:$D,DNS:conference.$D,DNS:upload.$D" \
    -keyout "$X/conf/key.pem" -out "$X/conf/cert.pem" 2>/dev/null
  cat "$X/conf/cert.pem" "$X/conf/key.pem" > "$X/conf/server.pem"
  rm "$X/conf/key.pem"
fi

cat > "$X/conf/ejabberdctl.cfg" <<'EOF'
ERLANG_NODE=blogxmpp@localhost
INET_DIST_INTERFACE=127.0.0.1
ERL_EPMD_ADDRESS=127.0.0.1
ERL_DIST_PORT=5211
EOF

# Modules and options follow production (chatrix.eu ejabberd.yml), minus what
# needs the outside world (s2s, captcha, RTBL, STUN, fail2ban, SQL).
cat > "$X/conf/ejabberd.yml" <<EOF
# Blog screenshot server (tools/screenshots/server-setup.sh). Loopback only.
hosts:
  - $D
loglevel: 3
hide_sensitive_log_data: true
certfiles:
  - $X/conf/server.pem
auth_password_format: scram
disable_sasl_mechanisms:
  - X-OAUTH2
s2s_access: none
# default: one new account per address in 10 min, too slow for repeated takes
registration_timeout: infinity
listen:
  - port: 5322
    ip: "127.0.0.1"
    module: ejabberd_c2s
    starttls_required: true
    max_stanza_size: 262144
    shaper: c2s_shaper
    access: c2s
  - port: 5323
    ip: "127.0.0.1"
    module: ejabberd_c2s
    tls: true
    max_stanza_size: 262144
    shaper: c2s_shaper
    access: c2s
  - port: 5443
    ip: "127.0.0.1"
    module: ejabberd_http
    tls: true
    request_handlers:
      /upload: mod_http_upload
      /invites: mod_invites
      /websocket: ejabberd_http_ws
acl:
  local:
    user_regexp: ""
access_rules:
  local:
    allow: local
  c2s:
    allow: all
  muc_create:
    allow: local
  pubsub_createnode:
    allow: local
  upload_access:
    allow: local
shaper:
  normal: 1000000
shaper_rules:
  c2s_shaper: normal
modules:
  mod_adhoc: {}
  mod_admin_extra: {}
  mod_auth_fast:
    token_lifetime: 14days
  mod_avatar: {}
  mod_blocking: {}
  mod_caps: {}
  mod_carboncopy: {}
  mod_client_state: {}
  mod_configure: {}
  mod_disco: {}
  mod_http_upload:
    access: upload_access
    put_url: https://upload.$D:5443/upload
    docroot: $X/upload
    max_size: 20971520
    # as in production: the webchat reads files with fetch()
    custom_headers:
      "Access-Control-Allow-Origin": "*"
      "Access-Control-Allow-Methods": "GET,HEAD,PUT,OPTIONS"
      "Access-Control-Allow-Headers": "Content-Type"
  # accounts by invite only, as on the real server: blogctl generate_invite chatrix.one
  mod_invites:
    access_create_account: local
    landing_page: https://{{ host }}/invites/{{ invite.token }}
    site_name: Chatrix.One
  mod_last: {}
  mod_mam:
    assume_mam_usage: true
    default: always
  mod_muc:
    access: all
    access_create: muc_create
    access_persistent: muc_create
    access_mam:
      - allow
    default_room_options:
      mam: true
  mod_muc_admin: {}
  mod_offline: {}
  mod_ping: {}
  mod_privacy: {}
  mod_private: {}
  mod_pubsub:
    access_createnode: pubsub_createnode
    plugins:
      - flat
      - pep
    force_node_config:
      storage:bookmarks:
        access_model: whitelist
  mod_push: {}
  mod_register:
    allow_modules:
      - mod_invites
  mod_roster:
    versioning: true
  mod_stream_mgmt:
    resend_on_timeout: if_offline
  mod_vcard:
    search: false
  mod_vcard_xupdate: {}
  mod_version:
    show_os: false
EOF
mkdir -p "$X/upload"
: > "$X/conf/inetrc"  # ejabberdctl looks for it
chown -R ejabberd:ejabberd "$X"; chmod 600 "$X/conf/server.pem"

cat > /usr/local/bin/blogctl <<EOF
#!/bin/sh
# ejabberdctl for the blog screenshot server
export ELIXIR_ERL_OPTIONS=+fnu LANG=C.UTF-8 LC_ALL=C.UTF-8
exec $E/bin/ejabberdctl --config-dir $X/conf --logs $X/logs --spool $X/db "\$@"
EOF
chmod 755 /usr/local/bin/blogctl

cat > /etc/systemd/system/blog-xmpp.service <<EOF
[Unit]
Description=Fake chatrix.one for blog screenshots (loopback only)
After=network.target
[Service]
User=ejabberd
ExecStart=/usr/local/bin/blogctl foreground
ExecStop=/bin/sh -c '/usr/local/bin/blogctl stop && /usr/local/bin/blogctl stopped'
[Install]
WantedBy=multi-user.target
EOF

# Only the XMPP records of chatrix.one are faked; the website stays real.
cat > /etc/systemd/system/blog-dns.service <<EOF
[Unit]
Description=DNS for the blog emulator (XMPP of chatrix.one -> 10.0.2.2)
After=network.target
[Service]
ExecStartPre=/bin/sh -c 'ip addr show lo | grep -q 127.0.0.2/ || ip addr add 127.0.0.2/8 dev lo'
ExecStart=/usr/sbin/dnsmasq --keep-in-foreground --no-resolv --no-hosts \\
  --server=9.9.9.9 --listen-address=127.0.0.2 --bind-interfaces \\
  --srv-host=_xmpp-client._tcp.$D,blogxmpp.test,5322,0,5 \\
  --srv-host=_xmpps-client._tcp.$D,blogxmpp.test,5323,0,5 \\
  --address=/blogxmpp.test/10.0.2.2 --address=/upload.$D/10.0.2.2
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
# not enabled at boot: started by run.sh when a screenshot session begins
systemctl restart blog-xmpp.service blog-dns.service
for _ in $(seq 60); do /usr/local/bin/blogctl status >/dev/null 2>&1 && break; sleep 1; done

if [[ ! -s $S/accounts ]]; then
  for u in maria ivan elena georgi petar; do echo "$u $(openssl rand -hex 12)"; done > "$S/accounts"
fi
chmod 600 "$S/accounts"
while read -r u p; do
  /usr/local/bin/blogctl check_account "$u" "$D" >/dev/null 2>&1 || /usr/local/bin/blogctl register "$u" "$D" "$p" >/dev/null
  /usr/local/bin/blogctl check_account "$u" "$D" >/dev/null || { echo "user $u missing" >&2; exit 1; }
done < "$S/accounts"
chown -R audit:audit "$S/accounts"

echo "xmpp: $(systemctl is-active blog-xmpp), dns: $(systemctl is-active blog-dns)"
dig +short @127.0.0.2 SRV _xmpp-client._tcp.$D
dig +short @127.0.0.2 A $D
