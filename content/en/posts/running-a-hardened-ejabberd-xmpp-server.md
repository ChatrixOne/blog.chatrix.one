---
title: "Running a Hardened ejabberd XMPP Server with Bot-Proof Registration"
date: "2026-05-21"
author: "Chatrix.One"
tags: ["ejabberd", "xmpp", "self-hosting", "privacy", "linux", "nginx", "security", "hardening"]
description: "A complete guide to spinning up a production-ready ejabberd XMPP server on Debian/Ubuntu, with DNS, SSL, nginx reverse proxy, firewall rules, and invite-only registration behind hCaptcha."
image: "/images/posts/running-a-hardened-ejabberd-xmpp-server/running-a-hardened-ejabberd-xmpp-server.jpg"
draft: true
---

So you want to run your own XMPP server. Not because it is trendy, but because you want a communication platform you actually control, with no ads, no telemetry, and no terms of service that change every six months. Good reasons all of them.

This guide walks through the entire process from a fresh VPS to a fully working, hardened ejabberd server with bot-proof registration. Every configuration file is shown in full. Every command is ready to copy and paste.

The end result is a server that:

- Runs ejabberd 26.x with modern XMPP extensions
- Uses nginx as a reverse proxy with proper TLS
- Protects registration with hCaptcha and, if you want, an AbuseIPDB check
- Issues single-use invite tokens instead of open registration
- Blocks bots at multiple layers before they ever touch ejabberd
- Keeps the Erlang runtime locked to localhost
- Routes all admin access through nginx with IP restrictions
- Opens only the ports it really needs

This guide assumes a fresh Debian 12, Debian 13 or Ubuntu 24.04 VPS, and that you are logged in as root (or use `sudo -i`). A 2 core / 2 GB RAM machine is plenty for a community server of a few hundred users.

---

## Part 1: DNS Records

Before touching the server, get your DNS right. XMPP uses SRV records to tell clients and other servers which host and port to connect to. Without them they fall back to the default ports on `domain.tld` itself, and nobody can find the Direct TLS ports.

Replace `domain.tld` with your actual domain everywhere below.

### A and AAAA Records

Add the AAAA records only if your server really has a working IPv6 address.

```
domain.tld.               A      YOUR_SERVER_IPV4
domain.tld.               AAAA   YOUR_SERVER_IPV6
conference.domain.tld.    A      YOUR_SERVER_IPV4
conference.domain.tld.    AAAA   YOUR_SERVER_IPV6
upload.domain.tld.        A      YOUR_SERVER_IPV4
upload.domain.tld.        AAAA   YOUR_SERVER_IPV6
proxy.domain.tld.         A      YOUR_SERVER_IPV4
proxy.domain.tld.         AAAA   YOUR_SERVER_IPV6
pubsub.domain.tld.        A      YOUR_SERVER_IPV4
pubsub.domain.tld.        AAAA   YOUR_SERVER_IPV6
```

### SRV Records for Client Connections (c2s)

```
_xmpp-client._tcp.domain.tld.   SRV   0 5 5222 domain.tld.
_xmpps-client._tcp.domain.tld.  SRV   0 5 5223 domain.tld.
```

### SRV Records for Server Federation (s2s)

```
_xmpp-server._tcp.domain.tld.            SRV   0 5 5269 domain.tld.
_xmpps-server._tcp.domain.tld.           SRV   0 5 5270 domain.tld.
_xmpp-server._tcp.conference.domain.tld. SRV   0 5 5269 domain.tld.
_xmpps-server._tcp.conference.domain.tld. SRV  0 5 5270 domain.tld.
```

### TXT Records

```
domain.tld.   TXT   "v=spf1 ip4:YOUR_SERVER_IPV4 -all"
```

If you plan to send email from the server (for notifications), also add a DMARC record:

```
_dmarc.domain.tld.   TXT   "v=DMARC1; p=reject; rua=mailto:admin@domain.tld"
```

### SRV for STUN/TURN (voice and video calls)

```
_stun._udp.domain.tld.   SRV   0 5 3478 domain.tld.
_turn._udp.domain.tld.   SRV   0 5 3478 domain.tld.
_stuns._tcp.domain.tld.  SRV   0 5 5349 domain.tld.
_turns._tcp.domain.tld.  SRV   0 5 5349 domain.tld.
```

Give DNS changes 10-15 minutes to propagate before continuing.

---

## Part 2: OS Install and Hardening

### Update the system

```bash
apt update && apt full-upgrade -y
apt install -y cron curl fail2ban sudo vim
```

### Create a non-root admin user

```bash
adduser xmppadmin
usermod -aG sudo xmppadmin
```

Do not call this user `admin`. Ubuntu already has a group with that name, and the command stops with an error. If you choose another name, use it in the commands below too.

### Harden SSH

Open the SSH config:

```bash
vim /etc/ssh/sshd_config
```

Set these values (add or change existing lines):

```
Port 2222
PermitRootLogin prohibit-password
PasswordAuthentication no
PubkeyAuthentication yes
X11Forwarding no
AllowTcpForwarding no
MaxAuthTries 3
LoginGraceTime 20
KbdInteractiveAuthentication no
```

A note on `PermitRootLogin`: `no` is fine if you never need root SSH access, and `prohibit-password` is a good middle ground. It allows root login with SSH keys only (no password), which keeps your options open while still preventing brute force attacks. Whatever you choose, make it explicit. The compiled default varies between distributions and relying on it is asking for surprises.

Copy your public key to the server before restarting SSH:

```bash
# Run this on your LOCAL machine, not the server
ssh-copy-id -p 22 xmppadmin@YOUR_SERVER_IP
```

If the answer is `Permission denied (publickey)`, your provider set up the server for keys only, and the new user has none yet. In that case, copy the key of root. Run this on the server:

```bash
install -d -m 700 -o xmppadmin -g xmppadmin /home/xmppadmin/.ssh
install -m 600 -o xmppadmin -g xmppadmin /root/.ssh/authorized_keys /home/xmppadmin/.ssh/
```

