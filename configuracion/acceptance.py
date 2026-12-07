#!/usr/bin/python3
import base64
import json
import os
import pathlib
import re
import secrets
import shlex
import socket
import ssl
import subprocess as sp
import sys
import tempfile
import time
from datetime import datetime

import paramiko
import requests

PRIVATE=pathlib.Path('/root/arali-private')
EVIDENCE=pathlib.Path('/var/log/arali-evidencias')
CERT='/etc/ssl/certs/ca-certificates.crt'
LDAP='ldap://dir01.cordero.arali.test'
HOSTS={'dir01':'192.168.56.10','app01':'192.168.56.20','pc01':'192.168.56.30'}
BASE='dc=cordero,dc=arali,dc=test'
WEB='https://app01.cordero.arali.test'
USERS=json.loads((PRIVATE/'test-users.json').read_text())
RESULTS={}

def result(number, checks):
    ok=all(checks.values())
    RESULTS[str(number)]={'estado':'APROBADA' if ok else 'NO APROBADA','controles':checks}
    print(f'PRUEBA {number:02d} {RESULTS[str(number)]["estado"]}',flush=True)
    for name, passed in checks.items(): print(f'  {"OK" if passed else "FALLO"} {name}',flush=True)

def command(args, data=None):
    return sp.run(args,input=data,text=True,capture_output=True,timeout=30)

def ldap(uid=None, password=None, tls=True, search=False):
    argv=['ldapsearch' if search else 'ldapwhoami','-x','-H',LDAP]+(['-ZZ'] if tls else [])
    with tempfile.NamedTemporaryFile(dir=PRIVATE) as f:
        if uid:
            f.write(password.encode());f.flush()
            argv+=['-D',f'uid={uid},ou=people,{BASE}','-y',f.name]
        if search: argv+=['-LLL','-b',BASE,'(|(objectClass=posixAccount)(objectClass=posixGroup))','uid','cn']
        return command(argv)

def connect(host, uid, password, port=22):
    session=paramiko.SSHClient()
    session.load_host_keys(str(PRIVATE/'arali-known-hosts'))
    session.set_missing_host_key_policy(paramiko.RejectPolicy())
    try:
        session.connect(HOSTS[host],port=port,username=uid,password=password,look_for_keys=False,
            allow_agent=False,timeout=7,auth_timeout=10,banner_timeout=8)
    except Exception:
        session.close()
        raise
    return session

def ssh(host,uid, password=None, command_line='hostname -f; id; date -Is',sudo=False):
    password=password or USERS[uid]
    try:
        with connect(host,uid,password) as client:
            stdin,stdout,stderr=client.exec_command(command_line,timeout=13)
            if sudo:
                stdin.write(password+'\n');stdin.flush()
            data=stdout.read().decode(errors='replace')+stderr.read().decode(errors='replace')
            code=stdout.channel.recv_exit_status()
            return code,data
    except paramiko.AuthenticationException:
        return 77,'autenticación rechazada'
    except (OSError,paramiko.SSHException) as exc:
        return 78,type(exc).__name__

def proxy(uid=None,pw=None,target='https://example.com'):
    cfg=['proxy = "https://app01.cordero.arali.test:3128"','proxy-cacert = "'+CERT+'"']
    if uid: cfg.append('proxy-user = '+json.dumps(uid+':'+(pw or USERS[uid])))
    r=command(['curl','-sS','--max-time','13','--noproxy','','--config','-','-o','/dev/null',
        '-w','%{http_connect} %{http_code}',target], '\n'.join(cfg)+'\n')
    return r.stdout.strip().split()

def session():
    http=requests.Session();http.verify=CERT;http.trust_env=False
    return http

def post(http,path,form,source):
    page=http.get(WEB+source,timeout=8)
    token=re.search(r'name="csrf_token" value="([^"]+)"',page.text)
    if not token: raise RuntimeError(f'CSRF ausente en {source}: HTTP {page.status_code}')
    return http.post(WEB+path,data={'csrf_token':token.group(1),**form},timeout=9,allow_redirects=False)

def login(http,uid,pw):
    return post(http,'/login',{'uid':uid,'password':pw},'/login').status_code

