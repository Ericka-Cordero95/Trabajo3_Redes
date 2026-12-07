"""Aralí: autenticación y administración LDAP con TLS obligatorio."""
import hashlib, hmac, json, logging, os, re, secrets, ssl, threading
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from ldap3 import BASE, SUBTREE, MODIFY_ADD, MODIFY_DELETE, MODIFY_REPLACE, Connection, Server, Tls
from ldap3.core.exceptions import LDAPException

BASE_DN = os.getenv('LDAP_BASE', 'dc=cordero,dc=arali,dc=test')
PEOPLE, GROUP_BASE = 'ou=people,' + BASE_DN, 'ou=groups,' + BASE_DN
GROUPS = {'ventas': 20000, 'finanzas': 20001, 'ti': 20002, 'externos': 20003}
HOSTS = {'ventas':['pc01'], 'finanzas':['app01','pc01'], 'ti':['dir01','app01','pc01'], 'externos':['pc01']}
UID_RE = re.compile(r'[a-z][a-z0-9._-]{2,31}\Z')
ATTRS = ['uid','cn','uidNumber','gidNumber','loginShell','description',
         'pwdAccountLockedTime','pwdChangedTime','pwdReset']
CREATE_LOCK = threading.RLock()

class DirectoryError(Exception):
    """Mensajes públicos sin secretos ni diagnósticos LDAP con datos del usuario."""

def valid_uid(uid):
    return bool(UID_RE.fullmatch(uid or ''))

def user_dn(uid):
    if not valid_uid(uid):
        raise DirectoryError('Usuario inválido: usá 3–32 letras minúsculas, números, punto, guion o guion bajo.')
    return f'uid={uid},{PEOPLE}'

@contextmanager
def ldap_connection(dn=None, password=None):
    if dn is None:
        dn, password = os.environ['LDAP_BIND_DN'], os.environ['LDAP_BIND_PASSWORD']
    if not password:  # Evita un bind anónimo con contraseña vacía.
        raise DirectoryError('Credenciales incorrectas.')
    server = Server(os.getenv('LDAP_HOST','dir01.cordero.arali.test'), port=389,
        connect_timeout=6, get_info=None,
        tls=Tls(validate=ssl.CERT_REQUIRED, version=ssl.PROTOCOL_TLS_CLIENT,
                ca_certs_file=os.getenv('LDAP_CA','/etc/ssl/certs/ca-certificates.crt')))
    c = Connection(server, user=dn, password=password, receive_timeout=10,
                   raise_exceptions=False, auto_referrals=False)
    try:
        c.open()
        if not c.start_tls():
            raise DirectoryError('No se pudo establecer TLS con el directorio.')
        if not c.bind():
            raise DirectoryError('Credenciales incorrectas o cuenta bloqueada.')
        yield c
    except LDAPException as exc:
        raise DirectoryError('El directorio no está disponible o rechazó la operación.') from exc
    finally:
        c.unbind()

def first(entry, attr, default=''):
    values = entry.get(attr, [])
    return values[0] if values else default

def get_user(c, uid):
    if not c.search(user_dn(uid),'(objectClass=posixAccount)',BASE,attributes=ATTRS) or len(c.entries)!=1:
        raise DirectoryError('No se encontró la cuenta.')
    return c.entries[0].entry_attributes_as_dict

def public_user(entry):
    gid = int(first(entry,'gidNumber',-1))
    locked_at = str(first(entry,'pwdAccountLockedTime'))
    locked = bool(locked_at)
    # Automatic ppolicy locks last 900 s. A pre-bind check must not make them permanent.
    if locked_at and locked_at != '000001010000Z':
        try:
            lock_time=datetime.strptime(locked_at.split('.')[0].rstrip('Z'),'%Y%m%d%H%M%S').replace(tzinfo=timezone.utc)
            locked=datetime.now(timezone.utc)<lock_time+timedelta(seconds=900)
        except ValueError:
            locked=True
    disabled = first(entry,'loginShell') != '/bin/bash' or 'estado=baja' in entry.get('description',[])
    return dict(uid=str(first(entry,'uid')), name=str(first(entry,'cn')),
        uid_number=int(first(entry,'uidNumber',-1)),
        group=next((k for k,v in GROUPS.items() if v==gid),'desconocido'),
        state='baja' if disabled else ('bloqueada' if locked else 'activa'),
        reset=str(first(entry,'pwdReset',False)).upper()=='TRUE',
        version=str(first(entry,'pwdChangedTime')))

