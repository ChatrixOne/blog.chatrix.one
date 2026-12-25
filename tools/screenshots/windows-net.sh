#!/bin/bash
# Runs inside NUC CT 140 as root, after server-setup.sh. Lets the Windows VM
# (Proxmox VM 150 win11-shots), and nothing else on the network, use the fake
# chatrix.one, which itself stays on 127.0.0.1.
#
# - nftables: only the VM's network card may reach the chat ports and the DNS.
# - A third dnsmasq on the CT's address fakes the XMPP records for the VM. The
#   website chatrix.one stays real, except with "nosite": then the name
#   chatrix.one points here too, for apps that ask the website how to connect
#   (otherwise a test login could reach the real server).
# Nothing is enabled at boot. Usage: windows-net.sh start [nosite] | stop
set -euo pipefail
[[ $(hostname) == android-test ]] || { echo "only for CT 140 android-test" >&2; exit 1; }
# another VM: VM_MAC=<its card> windows-net.sh start (the Linux Mint one for Dino)
VM_MAC=${VM_MAC:-bc:24:11:04:a4:ab}
[[ $VM_MAC =~ ^([0-9a-f]{2}:){5}[0-9a-f]{2}$ ]] || { echo "bad VM_MAC" >&2; exit 1; }
IP=10.10.99.40
D=chatrix.one
case ${1:-} in
  stop)
    systemctl stop blog-dns-win 2>/dev/null || true
    nft delete table inet blogwin 2>/dev/null || true
    sysctl -qw net.ipv4.conf.eth0.route_localnet=0
    echo stopped; exit 0 ;;
  start) ;;
  *) echo "usage: windows-net.sh start [nosite] | stop" >&2; exit 1 ;;
esac
site=()
[[ ${2:-} == nosite ]] && site=(--host-record="$D,$IP")

# The rules come before route_localnet, so the loopback services are never open.
nft -f - <<RULES
table inet blogwin
delete table inet blogwin
table inet blogwin {
  chain nat {
    type nat hook prerouting priority dstnat;
    iifname eth0 ether saddr $VM_MAC ip daddr $IP tcp dport { 5322, 5323, 5443 } dnat ip to 127.0.0.1
  }
  chain in {
    type filter hook input priority filter;
    iifname eth0 ip daddr 127.0.0.0/8 ct status dnat accept
    iifname eth0 ip daddr 127.0.0.0/8 drop
    iifname eth0 meta l4proto { tcp, udp } th dport 53 ether saddr != $VM_MAC drop
  }
}
RULES
sysctl -qw net.ipv4.conf.eth0.route_localnet=1
systemctl stop blog-dns-win 2>/dev/null || true
systemd-run --quiet --collect --unit=blog-dns-win \
  /usr/sbin/dnsmasq --keep-in-foreground --conf-file=/dev/null --no-resolv --no-hosts \
  --server=9.9.9.9 --listen-address="$IP" --bind-interfaces \
  --srv-host="_xmpp-client._tcp.$D,blogxmpp.test,5322,0,5" \
  --srv-host="_xmpps-client._tcp.$D,blogxmpp.test,5323,0,5" \
  --address="/blogxmpp.test/$IP" --address="/upload.$D/$IP" "${site[@]}"
sleep 1
echo "dns: $(systemctl is-active blog-dns-win), xmpp: $(systemctl is-active blog-xmpp)"