Validate the config before restarting. A typo in sshd_config that locks you out is no fun:

```bash
sshd -t && echo "Config OK"
sshd -T | grep passwordauthentication
```

The last line must say `passwordauthentication no`. If it says `yes`, a file in `/etc/ssh/sshd_config.d/` overrides your setting, so change it there too.

Then restart SSH. Ubuntu 24.04 opens the SSH port through a separate unit, so it needs a different command:

```bash
# Debian
systemctl restart ssh

# Ubuntu 24.04
systemctl daemon-reload && systemctl restart ssh.socket
```

Open a second terminal and test the login on the new port (`ssh -p 2222 xmppadmin@YOUR_SERVER_IP`) before closing your current session. This is not optional. Always keep two sessions open when making SSH changes.

### Disable unnecessary services

Services you do not need are services that can be exploited. On an XMPP server you typically do not need any of these:

```bash
systemctl disable --now rpcbind rpcbind.socket
systemctl disable --now ModemManager
systemctl disable --now avahi-daemon
```

If a command answers that the unit does not exist, it is not installed, and that is fine.

Check what else is running:

```bash
systemctl list-units --type=service --state=running
```

Question anything unfamiliar. Cloud providers often install agents and tools you did not ask for. Review them.

### Configure the firewall

This guide uses a small iptables script. It sets the same rules for IPv4 and IPv6, and it switches to the default DROP policy last. If you set the DROP policy first over SSH, you cut off your own connection before the rule that allows it exists.

`YOUR_TRUSTED_IP` is the address you connect from. Use this only if that address does not change. Otherwise set `SSH_FROM="0.0.0.0/0"`, because login works only with your key anyway. The script allows SSH over IPv4 only. Before you run the script, find out where your provider offers a rescue console, in case you lock yourself out.

```bash
apt install -y iptables iptables-persistent
vim /usr/local/sbin/firewall.sh
```

```bash
#!/bin/bash
set -euo pipefail

SSH_FROM="YOUR_TRUSTED_IP"
SSH_PORT=2222

for ipt in iptables ip6tables; do
    # Stay reachable while the rules are rebuilt
    $ipt -P INPUT ACCEPT
    $ipt -F INPUT

    # Loopback and answers to our own connections
    $ipt -A INPUT -i lo -j ACCEPT
    $ipt -A INPUT -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT

    # Web
    $ipt -A INPUT -p tcp -m multiport --dports 80,443 -j ACCEPT
    # XMPP clients, then XMPP servers
    $ipt -A INPUT -p tcp -m multiport --dports 5222,5223 -j ACCEPT
    $ipt -A INPUT -p tcp -m multiport --dports 5269,5270 -j ACCEPT
    # Direct file transfers between clients (mod_proxy65)
    $ipt -A INPUT -p tcp --dport 7777 -j ACCEPT
    # STUN/TURN for calls, and the ports that relay them
    $ipt -A INPUT -p udp --dport 3478 -j ACCEPT
    $ipt -A INPUT -p tcp --dport 5349 -j ACCEPT
    $ipt -A INPUT -p udp --dport 49152:65535 -j ACCEPT
done

# Ping, with a limit
iptables -A INPUT -p icmp -m limit --limit 10/s --limit-burst 20 -j ACCEPT
# IPv6 does not work without ICMPv6
ip6tables -A INPUT -p ipv6-icmp -j ACCEPT

# SSH
iptables -A INPUT -s "$SSH_FROM" -p tcp --dport "$SSH_PORT" -j ACCEPT

# Everything else is dropped. This comes last on purpose.
for ipt in iptables ip6tables; do
    $ipt -P FORWARD DROP
    $ipt -P OUTPUT ACCEPT
    $ipt -P INPUT DROP
done

netfilter-persistent save
```

```bash
chmod 700 /usr/local/sbin/firewall.sh
/usr/local/sbin/firewall.sh
```

Check from a second terminal that you can still log in. `netfilter-persistent` saves the rules in `/etc/iptables/` and loads them at every start. Reboot once now and look at the result:

```bash
iptables -L INPUT -n
ip6tables -L INPUT -n
```

A server with no firewall after a reboot is a real risk, and forgetting IPv6 is the most common mistake. If you run the script again later, restart fail2ban after it, because the script clears its rule too. The same goes for CrowdSec from Part 8: `systemctl restart fail2ban crowdsec-firewall-bouncer`.

### Configure fail2ban

Create a custom jail for SSH:

```bash
vim /etc/fail2ban/jail.local
```

```ini
[DEFAULT]
bantime  = 3600
findtime = 600
maxretry = 5
backend  = systemd

[sshd]
enabled  = true
port     = 2222
maxretry = 3
bantime  = 86400
```

```bash
systemctl enable fail2ban
systemctl restart fail2ban
```

### Set the hostname

```bash
hostnamectl set-hostname domain.tld
echo "YOUR_SERVER_IPV4 domain.tld" >> /etc/hosts
```

### Kernel hardening

```bash
vim /etc/sysctl.d/99-hardening.conf
```

```ini
# Disable IP forwarding
net.ipv4.ip_forward = 0

# Ignore ICMP broadcast requests (prevents Smurf amplification attacks)
net.ipv4.icmp_echo_ignore_broadcasts = 1

# Disable source routing (prevents path manipulation attacks)
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.conf.default.accept_source_route = 0
net.ipv6.conf.all.accept_source_route = 0
net.ipv6.conf.default.accept_source_route = 0

# Enable SYN flood protection
net.ipv4.tcp_syncookies = 1

# Ignore bogus ICMP errors
net.ipv4.icmp_ignore_bogus_error_responses = 1

# Do not accept ICMP redirects (prevents man-in-the-middle via fake router messages)
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.default.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv6.conf.default.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.default.send_redirects = 0

# Log packets with impossible source addresses
net.ipv4.conf.all.log_martians = 1

# Full ASLR (address space randomization)
kernel.randomize_va_space = 2

# No core dumps from SUID programs (they may contain passwords)
fs.suid_dumpable = 0

# Restrict ptrace (a process can only debug its own children)
kernel.yama.ptrace_scope = 1
```

