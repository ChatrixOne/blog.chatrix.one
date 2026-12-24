---
title: "Собствен XMPP сървър с ejabberd: защитен и с регистрация без ботове"
date: "2026-05-21"
author: "Chatrix.One"
tags: ["ejabberd", "xmpp", "ръководство", "linux", "сигурност", "поверителност"]
description: "Как да инсталирате собствен XMPP сървър с ejabberd на Debian или Ubuntu: DNS, сертификати, nginx, защитна стена и регистрация само с покана, защитена с hCaptcha."
image: "/images/posts/running-a-hardened-ejabberd-xmpp-server/running-a-hardened-ejabberd-xmpp-server.jpg"
draft: true
---

Искате собствен XMPP сървър. Не защото е модерно, а защото желаете сами да управлявате комуникацията си: без реклами, без телеметрия и без условия, които се променят на всеки шест месеца. Това са добри причини.

Това ръководство Ви води от празен VPS до работещ и защитен ejabberd сървър, на който ботовете трудно могат да се регистрират. Всички конфигурационни файлове са показани изцяло, а командите са готови за копиране.

Накрая ще имате сървър, който:

- работи с ejabberd 26.x и модерните XMPP разширения
- използва nginx като посредник (reverse proxy) с правилно настроен TLS
- защитава регистрацията с hCaptcha и, ако желаете, с проверка в AbuseIPDB
- дава покани за еднократна употреба вместо отворена регистрация
- спира ботовете на няколко нива, преди да стигнат до ejabberd
- не допуска външен достъп до Erlang
- допуска до административния панел само през nginx и само от Вашия IP адрес
- отваря само портовете, които наистина са необходими

Необходим Ви е нов VPS с Debian 12, Debian 13 или Ubuntu 24.04. Командите се изпълняват като root (или след `sudo -i`). За сървър с няколкостотин потребители са достатъчни 2 ядра и 2 GB памет.

---

## Част 1: DNS записи

Преди да започнете със сървъра, подгответе DNS записите. Чрез SRV записите клиентите и другите сървъри научават към кой адрес и порт да се свържат. Без тях те опитват стандартните портове на `domain.tld` и няма как да открият портовете за Direct TLS.

Навсякъде по-долу заменете `domain.tld` с Вашия домейн.

### A и AAAA записи

Добавете AAAA записите само ако сървърът Ви има работещ IPv6 адрес.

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

### SRV записи за клиентите (c2s)

```
_xmpp-client._tcp.domain.tld.   SRV   0 5 5222 domain.tld.
_xmpps-client._tcp.domain.tld.  SRV   0 5 5223 domain.tld.
```

### SRV записи за другите сървъри (s2s)

```
_xmpp-server._tcp.domain.tld.            SRV   0 5 5269 domain.tld.
_xmpps-server._tcp.domain.tld.           SRV   0 5 5270 domain.tld.
_xmpp-server._tcp.conference.domain.tld. SRV   0 5 5269 domain.tld.
_xmpps-server._tcp.conference.domain.tld. SRV  0 5 5270 domain.tld.
```

### TXT записи

```
domain.tld.   TXT   "v=spf1 ip4:YOUR_SERVER_IPV4 -all"
```

Ако сървърът ще изпраща имейли (например известия), добавете и DMARC запис:

```
_dmarc.domain.tld.   TXT   "v=DMARC1; p=reject; rua=mailto:admin@domain.tld"
```

### SRV записи за STUN/TURN (гласови и видео разговори)

```
_stun._udp.domain.tld.   SRV   0 5 3478 domain.tld.
_turn._udp.domain.tld.   SRV   0 5 3478 domain.tld.
_stuns._tcp.domain.tld.  SRV   0 5 5349 domain.tld.
_turns._tcp.domain.tld.  SRV   0 5 5349 domain.tld.
```

Изчакайте 10-15 минути, докато DNS промените се разпространят, и тогава продължете.

---

## Част 2: Подготовка и защита на системата

### Обновете системата

```bash
apt update && apt full-upgrade -y
apt install -y cron curl fail2ban sudo vim
```

### Създайте администратор, който не е root

```bash
adduser xmppadmin
usermod -aG sudo xmppadmin
```

Не използвайте името `admin`. В Ubuntu вече има група с това име и командата спира с грешка. Ако изберете друго име, променете го и в командите по-долу.

### Защитете SSH

Отворете настройките на SSH:

```bash
vim /etc/ssh/sshd_config
```

Задайте следните стойности (променете съществуващите редове или добавете нови):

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

