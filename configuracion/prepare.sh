#!/bin/bash
set -euo pipefail
umask 077
stamp=$(date +%Y%m%d-%H%M%S)
mkdir -p /root/arali-backups /root/arali-private /var/log/arali-evidencias
tar -czf /root/arali-backups/config-$stamp.tgz /etc/ldap /etc/sssd /etc/ssh /etc/pam.d /etc/nsswitch.conf /etc/ufw /etc/nginx 2>/dev/null || test "$?" = 2
if systemctl is-active --quiet slapd; then
 slapcat -n 0 > /root/arali-backups/config-$stamp.ldif
 slapcat -n 1 > /root/arali-backups/data-$stamp.ldif
 cat > /root/arali-private/local-admin.ldif <<'EOF'
dn: olcDatabase={1}mdb,cn=config
changetype: modify
add: olcAccess
olcAccess: {0}to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" manage by * break
-
replace: olcSecurity
olcSecurity: simple_bind=128
EOF
 ldapmodify -Q -Y EXTERNAL -H ldapi:/// -f /root/arali-private/local-admin.ldif
fi
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq sssd-ldap libnss-sss libpam-sss libsss-sudo sssd-tools ldap-utils acl tcpdump nmap python3-ldap3 python3-paramiko python3-pexpect python3-requests pamtester
if test "$(hostname -s)" = app01; then apt-get install -y -qq squid-openssl python3-flask python3-gunicorn nginx; fi
printf 'PREPARACION_COMPLETA EQUIPO=%s FECHA=%s\n' "$(hostname)" "$(date -Is)"
systemctl list-units --type=service --state=running --no-pager
if test "$(hostname -s)" = dir01; then find /root /home/ericka/trabajo3 /etc/ssl -maxdepth 4 -type f \( -name '*ca*key*' -o -name '*.key' -o -name '*ca*.crt' \) -printf '%p\n'; fi