```bash
sysctl -p /etc/sysctl.d/99-hardening.conf
```

### Enable automatic security updates

```bash
apt install -y unattended-upgrades
systemctl enable --now unattended-upgrades
```

This quietly applies security patches without you having to remember to run `apt upgrade`. Check occasionally that it is still running.

### Review users and orphaned files

After setup, verify no unexpected accounts have login shells or sudo access:

```bash
grep -v "nologin\|false" /etc/passwd | grep -v "^#"
getent group sudo
```

Check for files with no valid owner (can indicate leftover accounts or past intrusions):

```bash
find / -xdev -nouser 2>/dev/null
```

---

## Part 3: nginx and SSL Certificates

### Install nginx

```bash
apt install -y nginx
```

Its default page on port 80 is all we need for the moment. The certificate authority will look for a file there to check that the domain is yours.

### Get a certificate

Install acme.sh for certificate management:

```bash
curl https://get.acme.sh | sh -s email=admin@domain.tld
source ~/.bashrc
```

Use EC-384 (elliptic curve) certificates. They are smaller and faster than RSA while being equally secure. Modern clients all support them.

Issue a certificate covering all your subdomains:

```bash
acme.sh --issue \
  -d domain.tld \
  -d conference.domain.tld \
  -d upload.domain.tld \
  -d proxy.domain.tld \
  -d pubsub.domain.tld \
  --keylength ec-384 \
  --webroot /var/www/html \
  --server letsencrypt
```

### Pass it to nginx and ejabberd

ejabberd does not run as root, so it must be allowed to read the private key. A small script takes care of that after every renewal and then reloads the services. It skips what is not installed yet:

```bash
vim /usr/local/sbin/reload-certs.sh
```

```bash
#!/bin/bash
set -euo pipefail

KEY=/etc/ssl/live/domain.tld/privkey_ecc.pem

chmod 600 "$KEY"
if getent group ejabberd >/dev/null; then
    chgrp ejabberd "$KEY"
    chmod 640 "$KEY"
fi

systemctl reload nginx
if systemctl is-active --quiet ejabberd; then
    /usr/sbin/ejabberdctl reload_config
fi
```

```bash
chmod 700 /usr/local/sbin/reload-certs.sh
mkdir -p /etc/ssl/live/domain.tld

acme.sh --install-cert -d domain.tld \
  --ecc \
  --key-file       /etc/ssl/live/domain.tld/privkey_ecc.pem \
  --fullchain-file /etc/ssl/live/domain.tld/fullchain_ecc.pem \
  --reloadcmd      "/usr/local/sbin/reload-certs.sh"
```

This way you never end up with a renewed certificate that the services are not actually using.

Older guides also generate a file with DH parameters here. We do not need one, because all the ciphers in this guide use elliptic curves (ECDHE).

---

## Part 4: PostgreSQL

The database comes before ejabberd, because ejabberd connects to it when it starts.

### Install PostgreSQL

```bash
apt install -y postgresql
```

### Create the ejabberd database and user

```bash
sudo -u postgres psql << 'EOF'
CREATE USER ejabberd WITH PASSWORD 'YourStrongDatabasePassword';
CREATE DATABASE ejabberd OWNER ejabberd;
REVOKE CONNECT ON DATABASE ejabberd FROM PUBLIC;
EOF
```

The user owns this one database and nothing else. ejabberd needs that to create its tables and to update them after an upgrade.

### Configure pg_hba.conf

The folder name contains the PostgreSQL version. The star in the command stands for it, so you do not need to know it:

```bash
vim /etc/postgresql/*/main/pg_hba.conf
```

Find the connection rules at the bottom and make sure they look like this:

```text
local   all   postgres                  peer
local   all   all                       peer
host    all   all   127.0.0.1/32        scram-sha-256
host    all   all   ::1/128             scram-sha-256
```

Use `scram-sha-256` rather than `md5`. MD5 has been deprecated and scram is stronger. Never use `trust`, which allows connections with no password at all.

Remove or comment out the lines with `replication` if you are not running a replica.

```bash
systemctl reload postgresql
```

### Verify PostgreSQL is not externally accessible

```bash
ss -tlnp | grep postgres
# Should show only 127.0.0.1:5432 and [::1]:5432
```

If it shows `0.0.0.0:5432` then set `listen_addresses` in `postgresql.conf` to `localhost` and restart PostgreSQL.

---

## Part 5: ejabberd

### Install ejabberd

Use the package repository of ProcessOne, the company behind ejabberd. The versions in the distributions are often outdated, and with the repository you get updates through `apt`:

```bash
curl -fo /etc/apt/sources.list.d/ejabberd.list https://repo.process-one.net/ejabberd.list
curl -fo /etc/apt/trusted.gpg.d/ejabberd.gpg https://repo.process-one.net/ejabberd.gpg
apt update
apt install -y ejabberd
systemctl stop ejabberd
rm -f /opt/ejabberd/logs/ejabberd.log
```

The package starts ejabberd right away, with its own settings. The last two commands stop it and delete the log of that first start, because its errors have nothing to do with your configuration.

### Harden the Erlang runtime

This is one of the most overlooked steps in ejabberd hardening. Erlang uses a port mapper daemon (epmd on port 4369) and a separate distribution port for inter-node communication. By default both listen on all interfaces.

The distribution port in particular is dangerous. If an attacker can reach it and knows your Erlang cookie, they have full remote code execution on the server. By default the port is random, which makes it harder to firewall reliably.

Fix this before starting ejabberd:

```bash
vim /opt/ejabberd/conf/ejabberdctl.cfg
```

Find these two settings, remove the `#` in front of them, and set these values:

```bash
INET_DIST_INTERFACE=127.0.0.1
ERL_DIST_PORT=5210
```