За `PermitRootLogin`: ако никога не влизате като root през SSH, изберете `no`. `prohibit-password` е добро междинно решение, защото root може да влиза само с SSH ключ, но не и с парола. Каквото и да изберете, задайте го изрично. Стойността по подразбиране не е еднаква навсякъде и разчитането на нея води до изненади.

Преди да рестартирате SSH, копирайте публичния си ключ на сървъра:

```bash
# Изпълнете това на Вашия компютър, а не на сървъра
ssh-copy-id -p 22 xmppadmin@YOUR_SERVER_IP
```

Ако получите `Permission denied (publickey)`, доставчикът Ви е настроил сървъра да приема само ключове, а новият потребител все още няма ключ. Тогава копирайте ключа на root. Изпълнете това на сървъра:

```bash
install -d -m 700 -o xmppadmin -g xmppadmin /home/xmppadmin/.ssh
install -m 600 -o xmppadmin -g xmppadmin /root/.ssh/authorized_keys /home/xmppadmin/.ssh/
```

Проверете настройките, преди да рестартирате. Една печатна грешка в sshd_config е достатъчна, за да загубите достъп до сървъра:

```bash
sshd -t && echo "Config OK"
sshd -T | grep passwordauthentication
```

Последният ред трябва да бъде `passwordauthentication no`. Ако виждате `yes`, някой файл в `/etc/ssh/sshd_config.d/` има предимство пред Вашата настройка. Променете я и там.

След това рестартирайте SSH. В Ubuntu 24.04 портът на SSH се отваря от отделна услуга, затова командата е различна:

```bash
# Debian
systemctl restart ssh

# Ubuntu 24.04
systemctl daemon-reload && systemctl restart ssh.socket
```

Отворете втори терминал и опитайте да влезете през новия порт (`ssh -p 2222 xmppadmin@YOUR_SERVER_IP`), преди да затворите текущата сесия. Не пропускайте тази проверка. При промени по SSH винаги дръжте две отворени сесии.

### Изключете ненужните услуги

Всяка услуга, която не използвате, е излишна възможност за атака. На XMPP сървър обикновено не са Ви необходими:

```bash
systemctl disable --now rpcbind rpcbind.socket
systemctl disable --now ModemManager
systemctl disable --now avahi-daemon
```

Ако някоя команда отговори, че услугата не съществува, значи тя не е инсталирана и всичко е наред.

Проверете какво друго работи:

```bash
systemctl list-units --type=service --state=running
```

Проучете всичко, което не Ви е познато. Доставчиците на сървъри често инсталират свои програми, за които не сте ги молили.

### Настройте защитната стена

Тук използваме малък скрипт с iptables. Той задава еднакви правила за IPv4 и IPv6 и чак накрая сменя политиката по подразбиране на DROP. Ако през SSH зададете DROP в началото, ще прекъснете собствената си връзка, преди да съществува правилото, което я разрешава.

`YOUR_TRUSTED_IP` е адресът, от който се свързвате. Използвайте го само ако този адрес не се променя. В противен случай задайте `SSH_FROM="0.0.0.0/0"`, защото и без това се влиза само с Вашия ключ. Скриптът разрешава SSH само през IPv4. Преди да го изпълните, проверете къде Вашият доставчик предлага аварийна конзола, в случай че загубите достъп.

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
    # Достъпът остава отворен, докато правилата се създават наново
    $ipt -P INPUT ACCEPT
    $ipt -F INPUT

    # Loopback и отговорите на нашите собствени връзки
    $ipt -A INPUT -i lo -j ACCEPT
    $ipt -A INPUT -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT

    # Уеб
    $ipt -A INPUT -p tcp -m multiport --dports 80,443 -j ACCEPT
    # XMPP клиенти, след това XMPP сървъри
    $ipt -A INPUT -p tcp -m multiport --dports 5222,5223 -j ACCEPT
    $ipt -A INPUT -p tcp -m multiport --dports 5269,5270 -j ACCEPT
    # Директно изпращане на файлове между клиенти (mod_proxy65)
    $ipt -A INPUT -p tcp --dport 7777 -j ACCEPT
    # STUN/TURN за разговори и портовете, през които те се препращат
    $ipt -A INPUT -p udp --dport 3478 -j ACCEPT
    $ipt -A INPUT -p tcp --dport 5349 -j ACCEPT
    $ipt -A INPUT -p udp --dport 49152:65535 -j ACCEPT
done

# Ping, с ограничение
iptables -A INPUT -p icmp -m limit --limit 10/s --limit-burst 20 -j ACCEPT
# IPv6 не работи без ICMPv6
ip6tables -A INPUT -p ipv6-icmp -j ACCEPT

# SSH
iptables -A INPUT -s "$SSH_FROM" -p tcp --dport "$SSH_PORT" -j ACCEPT