def capture(name, action, peer):
    fname=EVIDENCE/name
    proc=sp.Popen(['tcpdump','-i','enp0s8','-n','-U','-s','0','-w',str(fname),'-Z','root',
        'host','192.168.56.10','and','tcp','port','389'],stdout=sp.DEVNULL,stderr=sp.DEVNULL)
    try:
        time.sleep(.8)
        answer=action()
        time.sleep(.5)
    finally:
        proc.terminate();proc.wait(timeout=5)
    raw=fname.read_bytes()
    frames=command(['tcpdump','-nr',str(fname)]).stdout.splitlines()
    print(f'  {name}: {len(frames)} paquetes; marcador en claro={peer.encode() in raw}',flush=True)
    return answer,len(frames)>0,peer.encode() in raw

def basic():
    a=ldap(search=True);print('  consulta anónima StartTLS: código',a.returncode)
    result(1,{'Sin entradas posixAccount o posixGroup':a.returncode in (0,32) and 'dn:' not in a.stdout})
    uid='lab.finanzas01';dummy='MARCADOR-LAB-NO-ES-UNA-CREDENCIAL'
    a,ap,clear=capture('02-bind-sin-tls.pcap',lambda:ldap(uid,dummy,tls=False),dummy)
    b,bp,opaque=capture('02-bind-starttls.pcap',lambda:ldap(uid,USERS[uid]),USERS[uid])
    print(f'  bind simple código={a.returncode} seguridad TLS={b.returncode}')
    result(2,{'Bind simple rechazado por confidencialidad':a.returncode==13 and ap,
       'Marcador ficticio visible en PCAP sin TLS':clear,'Bind StartTLS válido':b.returncode==0 and bp,
       'Contraseña ausente en los bytes capturados sobre TLS':not opaque})
    uid=os.environ.get('ARALI_FRESH_UID','lab.finanzas02');home=pathlib.Path('/home')/uid
    before=home.exists();local=any(l.startswith(uid+':') for l in pathlib.Path('/etc/passwd').read_text().splitlines())
    code, out=ssh('pc01',uid);print('  salida de la sesión SSH real:',out.strip())
    result(3,{'No existe en /etc/passwd':not local,'Login LDAP real pc01':code==0 and uid in out,
      'Creación inicial de home':not before and home.is_dir()})
    v,ov=ssh('app01','lab.ventas01');f,of=ssh('app01','lab.finanzas01')
    print(f'  lab.ventas01 app01={v} {ov.strip()}; lab.finanzas01 app01={f} {of.strip()}')
    checks={'Ventas rechazada en app01':v==77,'Finanzas admitida en app01':f==0}
    for group, account, expected in [('ti','lab.ti01',(0,0,0)),('finanzas','lab.finanzas01',(77,0,0)),
         ('ventas','lab.ventas01',(77,77,0)),('externos','lab.externos01',(77,77,0))]:
        codes=tuple(ssh(node,account)[0] for node in HOSTS)
        print(f'  matriz {group} dir01/app01/pc01: {codes}')
        checks['Matriz '+group]=codes==expected
    result(4,checks)

