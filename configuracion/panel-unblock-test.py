#!/usr/bin/python3
import secrets,socket
from datetime import datetime
import acceptance as a

print(f'EQUIPO={socket.getfqdn()} USUARIO=root FECHA={datetime.now().astimezone().isoformat(timespec="seconds")}')
admin=a.session()
uid='lab.desbloq'+secrets.token_hex(3)
first='Aa7!'+secrets.token_urlsafe(24)
new='Bb8!'+secrets.token_urlsafe(24)
assert a.login(admin,'lab.ti01',a.USERS['lab.ti01'])==302
assert a.post(admin,'/users/create',dict(uid=uid,given_name='Prueba',surname='Desbloqueo',group='externos',initial_password=first),'/users').status_code==302
try:
    user=a.session()
    assert a.login(user,uid,first)==302
    assert a.post(user,'/password',dict(current_password=first,new_password=new,confirm_password=new),'/').status_code==302
    assert a.post(admin,f'/users/{uid}/status',dict(action='block'),'/users').status_code==302
    denied=a.login(a.session(),uid,new)
    assert a.post(admin,f'/users/{uid}/status',dict(action='unblock'),'/users').status_code==302
    allowed=a.login(a.session(),uid,new)
    print(f'Usuario={uid} HTTP tras bloquear={denied}; HTTP tras desbloquear={allowed}')
    assert (denied,allowed)==(401,302)
finally:
    a.post(admin,f'/users/{uid}/status',dict(action='block'),'/users')