def change(c,dn,changes):
    if not c.modify(dn,changes):
        logging.warning('LDAP_OPERATION_FAILED result=%s',c.result.get('result'))
        raise DirectoryError('El directorio rechazó la operación. Revisá la política y los permisos.')

def replace_groups(c,uid,group):
    grants={group,*(f'arali-login-{node}' for node in HOSTS[group])}
    for candidate in (*GROUPS,'arali-login-dir01','arali-login-app01','arali-login-pc01'):
        dn = f'cn={candidate},{GROUP_BASE}'
        c.search(dn,'(objectClass=posixGroup)',BASE,attributes=['memberUid'])
        if len(c.entries)!=1:
            raise DirectoryError('No se encontró uno de los grupos del directorio.')
        members=c.entries[0].entry_attributes_as_dict.get('memberUid',[])
        if candidate in grants and uid not in members:
            change(c,dn,{'memberUid':[(MODIFY_ADD,[uid])]})
        elif candidate not in grants and uid in members:
            change(c,dn,{'memberUid':[(MODIFY_DELETE,[uid])]})

def create_user(c,uid,given_name,surname,group,password):
    if group not in GROUPS or not given_name.strip() or not surname.strip() or not password:
        raise DirectoryError('Indicá nombre, apellido, contraseña y un grupo válido.')
    if len(given_name)>80 or len(surname)>80 or len(password)>1024:
        raise DirectoryError('Los datos de la cuenta no son válidos.')
    dn=user_dn(uid)
    with CREATE_LOCK:
        c.search(PEOPLE,'(objectClass=posixAccount)',SUBTREE,attributes=['uidNumber'])
        number=max([20000]+[int(e.uidNumber.value) for e in c.entries])+1
        if number>59999:
            raise DirectoryError('Se agotó el rango de identificadores.')
        attrs=dict(uid=uid,cn=f'{given_name.strip()} {surname.strip()}',givenName=given_name.strip(),
            sn=surname.strip(),uidNumber=number,gidNumber=GROUPS[group],homeDirectory='/home/'+uid,
            loginShell='/usr/sbin/nologin',description='estado=provisionando',userPassword=password,
            host=HOSTS[group],pwdPolicySubentry=f'cn={"ti" if group=="ti" else "general"},ou=policies,{BASE_DN}')
        if not c.add(dn,['inetOrgPerson','posixAccount','extensibleObject'],attrs):
            logging.warning('LDAP_ADD_FAILED result=%s',c.result.get('result'))
            raise DirectoryError('No se pudo crear la cuenta; verificá que el usuario no exista.')
        replace_groups(c,uid,group)
        change(c,dn,{'loginShell':[(MODIFY_REPLACE,['/bin/bash'])],
                     'pwdReset':[(MODIFY_REPLACE,['TRUE'])],
                     'description':[(MODIFY_REPLACE,['estado=alta'])]})
        return number