With `ERL_DIST_PORT` set, epmd is no longer needed at all. Erlang uses the fixed port directly and epmd never starts. The distribution port is on localhost at a known fixed port rather than a random public one.

### Prepare the folder for uploads and the certificate

```bash
install -d -o ejabberd -g ejabberd -m 750 /var/lib/ejabberd-upload
/usr/local/sbin/reload-certs.sh
```

The second command gives ejabberd access to the key, now that its user exists.

### Start and stop in the right order

By default the system does not know that ejabberd needs the database. With this small file PostgreSQL starts first and stops last, so nothing gets lost when the server restarts:

```bash
mkdir -p /etc/systemd/system/ejabberd.service.d
vim /etc/systemd/system/ejabberd.service.d/postgresql.conf
```

```ini
[Unit]
After=postgresql.service
```

```bash
systemctl daemon-reload
```

### Full ejabberd.yml

This is a complete configuration. Replace every instance of `domain.tld` with your actual domain, `YOUR_SERVER_IPV4` with your server's public IP address, and the database password with yours.

```bash
vim /opt/ejabberd/conf/ejabberd.yml
```

```yaml
hosts:
  - domain.tld

loglevel: info
hide_sensitive_log_data: true

certfiles:
  - /etc/ssl/live/domain.tld/fullchain_ecc.pem
  - /etc/ssl/live/domain.tld/privkey_ecc.pem

s2s_cafile: /etc/ssl/certs/ca-certificates.crt
s2s_use_starttls: required

define_macro:
  TLS_CIPHERS: "ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256"
  TLS_OPTIONS:
    - no_sslv3
    - no_tlsv1
    - no_tlsv1_1

c2s_ciphers: TLS_CIPHERS
s2s_ciphers: TLS_CIPHERS
c2s_protocol_options: TLS_OPTIONS
s2s_protocol_options: TLS_OPTIONS

# Database
default_db: sql
sql_type: pgsql
sql_server: 127.0.0.1
sql_database: ejabberd
sql_username: ejabberd
sql_password: 'YourStrongDatabasePassword'
update_sql_schema: true

# Accounts: passwords are stored as SCRAM hashes, never as plain text
auth_method: sql
auth_password_format: scram
auth_scram_hash: sha256
disable_sasl_mechanisms:
  - "digest-md5"
  - "X-OAUTH2"

# nginx runs on the same machine and passes the real address of the visitor
trusted_proxies:
  - 127.0.0.1

listen:
  # Clients: STARTTLS and Direct TLS
  - port: 5222
    ip: "::"
    module: ejabberd_c2s
    max_stanza_size: 262144
    shaper: c2s_shaper
    access: c2s
    starttls_required: true
  - port: 5223
    ip: "::"
    module: ejabberd_c2s
    max_stanza_size: 262144
    shaper: c2s_shaper
    access: c2s
    tls: true

  # Other servers: STARTTLS and Direct TLS
  - port: 5269
    ip: "::"
    module: ejabberd_s2s_in
    max_stanza_size: 524288
    shaper: s2s_shaper
  - port: 5270
    ip: "::"
    module: ejabberd_s2s_in
    max_stanza_size: 524288
    shaper: s2s_shaper
    tls: true

  # Web services: only on localhost, nginx passes the requests on
  - port: 8444
    ip: "127.0.0.1"
    module: ejabberd_http
    request_handlers:
      /admin: ejabberd_web_admin
      /bosh: mod_bosh
      /invites: mod_invites
      /upload: mod_http_upload
      /websocket: ejabberd_http_ws
      /.well-known/host-meta: mod_host_meta
      /.well-known/host-meta.json: mod_host_meta

  # API: only on localhost, used by the hCaptcha gate
  - port: 5281
    ip: "127.0.0.1"
    module: ejabberd_http
    request_handlers:
      /api: mod_http_api

  # STUN/TURN for voice and video calls
  - port: 3478
    transport: udp
    module: ejabberd_stun
    use_turn: true
    turn_ipv4_address: YOUR_SERVER_IPV4
  - port: 5349
    transport: tcp
    module: ejabberd_stun
    use_turn: true
    tls: true
    turn_ipv4_address: YOUR_SERVER_IPV4

acl:
  admin:
    user:
      - "admin@domain.tld"
  local:
    user_regexp: ""

access_rules:
  local:
    allow: local
  c2s:
    allow: all
  announce:
    allow: admin
  configure:
    allow: admin

api_permissions:
  "webadmin commands":
    from: ejabberd_web_admin
    who: admin
    what: "*"
  "console commands":
    from: ejabberd_ctl
    who: all
    what: "*"
  # The gate may create invites and nothing else
  "hcaptcha gate":
    from: mod_http_api
    who:
      ip: 127.0.0.1/32
    what: generate_invite

shaper:
  normal:
    rate: 3000
    burst_size: 20000
  fast: 100000

shaper_rules:
  max_user_sessions: 10
  max_user_offline_messages:
    - 5000: admin
    - 100: all
  # Megabytes of uploaded files per user
  soft_upload_quota:
    800: all
  hard_upload_quota:
    1000: all
  c2s_shaper:
    none: admin
    normal: all
  s2s_shaper: fast

modules:
  mod_adhoc: {}
  mod_admin_extra: {}
  mod_announce:
    access: announce
  mod_auth_fast:
    token_lifetime: 14 days
  mod_avatar: {}
  mod_blocking: {}
  mod_bosh: {}
  mod_caps: {}
  mod_carboncopy: {}
  mod_client_state: {}
  mod_configure: {}
  mod_disco:
    server_info:
      - modules: all
        name: abuse-addresses
        urls:
          - mailto:admin@domain.tld
          - xmpp:admin@domain.tld
  mod_fail2ban:
    c2s_auth_ban_lifetime: 6 hours
    c2s_max_auth_failures: 5
  mod_host_meta:
    bosh_service_url: https://domain.tld/bosh
    websocket_url: wss://domain.tld/websocket
  mod_http_api: {}
  mod_http_upload:
    # No port in the URL because nginx proxies /upload on port 443
    put_url: https://domain.tld/upload
    docroot: /var/lib/ejabberd-upload
    secret_length: 40
    custom_headers:
      "Access-Control-Allow-Origin": "*"
      "Access-Control-Allow-Methods": "GET,HEAD,PUT,OPTIONS"
      "Access-Control-Allow-Headers": "Content-Type"
    max_size: 104857600
    rm_on_unregister: true
  mod_http_upload_quota:
    max_days: 28
  mod_invites:
    landing_page: "https://{{ host }}/invites/{{ invite.token }}"
    site_name: domain.tld
    token_expire_seconds: 7200
  mod_last: {}
  mod_mam:
    assume_mam_usage: true
    default: always
  mod_muc:
    access_admin:
      - allow: admin
    access_create: local
    access_persistent: local
    default_room_options:
      mam: true
  mod_muc_admin: {}
  mod_offline:
    access_max_user_messages: max_user_offline_messages
  mod_ping: {}
  mod_pres_counter:
    count: 5
    interval: 30 seconds
  mod_privacy: {}
  mod_private: {}
  mod_proxy65:
    access: local
    # Without these two lines the port may be open on localhost only
    ip: "0.0.0.0"
    hostname: YOUR_SERVER_IPV4
    max_connections: 5
  mod_pubsub:
    access_createnode: local
    plugins:
      - flat
      - pep
    force_node_config:
      storage:bookmarks:
        access_model: whitelist
  mod_push: {}
  mod_push_keepalive: {}
  mod_register:
    # Only people with an invite can create an account. Everyone else
    # gets the address of the page with the captcha.
    allow_modules:
      - mod_invites
    redirect_url: https://domain.tld/join
    password_strength: 64
    registration_watchers:
      - "admin@domain.tld"
    welcome_message:
      subject: "Welcome to domain.tld!"
      body: |-
        Hello and welcome to domain.tld!
        A privacy-focused XMPP server with no ads and no telemetry.
        Website: https://domain.tld
        Support: admin@domain.tld
  mod_roster:
    versioning: true
  mod_s2s_bidi: {}
  mod_s2s_dialback: {}
  mod_shared_roster: {}
  mod_stream_mgmt:
    resend_on_timeout: if_offline
  mod_stun_disco:
    credentials_lifetime: 12 hours
    services:
      - host: YOUR_SERVER_IPV4
        port: 3478
        type: stun
        transport: udp
        restricted: false
      - host: YOUR_SERVER_IPV4
        port: 3478
        type: turn
        transport: udp
        restricted: true
      - host: domain.tld
        port: 5349
        type: stuns
        transport: tcp
        restricted: false
      - host: domain.tld
        port: 5349
        type: turns
        transport: tcp
        restricted: true
  mod_vcard:
    search: false
  mod_vcard_xupdate: {}
  mod_version:
    show_os: false
```

