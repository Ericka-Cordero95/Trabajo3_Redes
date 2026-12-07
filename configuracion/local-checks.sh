set -e
python3 - <<'PY'
import json, pathlib, socket, subprocess, tempfile
from datetime import datetime
p=pathlib.Path('/root/arali-private'); users=json.loads((p/'test-users.json').read_text())
node=socket.gethostname().split('.')[0]
print(f'EQUIPO={socket.getfqdn()} USUARIO=root FECHA={datetime.now().astimezone().isoformat(timespec="seconds")}')
def run(c,uid):
 r=subprocess.run(c,input=users[uid]+'\n',text=True,capture_output=True,timeout=18)
 print(uid,'código',r.returncode,(r.stdout+r.stderr).strip())
 print()
run(['pamtester','sshd','lab.ti02','authenticate'], 'lab.ti02')
uid={'dir01':'diego.araya','app01':'elena.quesada','pc01':'lab.ventas01'}[node]
run(['runuser','-u',uid,'--','sudo','-S','-p','','-l'], uid)
if node=='app01':
 run(['pamtester','sshd','lab.finanzas01','authenticate','acct_mgmt'], 'lab.finanzas01')
if node=='pc01':
 uid='lab.finanzas03'
 with tempfile.NamedTemporaryFile(dir=p) as old, tempfile.NamedTemporaryFile(dir=p) as new:
  old.write(users[uid].encode()); old.flush(); new.write(b'x'); new.flush()
  r=subprocess.run(['ldappasswd','-x','-ZZ','-e','ppolicy','-H','ldap://dir01.cordero.arali.test','-D',f'uid={uid},ou=people,dc=cordero,dc=arali,dc=test','-y',old.name,'-t',old.name,'-T',new.name],capture_output=True,text=True,timeout=15)
  print('Cambio débil por exop:',r.returncode,(r.stdout+r.stderr).strip())
PY