def create_app():
    app=Flask(__name__)
    secret=os.environ.get('FLASK_SECRET_KEY','')
    if len(secret)<32:
        raise RuntimeError('FLASK_SECRET_KEY requiere al menos 32 caracteres aleatorios.')
    app.config.update(SECRET_KEY=secret,SESSION_COOKIE_NAME='arali_session',SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Strict',
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=10),SESSION_REFRESH_EACH_REQUEST=False,
        MAX_CONTENT_LENGTH=16384)

    def audit(action,target='',outcome='ok',**fields):
        event=dict(time=datetime.now(timezone.utc).isoformat(),actor=session.get('uid','anonymous'),
            action=action,target=target,outcome=outcome,request_id=g.request_id,**fields)
        payload=json.dumps(event,ensure_ascii=False,sort_keys=True,separators=(',',':'))
        event['hmac_sha256']=hmac.new(secret.encode(),payload.encode(),hashlib.sha256).hexdigest()
        logging.warning('ARALI_AUDIT %s',json.dumps(event,ensure_ascii=False,sort_keys=True))

    def csrf_token():
        if 'csrf' not in session: session['csrf']=secrets.token_urlsafe(32)
        return session['csrf']
    app.jinja_env.globals.update(csrf_token=csrf_token,groups=GROUPS)

    @app.before_request
    def security():
        g.request_id=secrets.token_hex(8)
        g.user=None
        if request.method=='POST':
            actual=request.headers.get('X-CSRF-Token') or request.form.get('csrf_token','')
            expected=session.get('csrf','')
            if not expected or not hmac.compare_digest(expected,actual):
                audit('csrf',outcome='denied'); abort(400)
        if session.get('uid'):
            try:
                with ldap_connection() as c: current=public_user(get_user(c,session['uid']))
                if current['state']!='activa' or current['version']!=session.get('version'):
                    session.clear()
                else: g.user=current
            except DirectoryError:
                session.clear()
                if request.endpoint not in ('login','static'): abort(503)

    @app.after_request
    def headers(response):
        response.headers.update({'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',
            'X-Frame-Options':'DENY','Referrer-Policy':'same-origin','X-Request-ID':g.request_id,
            'Content-Security-Policy':"default-src 'self'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"})
        return response

    def authenticated(ti=False):
        def decorator(fn):
            @wraps(fn)
            def wrapped(*args,**kwargs):
                if not g.user: return redirect(url_for('login'))
                if ti and (g.user['group']!='ti' or g.user['reset']):
                    audit('authorization',outcome='denied'); abort(403)
                return fn(*args,**kwargs)
            return wrapped
        return decorator

    @app.route('/login',methods=['GET','POST'])
    def login():
        if request.method=='POST':
            uid=request.form.get('uid','').strip().lower()
            try:
                with ldap_connection() as c: current=public_user(get_user(c,uid))
                if current['state']!='activa': raise DirectoryError('Cuenta inactiva.')
                with ldap_connection(user_dn(uid),request.form.get('password','')): pass
                session.clear()
                session.update(uid=uid,version=current['version'],csrf=secrets.token_urlsafe(32))
                session.permanent=True
                audit('login',target=uid)
                return redirect(url_for('index'))
            except DirectoryError:
                audit('login',target=uid if valid_uid(uid) else 'invalid',outcome='denied')
                flash('No se pudo ingresar. Revisá las credenciales y el estado de la cuenta.','error')
                return render_template('login.html'),401
        return render_template('login.html')

    @app.get('/')
    @authenticated()
    def index(): return render_template('index.html',user=g.user)

    @app.post('/logout')
    def logout():
        audit('logout'); session.clear()
        return redirect(url_for('login'))

    @app.post('/password')
    @authenticated()
    def password():
        old,new=request.form.get('current_password',''),request.form.get('new_password','')
        try:
            if not new or new!=request.form.get('confirm_password','') or len(new)>1024:
                raise DirectoryError('La nueva contraseña y su confirmación deben coincidir.')
            with ldap_connection(user_dn(g.user['uid']),old) as c:
                if not c.extend.standard.modify_password(user_dn(g.user['uid']),old,new):
                    raise DirectoryError('La política central rechazó el cambio: revisá longitud, composición, historial y edad mínima.')
            audit('password_change',target=g.user['uid']); session.clear()
            flash('Contraseña cambiada. Ingresá nuevamente.','success')
            return redirect(url_for('login'))
        except DirectoryError as exc:
            audit('password_change',target=g.user['uid'],outcome='denied'); flash(str(exc),'error')
            return render_template('index.html',user=g.user),400

    @app.get('/users')
    @authenticated(ti=True)
    def users():
        with ldap_connection() as c:
            if not c.search(PEOPLE,'(objectClass=posixAccount)',SUBTREE,attributes=ATTRS):
                raise DirectoryError('No se pudieron consultar las cuentas.')
            entries=sorted([public_user(e.entry_attributes_as_dict) for e in c.entries],key=lambda e:e['uid'])
        return render_template('users.html',user=g.user,users=entries)

    @app.post('/users/create')
    @authenticated(ti=True)
    def add_user():
        uid=request.form.get('uid','').strip().lower()
        try:
            with ldap_connection() as c:
                number=create_user(c,uid,request.form.get('given_name',''),request.form.get('surname',''),
                    request.form.get('group',''),request.form.get('initial_password',''))
            audit('create',target=uid,uid_number=number)
            flash('Cuenta creada. Debe cambiar la contraseña inicial según la política central.','success')
        except DirectoryError as exc:
            audit('create',target=uid if valid_uid(uid) else 'invalid',outcome='denied'); flash(str(exc),'error')
        return redirect(url_for('users'))

    @app.post('/users/<uid>/group')
    @authenticated(ti=True)
    def assign_group(uid):
        group=request.form.get('group','')
        if group not in GROUPS or uid==g.user['uid']: abort(400)
        with ldap_connection() as c:
            current=public_user(get_user(c,uid))
            if current['state']!='activa': raise DirectoryError('Desbloqueá primero la cuenta.')
            change(c,user_dn(uid),{'loginShell':[(MODIFY_REPLACE,['/usr/sbin/nologin'])],
                                  'description':[(MODIFY_REPLACE,['estado=transicion'])]})
            replace_groups(c,uid,group)
            change(c,user_dn(uid),{'gidNumber':[(MODIFY_REPLACE,[GROUPS[group]])],
                'host':[(MODIFY_REPLACE,HOSTS[group])],
                'pwdPolicySubentry':[(MODIFY_REPLACE,[f'cn={"ti" if group=="ti" else "general"},ou=policies,{BASE_DN}'])],
                'loginShell':[(MODIFY_REPLACE,['/bin/bash'])],'description':[(MODIFY_REPLACE,['estado=alta'])]})
        audit('group_change',target=uid,old_group=current['group'],new_group=group)
        flash('Grupo actualizado. Las sesiones nuevas usarán los permisos nuevos.','success')
        return redirect(url_for('users'))

    @app.post('/users/<uid>/status')
    @authenticated(ti=True)
    def account_status(uid):
        action=request.form.get('action','')
        if uid==g.user['uid'] or action not in ('block','unblock'): abort(400)
        with ldap_connection() as c:
            get_user(c,uid)
            if action=='block':
                changes={'pwdAccountLockedTime':[(MODIFY_REPLACE,['000001010000Z'])],
                    'loginShell':[(MODIFY_REPLACE,['/usr/sbin/nologin'])],'description':[(MODIFY_REPLACE,['estado=baja'])]}
            else:
                changes={'pwdAccountLockedTime':[(MODIFY_REPLACE,[])],
                    'loginShell':[(MODIFY_REPLACE,['/bin/bash'])],'description':[(MODIFY_REPLACE,['estado=alta'])]}
            change(c,user_dn(uid),changes)
        audit(action,target=uid)
        flash('Estado actualizado. La cuenta y sus archivos se conservan.','success')
        return redirect(url_for('users'))

    @app.errorhandler(DirectoryError)
    def directory_error(exc):
        audit('directory_operation',outcome='failed')
        return render_template('error.html',message=str(exc)),503

    @app.errorhandler(403)
    @app.errorhandler(400)
    @app.errorhandler(503)
    def http_error(exc):
        return render_template('error.html',message='No se pudo autorizar o completar la solicitud.'),exc.code
    return app

app=create_app()