def password_sudo():
    target='lab.ti02'; correct=USERS[target]
    before=ldap(target,correct).returncode
    failures=[ldap(target,'VALOR-INVALIDO-CONTROLADO').returncode for _ in range(5)] if not before else []
    locked=ldap(target,correct).returncode
    ssh_codes=[ssh(node,target)[0] for node in HOSTS]
    user='lab.finanzas03'
    with tempfile.NamedTemporaryFile(dir=PRIVATE) as current, tempfile.NamedTemporaryFile(dir=PRIVATE) as weak:
        current.write(USERS[user].encode());current.flush();weak.write(b'x');weak.flush()
        mod=command(['ldappasswd','-x','-ZZ','-H',LDAP,'-D',f'uid={user},ou=people,{BASE}',
            '-y',current.name,'-t',current.name,'-T',weak.name,f'uid={user},ou=people,{BASE}'])
    diagnostic=(mod.stdout+mod.stderr).strip()
    print(f'  bind inicial={before}; cinco intentos={failures}; bind válido posterior={locked}; SSH {ssh_codes}; cambio débil código={mod.returncode} {diagnostic}')
    result(5,{'Cinco fallos tras un bind exitoso':before==0 and len(failures)==5 and all(failures),
        'Credencial correcta bloqueada en las tres VM':locked==49 and ssh_codes==[77,77,77],
        'Cambio débil rechazado':mod.returncode!=0 and ('constraint' in diagnostic.lower() or 'too short' in diagnostic.lower() or 'quality' in diagnostic.lower() or 'too young' in diagnostic.lower())})
    groups=[('diego.araya','dir01','(ALL : ALL) ALL'),('elena.quesada','app01','/usr/bin/systemctl restart sssd'),
       ('lab.ventas01','pc01','not allowed')]
    checks={}
    for uid,node,expected in groups:
        code, output=ssh(node,uid,command_line='sudo -S -p "" -l',sudo=True)
        print(f'  sudo -l {uid}@{node} código={code}\n{output.strip()}')
        checks[uid]=expected.lower() in output.lower() or (uid.startswith('lab.ventas') and code==1 and 'sudo' in output)
    result(6,checks)

def network():
    checks={}
    for uid, target, exp in [(None,'https://example.com','407'),('lab.ventas01','https://www.youtube.com','403'),
             ('lab.ti01','https://www.youtube.com','200'),('lab.externos01','https://example.com','403')]:
        code=proxy(uid,target=target)
        print(f'  Proxy usuario={uid} destino={target} CONNECT/HTTP={code}')
        checks[f'{uid} {target}']=bool(code and code[0]==exp)
    direct=command(['curl','--noproxy','*','-sS','--max-time','7','https://example.com'])
    print('  curl directo IPv4/IPv6 código=',direct.returncode)
    checks['Acceso directo rechazado']=direct.returncode in (7,28)
    result(7,checks)

def sftp_access(uid,pw, path):
    try:
        with connect('app01',uid,pw,2222) as c, c.open_sftp() as f:
            f.listdir(path)
            try:
                path=path+'/evidencia-sftp-'+uid+'.txt'
                with f.open(path,'w') as out: out.write('Prueba real de permisos SFTP\n')
                f.remove(path)
                return 'rw'
            except PermissionError: return 'r'
    except PermissionError: return 'deny'
    except (paramiko.SSHException,OSError) as exc: return type(exc).__name__

def sftp_matrix():
    for uid,expected in [('lab.ventas01',('rw','deny','deny','rw')),
        ('maria.castillo',('r','rw','deny','rw')),('lab.ti01',('deny','deny','rw','rw')),
        ('pablo.jimenez',('deny','r','deny','deny'))]:
        if uid not in USERS:
            print(f'  SFTP {uid}: requiere credencial de prueba existente');continue
        actual=tuple(sftp_access(uid,USERS[uid],'/'+folder) for folder in ('ventas','finanzas','ti','publico'))
        print(f'  SFTP {uid} ventas/finanzas/ti/publico: {actual} coincide={actual==expected}')

def verify_matrix():
    expected=[('lab.ti01',(0,0,0)),('lab.finanzas01',(77,0,0)),
              ('lab.ventas01',(77,77,0)),('lab.externos01',(77,77,0))]
    checks={}
    for uid, want in expected:
        actual=tuple(ssh(node,uid)[0] for node in HOSTS)
        print(f'  matriz dir01/app01/pc01 {uid}: {actual}')
        checks[uid]=actual==want
    result(4,checks)

def app_login_matrix():
    v, _=ssh('app01','lab.ventas01')
    f, detail=ssh('app01','lab.finanzas01')
    print(f'  app01 Ventas={v}, Finanzas={f}\n{detail.strip()}')
    result(4,{'Ventas denegada en app01':v==77,'Finanzas entra a app01':f==0})

