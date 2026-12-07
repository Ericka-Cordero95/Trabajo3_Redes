set -e
node=$(hostname -s)
sss_cache -E
getent group "arali-login-$node"
cp --update=none /etc/ssh/sshd_config.d/98-arali.conf /root/arali-backups/98-arali.conf.before-hostgroups
sed -i "s/^    AllowGroups .*/    AllowGroups ericka arali-login-$node/" /etc/ssh/sshd_config.d/98-arali.conf
grep -q 'DisableForwarding yes' /etc/ssh/sshd_config.d/98-arali.conf || sed -i '/^    KbdInteractiveAuthentication no/a\    DisableForwarding yes' /etc/ssh/sshd_config.d/98-arali.conf
sshd -t
systemctl reload ssh
if [ "$node" = app01 ]; then
 printf '%s\n' '+ : (arali-login-app01) ericka root : ALL' '- : ALL : ALL' >/etc/security/arali-console.conf
 install -m 644 /home/ericka/trabajo3/arali-code/panel/app.py /opt/arali-panel/app.py
 systemctl restart arali-panel
fi
printf 'EQUIPO=%s USUARIO=%s FECHA=%s\n' "$(hostname -f)" "$(id -un)" "$(date -Is)"
cat /etc/ssh/sshd_config.d/98-arali.conf