A few things worth highlighting in this config:

**`auth_password_format: scram`** stores passwords as salted SCRAM hashes. If your database is ever stolen, the attacker gets hashes that have to be guessed one by one, not the passwords themselves. Weak passwords can still be guessed, which is why `password_strength` is there.

**`disable_sasl_mechanisms`** removes DIGEST-MD5, an old login method that only works with passwords stored in plain text.

**`allow_modules`** in `mod_register` closes the open registration. Only `mod_invites` may create accounts, so a new user needs an invite link.

**`api_permissions`** lets the hCaptcha gate create invites and do nothing else. Without such a rule, any program on the server that can reach the API could manage the whole server.

**`mod_fail2ban`** is ejabberd's built-in brute force protection. Five failed logins result in a six-hour ban.

**`show_os: false`** on `mod_version` means clients that query your server version do not get your operating system name and version in the response. No reason to give that away.

**The web services are bound to `127.0.0.1`**, not `::`. nginx passes on only what should be public. Even if your firewall is misconfigured, nobody can reach these ports directly.

The file contains the database password, so keep it private. Then start ejabberd and create your admin account. The `read` line asks for the password without writing it to the shell history:

```bash
chown ejabberd:ejabberd /opt/ejabberd/conf/ejabberd.yml
chmod 600 /opt/ejabberd/conf/ejabberd.yml
systemctl enable --now ejabberd
ejabberdctl status

read -rsp "Admin password: " PW; echo
ejabberdctl register admin domain.tld "$PW"; unset PW
```

If something is wrong, the reason is in `/opt/ejabberd/logs/ejabberd.log`. Two warnings there are expected: one about `mod_host_meta` in a listener without encryption, because nginx adds the encryption, and one about `mod_http_api` for the host 127.0.0.1.

Verify the Erlang distribution is correctly locked down after startup:

```bash
ss -tlnp | grep -E "4369|5210"
# Should show only: 127.0.0.1:5210
# Port 4369 (epmd) should not appear at all
```

---

## Part 6: The nginx Site

Now replace the default page with the real site. nginx serves your website and passes the XMPP web services to ejabberd:

```bash
rm /etc/nginx/sites-enabled/default
mkdir -p /var/www/domain.tld/site
vim /etc/nginx/conf.d/domain.tld.conf
```