# Всичко останало се отхвърля. Това нарочно е накрая.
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

Проверете от втори терминал, че все още можете да влезете. `netfilter-persistent` записва правилата в `/etc/iptables/` и ги зарежда при всяко стартиране. Рестартирайте сървъра веднъж още сега и вижте резултата:

```bash
iptables -L INPUT -n
ip6tables -L INPUT -n
```

Сървър, който след рестартиране остава без защитна стена, е истински риск, а най-честата грешка е да забравите IPv6. Ако по-късно изпълните скрипта отново, след него рестартирайте fail2ban, защото скриптът изтрива и неговото правило. Същото важи и за CrowdSec от част 8: `systemctl restart fail2ban crowdsec-firewall-bouncer`.

### Настройте fail2ban

Създайте правило за SSH:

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

### Задайте име на сървъра

```bash
hostnamectl set-hostname domain.tld
echo "YOUR_SERVER_IPV4 domain.tld" >> /etc/hosts
```

### Настройки на ядрото

```bash
vim /etc/sysctl.d/99-hardening.conf
```

```ini
# Изключва препращането на пакети между мрежи
net.ipv4.ip_forward = 0

# Не отговаря на broadcast ping (предпазва от Smurf атаки)
net.ipv4.icmp_echo_ignore_broadcasts = 1

# Изключва source routing (подателят не може да избира пътя на пакетите)
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.conf.default.accept_source_route = 0
net.ipv6.conf.all.accept_source_route = 0
net.ipv6.conf.default.accept_source_route = 0

# Включва защитата от SYN flood
net.ipv4.tcp_syncookies = 1

# Пренебрегва грешни ICMP съобщения
net.ipv4.icmp_ignore_bogus_error_responses = 1

# Не приема ICMP redirects (предпазва от фалшиви съобщения от името на рутера)
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.default.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv6.conf.default.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.default.send_redirects = 0

# Записва в лога пакетите с невъзможен адрес на подателя
net.ipv4.conf.all.log_martians = 1

# Пълен ASLR (случайно разположение в паметта)
kernel.randomize_va_space = 2

# Без core dumps от SUID програми (в тях може да има пароли)
fs.suid_dumpable = 0

# Ограничава ptrace (един процес може да наблюдава само процесите, които сам е стартирал)
kernel.yama.ptrace_scope = 1
```

```bash
sysctl -p /etc/sysctl.d/99-hardening.conf
```

### Включете автоматичните обновявания за сигурност

```bash
apt install -y unattended-upgrades
systemctl enable --now unattended-upgrades
```

Така поправките за сигурност се инсталират сами и не е необходимо да помните за `apt upgrade`. Проверявайте от време на време дали услугата все още работи.

### Проверете потребителите и файловете без собственик

След настройката проверете дали няма неочаквани потребители, които могат да влизат в системата или имат sudo:

```bash
grep -v "nologin\|false" /etc/passwd | grep -v "^#"
getent group sudo
```

Проверете и за файлове без собственик. Те може да са останали от изтрит потребител или от проникване:

```bash
find / -xdev -nouser 2>/dev/null
```

---

## Част 3: nginx и сертификати

### Инсталирайте nginx

```bash
apt install -y nginx
```

Засега ни е достатъчна началната му страница на порт 80. Там Let's Encrypt ще потърси файл, за да се увери, че домейнът е Ваш.

### Издайте сертификат

Инсталирайте acme.sh, който издава и подновява сертификатите:

```bash
curl https://get.acme.sh | sh -s email=admin@domain.tld
source ~/.bashrc
```

Използвайте сертификат EC-384 (с елиптични криви). Той е по-малък и по-бърз от RSA при същата сигурност, а модерните клиенти го поддържат.

Издайте един сертификат за всички поддомейни:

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

### Предайте го на nginx и ejabberd

ejabberd не работи като root, затова му е необходимо разрешение да чете частния ключ. Следващият малък скрипт се грижи за това след всяко подновяване и презарежда услугите. Това, което още не е инсталирано, той пропуска:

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

По този начин няма да се окажете с подновен сертификат, който услугите не използват.

По-старите ръководства тук създават и файл с DH параметри. Той не е необходим, защото всички шифри в това ръководство използват елиптични криви (ECDHE).

---

## Част 4: PostgreSQL

Базата данни се инсталира преди ejabberd, защото той се свързва с нея още при стартиране.

### Инсталирайте PostgreSQL

```bash
apt install -y postgresql
```

### Създайте базата и потребителя за ejabberd

