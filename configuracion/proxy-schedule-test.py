#!/usr/bin/python3
"""Aísla el reloj del proceso Squid para verificar el ACL de horario sin cambiar la VM."""
import os, re, secrets, socket, subprocess, tempfile, time
from pathlib import Path
from datetime import datetime
import acceptance as a

print(f'EQUIPO={socket.getfqdn()} USUARIO=root FECHA={datetime.now().astimezone().isoformat(timespec="seconds")}')
print('Control horario: Squid temporal en UTC; reloj y zona del Squid de producción intactos.')
cfg=Path('/etc/squid/squid.conf').read_text()
cfg=cfg.replace('192.168.56.20:3128','192.168.56.20:33128').replace('/var/log/squid/access.log','/var/log/squid/arali-schedule-access.log').replace('/var/log/squid/cache.log','/var/log/squid/arali-schedule-cache.log')
cfg='pid_filename /run/squid-arali-schedule.pid\n'+cfg+'\npinger_enable off\n'
client=a.session(); uid='lab.hora'+secrets.token_hex(3); secret='Aa5!'+secrets.token_urlsafe(24); changed='Bb6!'+secrets.token_urlsafe(24)
def proxy():
    params=['proxy = "https://app01.cordero.arali.test:33128"',f'proxy-cacert = "{a.CERT}"','proxy-user = '+a.json.dumps(uid+':'+changed)]
    r=a.command(['curl','-sS','--max-time','15','--noproxy','','--config','-','-o','/dev/null','-w','%{http_connect} %{http_code}','https://example.com'], '\n'.join(params)+'\n')
    return r.stdout.strip()

with tempfile.NamedTemporaryFile(mode='w',dir='/etc/squid',suffix='.conf') as config:
    config.write(cfg);config.flush()
    out=open('/var/log/squid/arali-schedule-process.log','ab')
    squid=subprocess.Popen(['/usr/sbin/squid','-N','-f',config.name],stdout=out,stderr=out,env={**os.environ,'TZ':'UTC'})
    try:
        for _ in range(20):
            try:
                with socket.create_connection(('192.168.56.20',33128),timeout=.5): break
            except OSError:
                if squid.poll() is not None: raise RuntimeError('Squid temporal no inició')
                time.sleep(.5)
        print('Hora observada por el proceso aislado:',a.command(['date','-u','-Is']).stdout.strip())
        if a.login(client,'lab.ti01',a.USERS['lab.ti01'])!=302: raise RuntimeError('TI no autenticó')
        a.post(client,'/users/create',dict(uid=uid,given_name='Control',surname='Horario',group='ventas',initial_password=secret),'/users')
        person=a.session()
        if a.login(person,uid,secret)!=302:raise RuntimeError('usuario de control no autenticó')
        change=a.post(person,'/password',dict(current_password=secret,new_password=changed,confirm_password=changed),'/')
        if change.status_code!=302:raise RuntimeError('No se realizó el cambio inicial')
        before=proxy()
        a.post(client,f'/users/{uid}/group',dict(group='finanzas'),'/users')
        after=proxy()
        print(f'Usuario={uid} destino=https://example.com, CONNECT/HTTP Ventas={before}, Finanzas={after}')
        if not before.startswith('403 ') or not after.startswith('200 '): raise RuntimeError('La regla no produjo el par esperado')
        print('APROBADO: la misma cuenta obtiene 403 como Ventas y 200 como Finanzas fuera de horario.')
    finally:
        try: a.post(client,f'/users/{uid}/status',dict(action='block'),'/users')
        except Exception: pass
        squid.terminate(); squid.wait(timeout=15);out.close()
