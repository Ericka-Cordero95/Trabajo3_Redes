#!/usr/bin/python3
"""Helpers Squid: autenticación y autorización LDAP con StartTLS obligatorio."""
import datetime as dt
import json
import re
import ssl
import sys
from pathlib import Path
from urllib.parse import unquote
from ldap3 import BASE, SUBTREE, Connection, Server, Tls
from ldap3.utils.conv import escape_filter_chars

CONFIG = Path('/etc/arali/proxy.json')
GROUPS = {'ventas': '20000', 'finanzas': '20001', 'ti': '20002', 'externos': '20003'}
UID = re.compile(r'[a-z][a-z0-9._-]{0,63}\Z')

def value(entry, name, default=''):
    for key, values in entry.entry_raw_attributes.items():
        if key.lower() == name.lower() and values:
            return values[0].decode('utf-8')
    return default

def timestamp(text):
    for fmt in ('%Y%m%d%H%M%SZ', '%Y%m%d%H%MZ', '%Y%m%d%H%M%S.%fZ'):
        try:
            return dt.datetime.strptime(text, fmt).replace(tzinfo=dt.timezone.utc)
        except ValueError:
            pass
    raise ValueError('fecha LDAP no válida')

class Directory:
    def __init__(self, cfg):
        self.cfg = cfg
        self.server = Server(cfg['host'], port=389, connect_timeout=5,
            tls=Tls(validate=ssl.CERT_REQUIRED, ca_certs_file=cfg['ca_file'],
                    valid_names=[cfg['host']]), get_info=None)

    def connect(self, dn, password):
        if not password:
            raise ValueError('bind vacío rechazado')
        conn = Connection(self.server, user=dn, password=password,
            receive_timeout=7, raise_exceptions=True, auto_referrals=False)
        try:
            conn.open()
            if not conn.start_tls() or not conn.bind():
                raise ValueError('autenticación rechazada')
            return conn
        except Exception:
            conn.unbind()
            raise

    def lookup(self, username):
        conn = self.connect(self.cfg['bind_dn'], self.cfg['bind_password'])
        try:
            conn.search(self.cfg['people_base'],
                '(&(objectClass=posixAccount)(uid=' + escape_filter_chars(username) + '))',
                SUBTREE, attributes=['uid', 'gidNumber', 'pwdAccountLockedTime',
                'pwdPolicySubentry', 'pwdReset', 'shadowExpire', 'pwdChangedTime', 'pwdEndTime'])
            if len(conn.entries) != 1:
                return None
            entry = conn.entries[0]
            now = dt.datetime.now(dt.timezone.utc)
            if value(entry, 'pwdReset').upper() == 'TRUE':
                return None
            expired = value(entry, 'shadowExpire')
            if expired and int(expired) >= 0 and int(expired) <= int(now.timestamp() // 86400):
                return None
            end = value(entry, 'pwdEndTime')
            if end and now >= timestamp(end):
                return None
            policy_dn = value(entry, 'pwdPolicySubentry', self.cfg['default_policy'])
            conn.search(policy_dn, '(objectClass=pwdPolicy)', BASE,
                attributes=['pwdLockoutDuration', 'pwdMaxAge'])
            if len(conn.entries) != 1:
                raise ValueError('política inaccesible')
            policy = conn.entries[0]
            locked = value(entry, 'pwdAccountLockedTime')
            duration = int(value(policy, 'pwdLockoutDuration', '0'))
            if locked:
                if locked == '000001010000Z' or duration == 0:
                    return None
                if now < timestamp(locked) + dt.timedelta(seconds=duration):
                    return None
            changed = value(entry, 'pwdChangedTime')
            max_age = int(value(policy, 'pwdMaxAge', '0'))
            if changed and max_age and now >= timestamp(changed) + dt.timedelta(seconds=max_age):
                return None
            return entry.entry_dn, value(entry, 'gidNumber')
        finally:
            conn.unbind()

    def authenticate(self, username, password):
        identity = self.lookup(username)
        if not identity:
            return False
        conn = self.connect(identity[0], password)
        conn.unbind()
        return True

    def authorized(self, username, role):
        identity = self.lookup(username)
        return bool(identity and (role == 'activo' or GROUPS.get(role) == identity[1]))

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ('auth', 'acl'):
        return 2
    directory = Directory(json.loads(CONFIG.read_text(encoding='utf-8')))
    for line in sys.stdin:
        try:
            if len(line) > 16384:
                raise ValueError('solicitud demasiado larga')
            fields = line.rstrip('\r\n').split()
            if len(fields) != 2:
                raise ValueError('formato')
            username, argument = (unquote(x, errors='strict') for x in fields)
            if not UID.fullmatch(username) or not argument:
                raise ValueError('usuario o argumento inválido')
            result = (directory.authenticate(username, argument) if sys.argv[1] == 'auth'
                      else directory.authorized(username, argument))
            print('OK' if result else 'ERR', flush=True)
        except Exception:
            # Fallo cerrado. No imprimir entradas ni excepciones: pueden contener secretos.
            print('ERR', flush=True)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