```nginx
# Rate limit for the registration and invite pages
limit_req_zone $binary_remote_addr zone=invites:10m rate=20r/m;

# WebSocket needs the Upgrade header, other requests do not
map $http_upgrade $connection_upgrade {
    default upgrade;
    ''      close;
}

server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name domain.tld conference.domain.tld proxy.domain.tld pubsub.domain.tld upload.domain.tld;
    server_tokens off;

    # Certificate renewals
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }

    location / {
        return 301 https://$host$request_uri;
    }
}

server {
    # From nginx 1.25.1 on you can write "listen 443 ssl" and "http2 on;"
    listen 443 ssl http2 default_server;
    listen [::]:443 ssl http2 default_server;
    server_name domain.tld conference.domain.tld proxy.domain.tld pubsub.domain.tld upload.domain.tld;
    server_tokens off;

    root /var/www/domain.tld/site;
    index index.html;
    client_max_body_size 2M;

    # TLS
    ssl_certificate     /etc/ssl/live/domain.tld/fullchain_ecc.pem;
    ssl_certificate_key /etc/ssl/live/domain.tld/privkey_ecc.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers   ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-GCM-SHA256;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:xmpp:10m;
    ssl_session_timeout 1d;
    ssl_session_tickets off;

    # Security headers
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains" always;
    add_header Permissions-Policy "geolocation=(), camera=(), microphone=()" always;
    add_header Referrer-Policy "no-referrer" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self' https://hcaptcha.com https://*.hcaptcha.com; style-src 'self' 'unsafe-inline' https://hcaptcha.com https://*.hcaptcha.com; img-src 'self' data:; connect-src 'self' https://hcaptcha.com https://*.hcaptcha.com; frame-src https://hcaptcha.com https://*.hcaptcha.com; object-src 'none'; base-uri 'self'; frame-ancestors 'self'" always;

    # Headers for everything that is passed on
    proxy_http_version 1.1;
    proxy_set_header Host              $host;
    proxy_set_header X-Real-IP         $remote_addr;
    proxy_set_header X-Forwarded-For   $remote_addr;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header Upgrade           $http_upgrade;
    proxy_set_header Connection        $connection_upgrade;

    # Registration: the page with the captcha
    location = /join {
        limit_req zone=invites burst=10 nodelay;
        limit_req_status 429;
        proxy_pass http://127.0.0.1:5555;
    }

    # Invite pages of ejabberd. Without an invite, go to the captcha.
    location = /invites/ {
        return 302 /join;
    }
    location /invites/static/ {
        proxy_pass http://127.0.0.1:8444;
    }
    location /invites/ {
        limit_req zone=invites burst=20 nodelay;
        limit_req_status 429;
        proxy_pass http://127.0.0.1:8444;
    }

    # File uploads, without a port in the address
    location /upload/ {
        proxy_request_buffering off;
        client_max_body_size 105M;
        proxy_pass http://127.0.0.1:8444;
    }

    # Web clients
    location = /websocket {
        proxy_read_timeout 1h;
        proxy_send_timeout 1h;
        proxy_pass http://127.0.0.1:8444;
    }
    location = /bosh {
        proxy_read_timeout 5m;
        proxy_pass http://127.0.0.1:8444;
    }
    location /.well-known/host-meta {
        proxy_pass http://127.0.0.1:8444;
    }

    # ejabberd admin panel, only from your address
    location /admin/ {
        allow YOUR_TRUSTED_IP;
        deny all;
        proxy_pass http://127.0.0.1:8444;
    }
}
```

A few things worth explaining in this config:

**`ssl_session_tickets off`** is important for forward secrecy. nginx before 1.23.2, for example on Debian 12, encrypts all tickets with one key until it is restarted. If that key is stolen, recorded TLS 1.2 sessions could be decrypted. Newer versions change the key by themselves, but without tickets there is no key to steal.

**`ssl_prefer_server_ciphers off`** is fine here because every cipher in the list is strong. The client can pick the one that is fastest on its device.

**`X-Forwarded-For $remote_addr`** replaces whatever the visitor sent. If you let visitors add their own value, they could pretend to come from another address.

**The `/upload/` proxy** keeps the port number out of file links. Encrypted files look like `aesgcm://domain.tld/upload/...` in the chat.

**There is no OCSP stapling**, which older guides recommend. Let's Encrypt stopped offering OCSP in 2025.

Enable the site:

```bash
echo "Welcome to domain.tld" > /var/www/domain.tld/site/index.html
nginx -t && systemctl reload nginx
```

---

## Part 7: hCaptcha Gate

This is a small Python service behind the `/join` page. It checks the captcha, allows one invite per hour for each address, and then asks ejabberd for a single-use invite link.

### Sign up for hCaptcha

Go to https://www.hcaptcha.com and create a free account. Add your domain and note down the **Site Key** and **Secret Key**.

### AbuseIPDB (optional)

With a free account from https://www.abuseipdb.com/register the gate can also refuse addresses with a bad reputation. Think about privacy first: this sends the IP address of every new user to another company. The captcha does the same with hCaptcha. Mention both in your privacy policy. Without an API key the gate skips this check.

### Set up the Python environment

```bash
apt install -y python3-venv
mkdir -p /opt/hcaptcha-gate
python3 -m venv /opt/hcaptcha-gate/venv
/opt/hcaptcha-gate/venv/bin/pip install flask requests gunicorn
```

### Create the app

```bash
vim /opt/hcaptcha-gate/app.py
```

