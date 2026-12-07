#!/bin/bash
set -euo pipefail
umask 077
node=$(hostname -s)
priv=/root/arali-private
public=/home/ericka/trabajo3/arali-code
install -d -m 700 "$priv"
if [ "$node" != dir01 ] && [ -f /home/ericka/trabajo3/arali-bundle.tgz ]; then
 tar -xzf /home/ericka/trabajo3/arali-bundle.tgz -C "$priv"
 rm -f /home/ericka/trabajo3/arali-bundle.tgz
fi
if [ "$node" = pc01 ]; then rm -f "$priv/app01.key" "$priv/app01.csr" "$priv/app01.ext" "$priv/app01.crt"; fi
if [ "$node" = dir01 ]; then cp /root/trabajo3-pki/ca.crt "$priv/ca.crt"; fi
install -m 644 "$priv/ca.crt" /usr/local/share/ca-certificates/arali-trabajo3-ca.crt
update-ca-certificates >/dev/null
python3 - "$node" <<'PY'
import json,pathlib,sys
node=sys.argv[1]
private=pathlib.Path('/root/arali-private')
secret=json.loads((private/'services.json').read_text())['sssd']
base='dc=cordero,dc=arali,dc=test'
host_filter='' if node=='app01' else f'(host={node})'
config=f'''[sssd]
config_file_version = 2
domains = cordero.arali.test

[nss]
memcache_timeout = 0

[domain/cordero.arali.test]
id_provider = ldap
auth_provider = ldap
chpass_provider = ldap
access_provider = ldap
sudo_provider = ldap
ldap_uri = ldap://dir01.cordero.arali.test
ldap_search_base = {base}
ldap_user_search_base = ou=people,{base}
ldap_group_search_base = ou=groups,{base}
ldap_sudo_search_base = ou=sudoers,{base}
ldap_access_order = filter
ldap_access_filter = (&(loginShell=/bin/bash){host_filter})
ldap_schema = rfc2307
ldap_id_use_start_tls = true
ldap_tls_reqcert = demand
ldap_tls_cacert = /etc/ssl/certs/ca-certificates.crt
ldap_default_bind_dn = cn=lector-sssd,ou=services,{base}
ldap_default_authtok_type = password
ldap_default_authtok = {secret}
cache_credentials = false
entry_cache_timeout = 5
ldap_sudo_smart_refresh_interval = 10
use_fully_qualified_names = false
fallback_homedir = /home/%u
default_shell = /bin/bash
'''
path=pathlib.Path('/etc/sssd/sssd.conf');path.write_text(config);path.chmod(0o600)
p=pathlib.Path('/etc/nsswitch.conf');lines=p.read_text().splitlines()
for i,line in enumerate(lines):
    if line.split(':')[0] in ('passwd','group','shadow') and 'sss' not in line.split(): lines[i]=line+' sss'
if not any(line.startswith('sudoers:') for line in lines):lines.append('sudoers:        files sss')
p.write_text('\n'.join(lines)+'\n')
PY
pam-auth-update --enable sss mkhomedir
systemctl enable --now sssd.service sssd-sudo.socket
sssctl config-check
systemctl restart sssd
sss_cache -E
for retry in $(seq 1 12); do getent group ventas finanzas ti externos && break; sleep 2; done
getent group ti >/dev/null
cat >/etc/ssh/sshd_config.d/98-arali.conf <<'EOF'
Match LocalAddress 192.168.56.NODE LocalPort 22
    PasswordAuthentication yes
    KbdInteractiveAuthentication no
    DisableForwarding yes
    AllowGroups ericka GROUPS
Match all
EOF
case "$node" in
 dir01) octet=10;;
 app01) octet=20;;
 pc01) octet=30;;
esac
sed -i "s/NODE/$octet/;s/GROUPS/arali-login-$node/" /etc/ssh/sshd_config.d/98-arali.conf
sshd -t
systemctl reload ssh
if [ "$node" = app01 ]; then
 grep -Fq 'accessfile=/etc/security/arali-console.conf' /etc/pam.d/login || printf '%s\n' 'account required pam_access.so accessfile=/etc/security/arali-console.conf' >> /etc/pam.d/login
 install -m 644 /dev/null /etc/security/arali-console.conf
 printf '%s\n' '+ : (arali-login-app01) ericka root : ALL' '- : ALL : ALL' >/etc/security/arali-console.conf
 install -d -o root -g root -m 755 /srv/arali
 for dir in ventas finanzas ti; do
  install -d -o root -g "$dir" -m 2770 "/srv/arali/$dir"
  setfacl -d -m u::rwx,g::rwx,o::--- "/srv/arali/$dir"
 done
 install -d -o root -g ti -m 3770 /srv/arali/publico
 setfacl -m u:pablo.jimenez:---,g:ventas:rwx,g:finanzas:rwx,g:ti:rwx /srv/arali/publico
 setfacl -d -m u:pablo.jimenez:---,g:ventas:rwx,g:finanzas:rwx,g:ti:rwx,o::--- /srv/arali/publico
 setfacl -m u:maria.castillo:rx /srv/arali/ventas
 setfacl -d -m u:maria.castillo:rx /srv/arali/ventas
 setfacl -m u:pablo.jimenez:rx /srv/arali/finanzas
 setfacl -d -m u:pablo.jimenez:rx /srv/arali/finanzas
 cat > /etc/ssh/arali-sftp.conf <<'EOF'