```bash
sudo -u postgres psql << 'EOF'
CREATE USER ejabberd WITH PASSWORD 'YourStrongDatabasePassword';
CREATE DATABASE ejabberd OWNER ejabberd;
REVOKE CONNECT ON DATABASE ejabberd FROM PUBLIC;
EOF
```

Потребителят притежава само тази база. Това е необходимо, за да може ejabberd да създаде таблиците си и да ги променя при обновяване.

### Настройте pg_hba.conf

Името на папката съдържа версията на PostgreSQL. Звездичката в командата я замества, така че не е необходимо да я знаете:

```bash
vim /etc/postgresql/*/main/pg_hba.conf
```

Намерете правилата за достъп в края на файла и се уверете, че изглеждат така:

```text
local   all   postgres                  peer
local   all   all                       peer
host    all   all   127.0.0.1/32        scram-sha-256
host    all   all   ::1/128             scram-sha-256
```

Използвайте `scram-sha-256`, а не `md5`, който е остарял и по-слаб. Никога не използвайте `trust`, защото с него базата не изисква парола.

Ако нямате реплика, изтрийте редовете с `replication` или сложете `#` пред тях.

```bash
systemctl reload postgresql
```

### Уверете се, че PostgreSQL не е достъпен отвън

```bash
ss -tlnp | grep postgres
# Трябва да показва само 127.0.0.1:5432 и [::1]:5432
```

Ако видите `0.0.0.0:5432`, задайте `listen_addresses` в `postgresql.conf` на `localhost` и рестартирайте PostgreSQL.

---

## Част 5: ejabberd

### Инсталирайте ejabberd

Използвайте хранилището на ProcessOne, компанията, която разработва ejabberd. Версиите в дистрибуциите често са стари, а от хранилището ще получавате обновявания чрез `apt`:

```bash
curl -fo /etc/apt/sources.list.d/ejabberd.list https://repo.process-one.net/ejabberd.list
curl -fo /etc/apt/trusted.gpg.d/ejabberd.gpg https://repo.process-one.net/ejabberd.gpg
apt update
apt install -y ejabberd
systemctl stop ejabberd
rm -f /opt/ejabberd/logs/ejabberd.log
```

Пакетът веднага стартира ejabberd със собствените си настройки. Последните две команди го спират и изтриват лога от това първо стартиране, защото грешките в него нямат връзка с Вашата конфигурация.

### Защитете Erlang

Това е една от най-често пропусканите стъпки. Erlang използва отделна програма (epmd на порт 4369) и още един порт (distribution port), през които сървърите в един клъстер се свързват помежду си. По подразбиране и двата порта слушат на всички мрежови адреси.

Вторият порт е особено опасен. Ако някой има достъп до него и знае Вашето Erlang cookie, той може да изпълнява на сървъра каквото пожелае. По подразбиране номерът на порта е случаен, което затруднява и защитната стена.

Поправете това, преди да стартирате ejabberd:

```bash
vim /opt/ejabberd/conf/ejabberdctl.cfg
```

Намерете тези две настройки, махнете `#` пред тях и им задайте следните стойности:

```bash
INET_DIST_INTERFACE=127.0.0.1
ERL_DIST_PORT=5210
```

Когато `ERL_DIST_PORT` е зададен, epmd не е необходим и не се стартира. Портът на Erlang вече е постоянен и достъпен само от самия сървър.

### Подгответе папката за файлове и сертификата

```bash
install -d -o ejabberd -g ejabberd -m 750 /var/lib/ejabberd-upload
/usr/local/sbin/reload-certs.sh
```

Втората команда разрешава на ejabberd да чете ключа, след като потребителят му вече съществува.

### Задайте реда на стартиране

По подразбиране системата не знае, че ejabberd се нуждае от базата данни. С този малък файл PostgreSQL се стартира преди ejabberd и спира след него. Така при рестартиране на сървъра няма да изгубите съобщения:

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

### Пълният ejabberd.yml

Това е цялата конфигурация. Заменете навсякъде `domain.tld` с Вашия домейн, `YOUR_SERVER_IPV4` с публичния IP адрес на сървъра и паролата за базата с Вашата.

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

# База данни
default_db: sql
sql_type: pgsql
sql_server: 127.0.0.1
sql_database: ejabberd
sql_username: ejabberd
sql_password: 'YourStrongDatabasePassword'
update_sql_schema: true

# Профили: паролите се пазят като SCRAM хешове, никога в открит вид
auth_method: sql
auth_password_format: scram
auth_scram_hash: sha256
disable_sasl_mechanisms:
  - "digest-md5"
  - "X-OAUTH2"

# nginx е на същата машина и предава истинския адрес на посетителя
trusted_proxies:
  - 127.0.0.1

