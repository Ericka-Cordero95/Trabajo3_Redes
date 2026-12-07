set -e
printf 'EQUIPO=%s USUARIO=%s FECHA=%s\n' "$(hostname -f)" "$(id -un)" "$(date -Is)"
python3 - <<'PY'
import json, pathlib, subprocess, tempfile
p=pathlib.Path('/root/arali-private')
with tempfile.NamedTemporaryFile(dir=p) as f:
 f.write(json.loads((p/'test-users.json').read_text())['lab.ti02'].encode()); f.flush()
 r=subprocess.run(['ldapwhoami','-x','-ZZ','-H','ldap://dir01.cordero.arali.test','-D','uid=lab.ti02,ou=people,dc=cordero,dc=arali,dc=test','-y',f.name],capture_output=True,text=True,timeout=15)
 print(f'Bind correcto después de más de 900 s sin desbloqueo manual: código={r.returncode}. {r.stdout.strip()}')
 raise SystemExit(r.returncode)
PY
