#!/bin/bash
set -e
node=$(hostname -s)
printf 'EQUIPO=%s USUARIO=%s FECHA=%s\n' "$(hostname -f)" "$(id -un)" "$(date -Is)"
ip -br -4 address
ip route
ss -lntu
systemctl is-enabled arali-firewall
case "$node" in
  dir01) ip=192.168.56.10; systemctl is-active slapd sssd; ;;
  app01) ip=192.168.56.20; systemctl is-active arali-panel squid nginx arali-sftp sssd; getfacl -p /srv/arali/*; ;;
  pc01) ip=192.168.56.30; systemctl is-active sssd; ;;
esac
echo 'Nmap local (todos los puertos TCP de la IP interna)'
nmap -n -Pn -sT -p- --open -T4 "$ip"
if [ "$node" = pc01 ]; then
 echo 'Nmap desde pc01 (solo red interna autorizada)'
 nmap -n -Pn -sT -p 22,80,389,443,636,2222,3128,8000,11434 --host-timeout 15s 192.168.56.10 192.168.56.20 192.168.56.30
fi