listen:
  # Клиенти: STARTTLS и Direct TLS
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

  # Други сървъри: STARTTLS и Direct TLS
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

  # Уеб услуги: само на localhost, nginx препраща заявките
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

  # API: само на localhost, използва го услугата с hCaptcha
  - port: 5281
    ip: "127.0.0.1"
    module: ejabberd_http
    request_handlers:
      /api: mod_http_api

  # STUN/TURN за гласови и видео разговори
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
  # Услугата с hCaptcha може само да създава покани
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
  # Мегабайти качени файлове за всеки потребител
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
    # Без порт в адреса, защото nginx препраща /upload от порт 443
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
    # Без тези два реда портът може да е отворен само на localhost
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
    # Само човек с покана може да си създаде профил. Всички останали
    # получават адреса на страницата с hCaptcha.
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

Няколко настройки заслужават внимание:

**`auth_password_format: scram`** пази паролите като SCRAM хешове със сол. Ако базата бъде открадната, нападателят няма да получи самите пароли, а ще трябва да ги отгатва една по една. Слабите пароли все пак могат да бъдат отгатнати, затова е добавена и настройката `password_strength`.

**`disable_sasl_mechanisms`** изключва DIGEST-MD5, стар начин за влизане, който работи само с пароли, записани в открит вид.

**`allow_modules`** в `mod_register` затваря свободната регистрация. Само `mod_invites` може да създава профили, така че всеки нов потребител се нуждае от покана.

**`api_permissions`** позволява на услугата с hCaptcha да създава покани и нищо друго. Без такова правило всяка програма на сървъра с достъп до API би могла да управлява целия ejabberd.

**`mod_fail2ban`** е вградената в ejabberd защита от отгатване на пароли. След пет неуспешни опита адресът е блокиран за шест часа.

**`show_os: false`** в `mod_version` скрива операционната система и нейната версия, когато някой попита за версията на сървъра. Няма причина да споделяте това.

**Уеб услугите слушат на `127.0.0.1`**, а не на `::`. nginx препраща само това, което трябва да е публично. Дори защитната стена да е настроена грешно, никой няма да има директен достъп до тези портове.

Във файла е паролата за базата, затова ограничете достъпа до него. След това стартирайте ejabberd и създайте профила на администратора. Редът с `read` пита за паролата, без тя да остане в историята на командите:

```bash
chown ejabberd:ejabberd /opt/ejabberd/conf/ejabberd.yml
chmod 600 /opt/ejabberd/conf/ejabberd.yml
systemctl enable --now ejabberd
ejabberdctl status

read -rsp "Admin password: " PW; echo
ejabberdctl register admin domain.tld "$PW"; unset PW
```

Ако нещо не работи, причината ще бъде записана в `/opt/ejabberd/logs/ejabberd.log`. Две предупреждения там са очаквани. Едното е за `mod_host_meta` без криптиране, защото криптирането го добавя nginx. Другото е за `mod_http_api` и адреса 127.0.0.1.

След стартирането проверете дали Erlang е достъпен само от самия сървър:

```bash
ss -tlnp | grep -E "4369|5210"
# Трябва да показва само: 127.0.0.1:5210
# Порт 4369 (epmd) изобщо не трябва да се появява
```

---

## Част 6: Сайтът в nginx

Сега заменете началната страница с истинския сайт. nginx показва Вашия уебсайт и препраща заявките за XMPP към ejabberd:

```bash
rm /etc/nginx/sites-enabled/default
mkdir -p /var/www/domain.tld/site
vim /etc/nginx/conf.d/domain.tld.conf
```