def panel():
    admin='lab.ti01'
    a=session(); a_status=login(a,admin,USERS[admin]);print('  Panel login TI HTTP',a_status)
    uid='lab.evid'+secrets.token_hex(3)
    start='Aa7!'+secrets.token_urlsafe(24)
    changed='Bb8!'+secrets.token_urlsafe(24)
    created=post(a,'/users/create',dict(uid=uid,given_name='Prueba',surname='Aceptación',
        group='ventas',initial_password=start),'/users')
    body=a.get(WEB+'/users',timeout=8).text
    listed=uid in body
    print(f'  Alta {uid}: HTTP {created.status_code}; listado central={listed}')
    if not listed:
        alerts=re.findall(r'<[^>]*class="[^"]*(?:flash|notice)[^"]*"[^>]*>([^<]*)<',body)
        print('  Aviso del panel:',alerts)
    u=session(); u_status=login(u,uid,start)
    if u_status==302:
        weak=post(u,'/password',dict(current_password=start,new_password='x',confirm_password='x'),'/')
        print(f'  Cambio inicial débil en panel HTTP={weak.status_code}')
    change=post(u,'/password',dict(current_password=start,new_password=changed,confirm_password=changed),'/') if u_status==302 else None
    if not change or change.status_code!=302: changed=start
    pc, detail=ssh('pc01',uid,changed,command_line='hostname -f; id; date -Is; touch ~/evidencia-baja.txt')
    print(f'  Acceso al panel del alta={u_status}; cambio inicial={getattr(change,"status_code",None)}; pc01={pc}; {detail.strip()}')
    result(8,{'Alta realizada en el panel':listed and created.status_code==302,'Login central nuevo en pc01':pc==0})
    if not listed: return
    before_dir=(sftp_access(uid,changed,'/ventas'), sftp_access(uid,changed,'/finanzas'))
    before_ssh=ssh('app01',uid,changed)[0]
    before_proxy=proxy(uid,changed)
    change=post(a,f'/users/{uid}/group',{'group':'finanzas'},'/users')
    time.sleep(7)
    after_dir=(sftp_access(uid,changed,'/ventas'),sftp_access(uid,changed,'/finanzas'))
    after_ssh=ssh('app01',uid,changed)[0]
    after_proxy=proxy(uid,changed)
    print(f'  Grupo actualizado HTTP={change.status_code}; carpeta ventas/finanzas {before_dir} -> {after_dir}; SSH {before_ssh}->{after_ssh}; navegación CONNECT/HTTP {before_proxy}->{after_proxy}')
    result(9,{'Carpetas cambian de Ventas a Finanzas':before_dir==('rw','deny') and after_dir==('deny','rw'),
       'Login app01 cambia de denegado a permitido':before_ssh==77 and after_ssh==0,
       'Proxy usa grupo Finanzas tras el cambio':bool(after_proxy and after_proxy[0]=='200')})
    block=post(a,f'/users/{uid}/status',{'action':'block'},'/users')
    time.sleep(6)
    statuses=[ssh(host,uid,changed)[0] for host in HOSTS]
    panel_code=login(session(),uid,changed)
    reject=proxy(uid,changed)
    remains=(pathlib.Path('/home')/uid/'evidencia-baja.txt').is_file()
    print(f'  Baja HTTP={block.status_code}; SSH={statuses}; panel={panel_code}; proxy={reject}; archivo={remains}')
    result(10,{'Baja por panel':block.status_code==302,'Tres accesos SSH denegados':statuses==[77,77,77],
       'Panel denegado':panel_code==401,'Proxy denegado':bool(reject and reject[0] in ('403','407')),
       'Archivo de usuario conservado':remains})

if __name__=='__main__':
    print(f'EQUIPO={socket.getfqdn()} USUARIO=root FECHA={datetime.now().astimezone().isoformat(timespec="seconds")}',flush=True)
    for run in (basic,password_sudo,network,panel,verify_matrix,sftp_matrix,app_login_matrix):
        if len(sys.argv)>1 and run.__name__ not in sys.argv[1:]: continue
        try: run()
        except Exception as e: print(f'{run.__name__}: ejecución interrumpida: {type(e).__name__}: {e}',flush=True)
    old_file=EVIDENCE/'resultados.json'
    existing=json.loads(old_file.read_text()) if len(sys.argv)>1 and old_file.exists() else {}
    old_file.write_text(json.dumps({**existing,**RESULTS},ensure_ascii=False,indent=2)+'\n')