```python
"""hCaptcha gate: one solved captcha gives one ejabberd invite link."""
import ipaddress
import os
import threading
import time

import requests
from flask import Flask, redirect, render_template_string, request
from werkzeug.middleware.proxy_fix import ProxyFix

SITE_KEY      = os.environ["HCAPTCHA_SITE_KEY"]
SECRET_KEY    = os.environ["HCAPTCHA_SECRET_KEY"]
XMPP_HOST     = os.environ["XMPP_HOST"]
EJABBERD_API  = os.environ.get("EJABBERD_API", "http://127.0.0.1:5281/api")
ABUSEIPDB_KEY = os.environ.get("ABUSEIPDB_API_KEY", "")
ABUSE_SCORE   = 50        # refuse addresses with this score or higher
INVITE_EVERY  = 3600      # seconds between two invites for one address
MAX_REMEMBER  = 100_000   # upper limit for the memory used below

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
# nginx passes the address of the visitor in X-Forwarded-For. Without this
# line every visitor would look like 127.0.0.1.
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Create an account</title>
  <script src="https://js.hcaptcha.com/1/api.js" async defer></script>
  <style>
    body { font-family: sans-serif; display: flex; align-items: center;
           justify-content: center; min-height: 100vh; margin: 0;
           background: #f5f5f5; color: #1a1a1a; }
    .box { background: white; padding: 2rem; border-radius: 12px;
           box-shadow: 0 2px 16px rgba(0,0,0,.12); text-align: center; }
    .error { color: #c0392b; font-weight: bold; }
    button { margin-top: 1rem; padding: .65rem 1.6rem; font-size: 1rem;
             background: #0070f3; color: white; border: 0;
             border-radius: 6px; cursor: pointer; }
  </style>
</head>
<body>
  <div class="box">
    <h1>Please verify you are human</h1>
    {% if error %}<p class="error">{{ error }}</p>{% endif %}
    <form method="POST" action="/join">
      <div class="h-captcha" data-sitekey="{{ site_key }}"></div>
      <button type="submit">Continue</button>
    </form>
  </div>
</body>
</html>
"""

_last_invite = {}
_lock = threading.Lock()


def visitor_key(address):
    """One key per visitor. IPv6 users get a whole /64 network, so count that."""
    ip = ipaddress.ip_address(address)
    if ip.version == 6:
        return str(ipaddress.ip_network((ip, 64), strict=False))
    return str(ip)


def claim(key):
    """Reserve the invite for this hour. False if it is already used."""
    now = time.monotonic()
    with _lock:
        for old in [k for k, t in _last_invite.items() if now - t >= INVITE_EVERY]:
            del _last_invite[old]
        if key in _last_invite or len(_last_invite) >= MAX_REMEMBER:
            return False
        _last_invite[key] = now
        return True


def release(key):
    """Give the reservation back when no invite was created."""
    with _lock:
        _last_invite.pop(key, None)


def captcha_ok(answer):
    try:
        resp = requests.post(
            "https://api.hcaptcha.com/siteverify",
            data={"secret": SECRET_KEY, "response": answer, "sitekey": SITE_KEY},
            timeout=5)
        return resp.json().get("success") is True
    except (requests.RequestException, ValueError):
        return False


def bad_reputation(address):
    if not ABUSEIPDB_KEY:
        return False
    try:
        resp = requests.get(
            "https://api.abuseipdb.com/api/v2/check",
            headers={"Key": ABUSEIPDB_KEY, "Accept": "application/json"},
            params={"ipAddress": address, "maxAgeInDays": 90},
            timeout=5)
        return resp.json()["data"]["abuseConfidenceScore"] >= ABUSE_SCORE
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return False      # the service is down: do not punish real people


def new_invite():
    resp = requests.post(f"{EJABBERD_API}/generate_invite",
                         json={"host": XMPP_HOST}, timeout=5)
    resp.raise_for_status()
    return resp.json()["landing_page"]


def page(error=None, status=200):
    html = render_template_string(PAGE, site_key=SITE_KEY, error=error)
    return html, status, {"Cache-Control": "no-store"}


@app.get("/join")
def show():
    return page()


@app.post("/join")
def join():
    answer = request.form.get("h-captcha-response", "")
    if not answer:
        return page("Please complete the captcha.", 400)
    if not captcha_ok(answer):
        return page("Verification failed. Please try again.", 400)

    key = visitor_key(request.remote_addr)
    if not claim(key):
        return page("You already got an invite. Please try again in an hour.", 429)
    if bad_reputation(request.remote_addr):
        release(key)
        return page("Registration is not available from your network.", 403)
    try:
        landing_page = new_invite()
    except (requests.RequestException, ValueError, KeyError, TypeError):
        release(key)
        app.logger.exception("could not create an invite")
        return page("Could not create an invite. Please try again later.", 503)
    return redirect(landing_page)
```

### Store the keys

The keys go into a separate file that only root can read:

```bash
vim /etc/hcaptcha-gate.env
```

```ini
HCAPTCHA_SITE_KEY=your_hcaptcha_site_key
HCAPTCHA_SECRET_KEY=your_hcaptcha_secret_key
XMPP_HOST=domain.tld
# Optional
ABUSEIPDB_API_KEY=
```

```bash
chmod 600 /etc/hcaptcha-gate.env
```

### Create the systemd service

```bash
vim /etc/systemd/system/hcaptcha-gate.service
```

```ini
[Unit]
Description=hCaptcha gate for ejabberd invites
After=network-online.target ejabberd.service
Wants=network-online.target

[Service]
DynamicUser=yes
EnvironmentFile=/etc/hcaptcha-gate.env
WorkingDirectory=/opt/hcaptcha-gate
# One worker, because the one-invite-per-hour list lives in its memory
ExecStart=/opt/hcaptcha-gate/venv/bin/gunicorn --workers 1 --threads 8 --bind 127.0.0.1:5555 app:app
Restart=on-failure
RestartSec=5
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable --now hcaptcha-gate
systemctl status hcaptcha-gate
```

---

## Part 8: CrowdSec

CrowdSec is a modern intrusion prevention system that detects attacks in your logs and blocks attackers automatically. It also shares data about attacks (such as the attacking IP address) with a community feed, so you benefit from blocks other servers have already discovered.

```bash
curl -s https://install.crowdsec.net | bash
apt install -y crowdsec crowdsec-firewall-bouncer-iptables
systemctl enable crowdsec
systemctl start crowdsec
```

Check what it has blocked:

```bash
cscli decisions list
```

The first command adds the CrowdSec package repository. Read the script before you run it, as with any script from the internet. During the installation CrowdSec looks for services it knows, such as SSH and nginx, and turns on the rules for them. `cscli collections list` shows which ones. It works alongside fail2ban.

---

## Part 9: Testing Everything

### Verify Erlang is locked down

```bash
ss -tlnp | grep -E "4369|5210"
# Expect: 127.0.0.1:5210 only. No 4369 at all.
```

### Test the ejabberd API

```bash
curl -s -X POST http://127.0.0.1:5281/api/generate_invite \
  -H "Content-Type: application/json" \
  -d '{"host": "domain.tld"}'
```