```nginx
# Ограничение на заявките за страниците с регистрация и покани
limit_req_zone $binary_remote_addr zone=invites:10m rate=20r/m;

# WebSocket се нуждае от заглавката Upgrade, останалите заявки не
map $http_upgrade $connection_upgrade {
    default upgrade;
    ''      close;
}

server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name domain.tld conference.domain.tld proxy.domain.tld pubsub.domain.tld upload.domain.tld;
    server_tokens off;

    # Подновяване на сертификатите
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }

    location / {
        return 301 https://$host$request_uri;
    }
}

server {
    # От nginx 1.25.1 нататък може да пишете "listen 443 ssl" и "http2 on;"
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

    # Защитни HTTP заглавки
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains" always;
    add_header Permissions-Policy "geolocation=(), camera=(), microphone=()" always;
    add_header Referrer-Policy "no-referrer" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self' https://hcaptcha.com https://*.hcaptcha.com; style-src 'self' 'unsafe-inline' https://hcaptcha.com https://*.hcaptcha.com; img-src 'self' data:; connect-src 'self' https://hcaptcha.com https://*.hcaptcha.com; frame-src https://hcaptcha.com https://*.hcaptcha.com; object-src 'none'; base-uri 'self'; frame-ancestors 'self'" always;

    # Заглавки за всичко, което се препраща
    proxy_http_version 1.1;
    proxy_set_header Host              $host;
    proxy_set_header X-Real-IP         $remote_addr;
    proxy_set_header X-Forwarded-For   $remote_addr;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header Upgrade           $http_upgrade;
    proxy_set_header Connection        $connection_upgrade;

    # Регистрация: страницата с hCaptcha
    location = /join {
        limit_req zone=invites burst=10 nodelay;
        limit_req_status 429;
        proxy_pass http://127.0.0.1:5555;
    }

    # Страниците с покани на ejabberd. Без покана посетителят отива при hCaptcha.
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

    # Качване на файлове, без порт в адреса
    location /upload/ {
        proxy_request_buffering off;
        client_max_body_size 105M;
        proxy_pass http://127.0.0.1:8444;
    }

    # Уеб клиенти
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

    # Административният панел на ejabberd, само от Вашия адрес
    location /admin/ {
        allow YOUR_TRUSTED_IP;
        deny all;
        proxy_pass http://127.0.0.1:8444;
    }
}
```

И тук има няколко настройки, които се нуждаят от обяснение:

**`ssl_session_tickets off`** е важно за forward secrecy. nginx преди версия 1.23.2, например в Debian 12, криптира всички session tickets с един и същ ключ, докато не бъде рестартиран. Ако този ключ бъде откраднат, записани TLS 1.2 връзки могат да бъдат декриптирани. По-новите версии сменят ключа сами, но когато няма session tickets, няма и ключ, който да бъде откраднат.

**`ssl_prefer_server_ciphers off`** е подходящо, защото всички шифри в списъка са силни. Всяко устройство може да избере най-бързия за него.

**`X-Forwarded-For $remote_addr`** заменя това, което посетителят е изпратил. Ако посетителите можеха да добавят своя стойност, щяха да се представят за друг адрес.

**Блокът `/upload/`** премахва номера на порта от връзките към файлове. В разговора криптираните файлове изглеждат така: `aesgcm://domain.tld/upload/...`.

**Няма OCSP stapling**, което по-старите ръководства препоръчват. Let's Encrypt спря OCSP през 2025 г.

Включете сайта:

```bash
echo "Welcome to domain.tld" > /var/www/domain.tld/site/index.html
nginx -t && systemctl reload nginx
```

---

## Част 7: Регистрация с hCaptcha

Зад страницата `/join` работи малка услуга на Python. Тя проверява отговора на hCaptcha, позволява по една покана на час за всеки адрес и след това иска от ejabberd връзка с покана за еднократна употреба.

### Регистрирайте се в hCaptcha

Отворете https://www.hcaptcha.com и си създайте безплатен профил. Добавете домейна си и запишете двата ключа: **Site Key** и **Secret Key**.

### AbuseIPDB (по желание)

С безплатен профил от https://www.abuseipdb.com/register услугата може да отказва и адреси с лоша репутация. Първо помислете за поверителността: така IP адресът на всеки нов потребител се изпраща на още една компания. Същото важи и за hCaptcha. Опишете и двете в политиката си за поверителност. Ако не въведете ключ за AbuseIPDB, тази проверка се пропуска.

### Подгответе Python

```bash
apt install -y python3-venv
mkdir -p /opt/hcaptcha-gate
python3 -m venv /opt/hcaptcha-gate/venv
/opt/hcaptcha-gate/venv/bin/pip install flask requests gunicorn
```

### Създайте програмата

```bash
vim /opt/hcaptcha-gate/app.py
```

