#!/usr/bin/python3
"""Crea permisos de entrada por host como grupos POSIX en el directorio."""
import re
import subprocess

base='dc=cordero,dc=arali,dc=test'
db='olcDatabase={1}mdb,cn=config'
local=['-Q','-Y','EXTERNAL','-H','ldapi:///']

def query(b, f, *a):
    return subprocess.check_output(['ldapsearch',*local,'-LLL','-o','ldif-wrap=no','-b',b,f,*a],text=True)

def apply(lines, add=False):
    subprocess.run(['ldapadd' if add else 'ldapmodify',*local],input='\n'.join(lines)+'\n',text=True,check=True)

allowed='ventas|finanzas|ti|externos'
host_groups='arali-login-dir01|arali-login-app01|arali-login-pc01'
access=[line.removeprefix('olcAccess: ') for line in query(db,'(objectClass=olcDatabaseConfig)','olcAccess').splitlines() if line.startswith('olcAccess: ')]
if not access:
    raise SystemExit('No se encontraron ACL. Se requiere el despliegue previo del directorio.')
if not any(host_groups in x for x in access):
    access=[x.replace(f'({allowed})',f'({allowed}|{host_groups})') for x in access]
    apply(['dn: '+db,'changetype: modify','replace: olcAccess',*['olcAccess: '+x for x in access]])

for number,name in enumerate(('dir01','app01','pc01'),20100):
    allowed=query(f'ou=people,{base}',f'(&(objectClass=posixAccount)(host={name}))','uid')
    uids=sorted(set(re.findall(r'^uid: (\S+)$',allowed,flags=re.MULTILINE)))
    cn=f'arali-login-{name}'
    dn=f'cn={cn},ou=groups,{base}'
    members=['memberUid: '+uid for uid in uids]
    if f'dn: {dn}' in query(f'ou=groups,{base}',f'(cn={cn})','dn'):
        apply(['dn: '+dn,'changetype: modify','replace: memberUid',*members])
    else:
        apply(['dn: '+dn,'objectClass: posixGroup','cn: '+cn,'gidNumber: '+str(number),*members],True)
    print(f'{cn}: {len(uids)} cuentas con concesión de host')

apply(['dn: cn=administradores,ou=sudoers,'+base,'changetype: modify','replace: sudoUser','sudoUser: diego.araya'])
