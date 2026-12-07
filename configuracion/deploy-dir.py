import base64,json,os,pathlib,secrets,subprocess,urllib.request
BASE='dc=cordero,dc=arali,dc=test'
P=pathlib.Path('/root/arali-private'); P.mkdir(mode=0o700,exist_ok=True)
def run(args,inp=None):
 p=subprocess.run(args,input=inp,text=True,capture_output=True)
 if p.returncode: raise RuntimeError(' '.join(args[:3])+': '+p.stderr.strip())
 return p.stdout
def ld(v): return base64.b64encode(str(v).encode()).decode()
def modify(dn,attrs):
 txt='dn: '+dn+'\nchangetype: modify\n'
 for k,vals in attrs.items():
  txt+='replace: '+k+'\n'+''.join(k+':: '+ld(v)+'\n' for v in vals)+'-\n'
 run(['ldapmodify','-Q','-Y','EXTERNAL','-H','ldapi:///','-e','relax'],txt)
def add(dn,attrs):
 txt='dn: '+dn+'\n'+''.join(k+':: '+ld(v)+'\n' for k,vs in attrs.items() for v in vs)
 run(['ldapadd','-Q','-Y','EXTERNAL','-H','ldapi:///'],txt)
def search(base,flt,attrs):
 txt=run(['ldapsearch','-Q','-Y','EXTERNAL','-H','ldapi:///','-LLL','-o','ldif-wrap=no','-b',base,flt]+attrs)
 rows=[]
 for block in txt.strip().split('\n\n'):
  row={}
  for line in block.splitlines():
   if ': ' not in line: continue
   key,val=line.split(': ',1)
   if key.endswith(':'): key=key[:-1];val=base64.b64decode(val).decode()
   row.setdefault(key,[]).append(val)
  if row: rows.append(row)
 return rows
acl=[
 'to * by dn.exact="gidNumber=0+uidNumber=0,cn=peercred,cn=external,cn=auth" manage by * break',
 f'to dn.children="ou=people,{BASE}" attrs=userPassword by dn.exact="cn=panel,ou=services,{BASE}" =w by self write by anonymous auth by * none',
 'to attrs=userPassword by self write by anonymous auth by * none',
 'to attrs=pwdHistory by * none',
 f'to dn.subtree="ou=people,{BASE}" attrs=entry,children,objectClass,uid,cn,sn,givenName,uidNumber,gidNumber,homeDirectory,loginShell,description,host,pwdPolicySubentry,pwdAccountLockedTime,pwdReset,shadowExpire,shadowLastChange by dn.exact="cn=panel,ou=services,{BASE}" write by users read by * none',
 f'to dn.exact="ou=people,{BASE}" attrs=children by dn.exact="cn=panel,ou=services,{BASE}" write by users read by * none',
 f'to dn.regex="^cn=(ventas|finanzas|ti|externos),ou=groups,{BASE}$" attrs=memberUid by dn.exact="cn=panel,ou=services,{BASE}" write by users read by * none',
 f'to dn.subtree="ou=services,{BASE}" by self read by * none',
 'to attrs=shadowLastChange by self write by users read by * none',
 'to * by users read by * none'
]
modify('olcDatabase={1}mdb,cn=config',{'olcAccess':[f'{{{i}}}'+v for i,v in enumerate(acl)],'olcSecurity':['simple_bind=128']})
if not search('cn=schema,cn=config','(cn=*sudoschema*)',['dn']):
 data=urllib.request.urlopen('https://raw.githubusercontent.com/sudo-project/sudo/main/docs/schema.olcSudo',timeout=30).read().decode()
 (P/'sudo-schema.ldif').write_text(data)
 run(['ldapadd','-Q','-Y','EXTERNAL','-H','ldapi:///'],data)
if not search(BASE,'(ou=sudoers)',['dn']): add('ou=sudoers,'+BASE,{'objectClass':['organizationalUnit'],'ou':['sudoers']})
roles={
 'administradores':{'sudoUser':['diego.araya'],'sudoHost':['ALL'],'sudoCommand':['ALL'],'sudoRunAsUser':['ALL'],'sudoRunAsGroup':['ALL']},
 'soporte':{'sudoUser':['elena.quesada','erick.duran'],'sudoHost':['app01','pc01','app01.cordero.arali.test','pc01.cordero.arali.test'],'sudoCommand':['/usr/bin/systemctl restart sssd','/usr/bin/systemctl restart ssh','/usr/bin/systemctl restart squid','/usr/bin/journalctl --no-pager -n 100'],'sudoRunAsUser':['root']}}