```python
"""Регистрация с hCaptcha: един верен отговор дава една покана за ejabberd."""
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
ABUSE_SCORE   = 50        # отказва адреси с тази или по-висока оценка
INVITE_EVERY  = 3600      # секунди между две покани за един адрес
MAX_REMEMBER  = 100_000   # най-много запомнени адреси

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
# nginx предава адреса на посетителя в X-Forwarded-For. Без този ред
# всички посетители ще изглеждат като 127.0.0.1.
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
    """По един ключ на посетител. При IPv6 всеки има цяла мрежа /64, затова броим нея."""
    ip = ipaddress.ip_address(address)
    if ip.version == 6:
        return str(ipaddress.ip_network((ip, 64), strict=False))
    return str(ip)


def claim(key):
    """Запазва поканата за този час. False, ако вече е използвана."""
    now = time.monotonic()
    with _lock:
        for old in [k for k, t in _last_invite.items() if now - t >= INVITE_EVERY]:
            del _last_invite[old]
        if key in _last_invite or len(_last_invite) >= MAX_REMEMBER:
            return False
        _last_invite[key] = now
        return True


def release(key):
    """Освобождава мястото, когато не е създадена покана."""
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
        return False      # услугата не работи: да не страдат истинските хора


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

### Запишете ключовете

Ключовете се пазят в отделен файл, който само root може да чете:

```bash
vim /etc/hcaptcha-gate.env
```

```ini
HCAPTCHA_SITE_KEY=your_hcaptcha_site_key
HCAPTCHA_SECRET_KEY=your_hcaptcha_secret_key
XMPP_HOST=domain.tld
# По желание
ABUSEIPDB_API_KEY=
```

```bash
chmod 600 /etc/hcaptcha-gate.env
```

### Създайте услугата в systemd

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
# Само един процес, защото списъкът с дадените покани е в неговата памет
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

## Част 8: CrowdSec

CrowdSec открива атаки в логовете и автоматично блокира нападателите. Той споделя данни за атаките, например IP адреса на нападателя, с останалите потребители на CrowdSec. Затова сървърът Ви блокира и адреси, които са атакували други.

```bash
curl -s https://install.crowdsec.net | bash
apt install -y crowdsec crowdsec-firewall-bouncer-iptables
systemctl enable crowdsec
systemctl start crowdsec
```

Вижте кои адреси е блокирал:

```bash
cscli decisions list
```

Първата команда добавя хранилището с пакетите на CrowdSec. Прочетете скрипта, преди да го изпълните, както всеки скрипт от интернет. При инсталирането CrowdSec открива познатите му услуги, например SSH и nginx, и включва правилата за тях. С `cscli collections list` ще видите кои са те. Той работи заедно с fail2ban.

---

## Част 9: Проверете всичко

### Проверете порта на Erlang

```bash
ss -tlnp | grep -E "4369|5210"
# Очаква се само 127.0.0.1:5210. Порт 4369 не трябва да се вижда.
```

### Проверете API на ejabberd

```bash
curl -s -X POST http://127.0.0.1:5281/api/generate_invite \
  -H "Content-Type: application/json" \
  -d '{"host": "domain.tld"}'
```

Отговорът съдържа `invite_uri` и `landing_page`. Всяка друга команда към API трябва да бъде отказана:

```bash
curl -s -X POST http://127.0.0.1:5281/api/registered_users \
  -H "Content-Type: application/json" -d '{"host": "domain.tld"}'
# Очаква се грешка, а не списък с потребители
```

### Проверете административния панел

Отворете `https://domain.tld/admin/` от Вашия доверен IP адрес и влезте като `admin@domain.tld`. От всеки друг адрес трябва да получите 403.

### Проверете регистрацията от начало до край

Отворете `https://domain.tld/join` в браузъра. Трябва да се появи hCaptcha. След верния отговор ще видите страница с адрес като `https://domain.tld/invites/TOKEN`. В нея има списък с приложения, QR код за телефона и връзка за регистрация в браузъра.

### Проверете изпращането на файлове

Изпратете файл от Вашето XMPP приложение. В криптиран разговор адресът изглежда така, без номер на порт:

```text
aesgcm://domain.tld/upload/hash/filename.ext#encryptionkey
```

### Проверете връзките отвън

Въведете домейна си в https://connect.xmpp.net. Там ще видите дали клиентите и другите сървъри могат да се свържат с Вашия и дали сертификатите са наред.

### Проверете връзката с други сървъри

Добавете контакт от друг сървър, изпратете му съобщение и вижте броя на връзките с други сървъри:

```bash
ejabberdctl outgoing_s2s_number
ejabberdctl incoming_s2s_number
```

---

## Част 10: Поддръжка

### Следете логовете на живо

```bash
tail -f /opt/ejabberd/logs/ejabberd.log
journalctl -fu hcaptcha-gate
tail -f /var/log/nginx/error.log
```

### Вижте регистрираните потребители

```bash
ejabberdctl registered_users domain.tld
```

### Изтрийте потребител

```bash
ejabberdctl unregister username domain.tld
```

### Блокирайте потребител

```bash
ejabberdctl ban_account username domain.tld "Reason for ban"
```

### Вижте кой е на линия

```bash
ejabberdctl connected_users
```

### Презаредете настройките на ejabberd без рестартиране

```bash
ejabberdctl reload_config
```

Ако е необходимо пълно рестартиране, използвайте `systemctl restart ejabberd`. След `ejabberdctl restart` системата смята, че ejabberd все още спира, и услугата остава в това състояние с минути.