Port 2222
ListenAddress 192.168.56.20
PidFile /run/arali-sftp.pid
PermitRootLogin no
UsePAM yes
PasswordAuthentication yes
PubkeyAuthentication no
KbdInteractiveAuthentication no
AllowGroups ti finanzas ventas externos
DisableForwarding yes
PermitTTY no
ChrootDirectory /srv/arali
Subsystem sftp internal-sftp
ForceCommand internal-sftp -d / -u 0007
EOF
 cat >/etc/systemd/system/arali-sftp.service <<'EOF'
[Unit]
Description=Arali SFTP confinado a /srv/arali
After=network-online.target sssd.service ssh.service
Wants=network-online.target
[Service]
ExecStartPre=/usr/sbin/sshd -t -f /etc/ssh/arali-sftp.conf
ExecStart=/usr/sbin/sshd -D -e -f /etc/ssh/arali-sftp.conf
Restart=on-failure
[Install]
WantedBy=multi-user.target
EOF
 install -D -m 644 "$priv/app01.crt" /etc/ssl/certs/arali-app01.crt
 install -D -m 600 "$priv/app01.key" /etc/ssl/private/arali-app01.key
 install -d -m 750 -o root -g proxy /etc/squid/tls /etc/arali
 install -m 640 -o root -g proxy "$priv/app01.crt" /etc/squid/tls/app01.crt
 install -m 640 -o root -g proxy "$priv/app01.key" /etc/squid/tls/app01.key
 install -D -m 755 "$public/proxy/squid_ldap.py" /usr/local/lib/arali/squid_ldap.py
 install -D -m 755 "$public/proxy/reporte_proxy.py" /usr/local/bin/arali-reporte-proxy
 install -m 644 "$public/proxy/arali-sociales.txt" /etc/squid/arali-sociales.txt
 cp -an /etc/squid/squid.conf /root/arali-backups/squid.conf.before-arali
 install -m 644 "$public/proxy/squid.conf" /etc/squid/squid.conf
 getent passwd arali-panel >/dev/null || useradd --system --user-group --shell /usr/sbin/nologin arali-panel
 install -d -m 755 /opt/arali-panel
 cp -r "$public/panel/app.py" "$public/panel/static" "$public/panel/templates" /opt/arali-panel/
 chmod -R a+rX /opt/arali-panel
 install -m 644 "$public/panel/arali-panel.service" /etc/systemd/system/arali-panel.service
 install -m 644 "$public/panel/nginx.conf" /etc/nginx/sites-available/arali-panel
 ln -sfn /etc/nginx/sites-available/arali-panel /etc/nginx/sites-enabled/arali-panel
 python3 - "$public" <<'PY'
import grp,json,pathlib,secrets,sys,os
private=pathlib.Path('/root/arali-private')
code=pathlib.Path(sys.argv[1]); secrets_ldap=json.loads((private/'services.json').read_text())
proxy=json.loads((code/'proxy/proxy.json.example').read_text());proxy['bind_password']=secrets_ldap['proxy']
p=pathlib.Path('/etc/arali/proxy.json');p.write_text(json.dumps(proxy));p.chmod(0o640);os.chown(p,0,grp.getgrnam('proxy').gr_gid)
env=(code/'panel/panel.env.example').read_text().replace('REEMPLAZAR_SOLO_DENTRO_DE_APP01',secrets_ldap['panel']).replace('REEMPLAZAR_POR_UN_SECRETO_ALEATORIO_DE_64_CARACTERES',secrets.token_hex(32))
p=pathlib.Path('/etc/arali/panel.env');p.write_text(env);p.chmod(0o600)
PY
 systemctl daemon-reload
 systemctl enable --now arali-sftp arali-panel
 systemctl restart arali-panel
 squid -k parse
 systemctl enable squid
 systemctl restart --no-block squid
 nginx -t
 systemctl enable --now nginx
 systemctl reload nginx
fi
printf 'EQUIPO=%s USUARIO=%s FECHA=%s\n' "$(hostname -f)" "$(id -un)" "$(date -Is)"
ss -lnt