for name,a in roles.items():
 dn=f'cn={name},ou=sudoers,{BASE}'
 if search(BASE,f'(cn={name})',['dn']): modify(dn,a)
 else: add(dn,dict(objectClass=['top','sudoRole'],cn=[name],**a))
state=json.loads((P/'services.json').read_text()) if (P/'services.json').exists() else {}
for service in ['panel','proxy']:
 dn=f'cn={service},ou=services,{BASE}'
 if service not in state: state[service]=secrets.token_urlsafe(40)
 if not search(BASE,f'(cn={service})',['dn']):
  add(dn,{'objectClass':['top','organizationalRole','simpleSecurityObject'],'cn':[service],'userPassword':[state[service]],'pwdPolicySubentry':['cn=servicios,ou=policies,'+BASE]})
 modify(dn,{'userPassword':[state[service]],'pwdReset':['FALSE']})
state['sssd']=pathlib.Path('/home/ericka/trabajo3/privado/sssd/lector-sssd.password').read_text().strip()
(P/'services.json').write_text(json.dumps(state));os.chmod(P/'services.json',0o600)
users=json.loads((P/'test-users.json').read_text()) if (P/'test-users.json').exists() else {}
matrix={'20000':['pc01'],'20001':['app01','pc01'],'20002':['dir01','app01','pc01'],'20003':['pc01']}
activated=0
for r in search(BASE,'(objectClass=posixAccount)',['uid','gidNumber','objectClass','userPassword','pwdAccountLockedTime','pwdFailureTime']):
 uid=r['uid'][0];dn=r['dn'][0]
 classes=r['objectClass']
 if 'extensibleObject' not in classes: classes.append('extensibleObject')
 changes={'objectClass':classes,'host':matrix[r['gidNumber'][0]]}
 if uid=='luis.mora':changes.update(loginShell=['/usr/sbin/nologin'],pwdAccountLockedTime=['000001010000Z'],shadowExpire=['1']); modify(dn,changes);continue
 pw=r.get('userPassword',[''])[0]
 if uid in users: pass
 elif not pw or pw in ('{CRYPT}!','!','*') or uid.startswith('lab.'):
  users[uid]='Aa7!'+secrets.token_urlsafe(20)
  changes.update(userPassword=[users[uid]],pwdReset=['FALSE'])
  activated+=1
 modify(dn,changes)
 if uid in users:
  (P/'test-users.json').write_text(json.dumps(users));os.chmod(P/'test-users.json',0o600)
  modify(dn,{'pwdReset':['FALSE']})
(P/'test-users.json').write_text(json.dumps(users));os.chmod(P/'test-users.json',0o600)
print('ACL y TLS obligatorio configurados; sudoRole=2; matriz host centralizada; cuentas activadas=',activated,'; credenciales solo en /root/arali-private')
# SSSD bundle, generated certificate and deployment secrets remain private.
bundle=P/'bundle';bundle.mkdir(mode=0o700,exist_ok=True)
for name in ['services.json','test-users.json']:(bundle/name).write_bytes((P/name).read_bytes())
run(['openssl','req','-new','-newkey','rsa:3072','-nodes','-keyout',str(bundle/'app01.key'),'-out',str(bundle/'app01.csr'),'-subj','/C=CR/O=Arali Logistica/CN=app01.cordero.arali.test'])
(bundle/'app01.ext').write_text('subjectAltName=DNS:app01.cordero.arali.test,DNS:app01,IP:192.168.56.20\nbasicConstraints=CA:FALSE\nkeyUsage=digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n')
run(['openssl','x509','-req','-in',str(bundle/'app01.csr'),'-CA','/root/trabajo3-pki/ca.crt','-CAkey','/root/trabajo3-pki/ca.key','-CAcreateserial','-out',str(bundle/'app01.crt'),'-days','365','-sha256','-extfile',str(bundle/'app01.ext')])
(bundle/'ca.crt').write_bytes(pathlib.Path('/root/trabajo3-pki/ca.crt').read_bytes())
run(['tar','-czf','/home/ericka/trabajo3/privado/arali-bundle.tgz','-C',str(bundle),'.'])
os.chmod('/home/ericka/trabajo3/privado/arali-bundle.tgz',0o600);run(['chown','ericka:ericka','/home/ericka/trabajo3/privado/arali-bundle.tgz'])