### Подновяване на сертификата

acme.sh подновява сертификата автоматично чрез задача в cron, която сам добавя. `--reloadcmd`, който зададохме по-рано, предава новия сертификат на nginx и ejabberd. Проверете дали задачата съществува, кога е следващото подновяване и кой сертификат използва сървърът в момента:

```bash
crontab -l | grep acme
acme.sh --list
openssl s_client -connect domain.tld:5223 -servername domain.tld </dev/null 2>/dev/null | openssl x509 -noout -enddate
```

### Периодични проверки

На няколко месеца отделяйте време за тези бързи проверки:

```bash
# Чакащи обновявания за сигурност
apt list --upgradable 2>/dev/null | grep -i security

# Неочаквани портове, отворени към интернет
ss -tlnp | grep -v "127.0.0.1\|::1"

# Потребители, които могат да влизат в системата
grep -v "nologin\|false" /etc/passwd

# Членове на групата sudo
getent group sudo

# Файлове без собственик
find / -xdev -nouser 2>/dev/null
```

---

## Кратка справка за портовете

Това са всички портове, които сървърът използва. Списъкът е полезен, когато проверявате правилата на защитната стена.

| Порт | Протокол | Предназначение | Достъпен за |
|------|----------|----------------|-------------|
| 2222 | TCP | SSH за администратора | Само Вашия доверен IP адрес |
| 80 | TCP | Пренасочване от HTTP към HTTPS | Всички |
| 443 | TCP | nginx (целият уеб трафик) | Всички |
| 5222 | TCP | Връзки от клиенти (STARTTLS) | Всички |
| 5223 | TCP | Връзки от клиенти (Direct TLS) | Всички |
| 5269 | TCP | Връзки от други сървъри (STARTTLS) | Всички |
| 5270 | TCP | Връзки от други сървъри (Direct TLS) | Всички |
| 3478 | UDP | STUN/TURN | Всички |
| 5349 | TCP | STUN/TURN през TLS | Всички |
| 49152-65535 | UDP | Препращане на разговори (TURN) | Всички |
| 7777 | TCP | Директно изпращане на файлове (mod_proxy65) | Всички |
| 8444 | TCP | Уеб услуги на ejabberd (файлове, покани, администрация, WebSocket) | Само localhost (през nginx) |
| 5281 | TCP | API на ejabberd за услугата с hCaptcha | Само localhost |
| 5555 | TCP | Услугата с hCaptcha | Само localhost (през nginx) |
| 5432 | TCP | PostgreSQL | Само localhost |
| 5210 | TCP | Erlang distribution (постоянен) | Само localhost |

---

## Как работи защитата от ботове

Когато някой изпрати формуляра на `https://domain.tld/join`, проверките се извършват в този ред:

1. **hCaptcha** - отговорът се проверява в сървърите на hCaptcha. Без верен отговор заявката се отказва.

2. **По една покана на час** - ако от този адрес (при IPv6 от тази мрежа /64) вече е получена покана през последния час, заявката се отказва.

3. **AbuseIPDB (по желание)** - ако сте въвели ключ, адресът се проверява там и при оценка 50 или повече регистрацията се отказва.

4. **Покана** - едва тогава услугата иска от ejabberd връзка със случаен код, която важи два часа и само за една регистрация.

Освен това ejabberd създава само по един профил на всеки 10 минути от един адрес, nginx допуска до тези страници най-много 20 заявки в минута, а CrowdSec следи логовете за атаки.

Свободната регистрация от приложенията е затворена. Ако някой опита, сървърът му отговаря с връзка към страницата `/join`.

Никоя captcha не спира всички ботове, а някой може да я реши и сам, след което да изпраща спам. Оставете `registration_watchers` включена, за да виждате всеки нов профил.

---

## Препоръчани XMPP приложения

Насочете новите потребители към тези приложения. Всички поддържат криптиране от край до край с OMEMO. Страницата с поканата също показва списък с приложения, както и формуляр в браузъра за тези, които не могат да отварят покани.

- **Android**: Conversations (https://conversations.im)
- **iOS**: Siskin IM или Monal
- **Компютър**: Gajim (Linux/Windows), Dino (Linux) или Beagle IM (macOS)

---

Това е всичко: защитен сървър, регистрация само с покана и лесно начало за новите потребители. За сървъра е достатъчен и малък VPS, а след като го настроите, почти не изисква поддръжка.

---

*Командите и конфигурационните файлове в това ръководство са проверени през декември 2026 г. с ejabberd 26.12 на нови сървъри с Debian 12, Debian 13 и Ubuntu 24.04.*