The answer contains an `invite_uri` and a `landing_page`. Every other API command must be refused:

```bash
curl -s -X POST http://127.0.0.1:5281/api/registered_users \
  -H "Content-Type: application/json" -d '{"host": "domain.tld"}'
# Expect an error, not a list of users
```

### Test the admin panel

Open `https://domain.tld/admin/` from your trusted IP and log in with `admin@domain.tld`. From any other IP you should get 403.

### Test the full registration flow

Open `https://domain.tld/join` in a browser. You should see the captcha. After solving it you land on a page like `https://domain.tld/invites/TOKEN` with a list of apps, a QR code for your phone, and a link to register in the browser.

### Test file uploads

Send a file in your XMPP client. In an encrypted chat the address looks like this, with no port:

```text
aesgcm://domain.tld/upload/hash/filename.ext#encryptionkey
```

### Test the connections from outside

Enter your domain at https://connect.xmpp.net. It shows whether clients and other servers can connect to yours and whether the certificates are right.

### Check federation

Add a contact from another server, send a message, and look at the number of connections to other servers:

```bash
ejabberdctl outgoing_s2s_number
ejabberdctl incoming_s2s_number
```

---

## Part 10: Ongoing Maintenance

### View live logs

```bash
tail -f /opt/ejabberd/logs/ejabberd.log
journalctl -fu hcaptcha-gate
tail -f /var/log/nginx/error.log
```

### List registered users

```bash
ejabberdctl registered_users domain.tld
```

### Delete a user

```bash
ejabberdctl unregister username domain.tld
```

### Ban a user

```bash
ejabberdctl ban_account username domain.tld "Reason for ban"
```

### Check connected users

```bash
ejabberdctl connected_users
```

### Reload ejabberd config without restart

```bash
ejabberdctl reload_config
```

If you need a full restart, use `systemctl restart ejabberd`. After `ejabberdctl restart` the system thinks that ejabberd is still stopping, and the service hangs in that state for minutes.

### Certificate renewal

acme.sh handles this automatically via a cron job it installs itself, and the `--reloadcmd` we set earlier passes the new certificate to nginx and ejabberd. Check that the job exists, when the next renewal is due, and which certificate the server really uses:

```bash
crontab -l | grep acme
acme.sh --list
openssl s_client -connect domain.tld:5223 -servername domain.tld </dev/null 2>/dev/null | openssl x509 -noout -enddate
```

### Periodic security checks

Every few months, run through these quickly:

```bash
# Pending security updates
apt list --upgradable 2>/dev/null | grep -i security

# Anything unexpected listening on public interfaces
ss -tlnp | grep -v "127.0.0.1\|::1"

# Users with login shells
grep -v "nologin\|false" /etc/passwd

# Sudo group members
getent group sudo

# Files with no valid owner
find / -xdev -nouser 2>/dev/null
```

---

## Port Reference

Here is a summary of every port the server uses and what it is for. This is useful for auditing your firewall rules.

| Port | Protocol | Purpose | Accessible from |
|------|----------|---------|-----------------|
| 2222 | TCP | SSH admin access | Your trusted IP only |
| 80 | TCP | HTTP to HTTPS redirect | Everyone |
| 443 | TCP | nginx (all web traffic) | Everyone |
| 5222 | TCP | XMPP client connections (STARTTLS) | Everyone |
| 5223 | TCP | XMPP client connections (Direct TLS) | Everyone |
| 5269 | TCP | XMPP federation inbound (STARTTLS) | Everyone |
| 5270 | TCP | XMPP federation inbound (Direct TLS) | Everyone |
| 3478 | UDP | STUN/TURN | Everyone |
| 5349 | TCP | STUN/TURN over TLS | Everyone |
| 49152-65535 | UDP | TURN relay ports | Everyone |
| 7777 | TCP | Direct file transfers (mod_proxy65) | Everyone |
| 8444 | TCP | ejabberd web services (upload, invites, admin, WebSocket) | Localhost only (nginx proxies them) |
| 5281 | TCP | ejabberd API for the hCaptcha gate | Localhost only |
| 5555 | TCP | hCaptcha gate | Localhost only (nginx proxies it) |
| 5432 | TCP | PostgreSQL | Localhost only |
| 5210 | TCP | Erlang distribution (fixed port) | Localhost only |

---

## How the Bot Protection Works

Every time someone submits the form at `https://domain.tld/join`, the following checks happen in order:

1. **hCaptcha** - the answer is verified with hCaptcha's servers. Submissions without a valid answer are rejected.

2. **One invite per hour** - if this address (or, with IPv6, this /64 network) already received an invite in the last hour, the request is rejected.

3. **AbuseIPDB (optional)** - if you set an API key, the address is checked there, and registration is denied at a score of 50 or higher.

4. **Invite** - only then does the gate ask ejabberd for a random, single-use invite link that is valid for two hours.

On top of this, ejabberd creates only one account per address every 10 minutes, nginx limits these pages to 20 requests per minute per address, and CrowdSec watches the logs for attack patterns.

Open registration from inside the apps is closed. If somebody tries it, the server answers with a link to the `/join` page.

No captcha stops every bot, and people can solve one by hand and then send spam. Keep `registration_watchers` on, so you see every new account.

---

## Recommended XMPP Clients

Send new users to these clients. They all support OMEMO end-to-end encryption. The invite page of ejabberd shows a list of apps too, and a form in the browser for apps that cannot open invite links.

- **Android**: Conversations (https://conversations.im)
- **iOS**: Siskin IM or Monal
- **Desktop**: Gajim (Linux/Windows), Dino (Linux) or Beagle IM (macOS)

---

That is the complete setup: a hardened server, invite-only registration, and a clean flow that works with modern XMPP clients. The whole thing runs comfortably on a small VPS and requires very little ongoing maintenance once it is up and running.

---

*The commands and configuration files in this guide were tested in December 2026 with ejabberd 26.12 on new Debian 12, Debian 13 and Ubuntu 24.04 servers.*
