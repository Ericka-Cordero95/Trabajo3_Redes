# Panel del directorio — R10

Aplicación Flask y ldap3. Se publica en `https://app01.cordero.arali.test/` mediante nginx; Gunicorn escucha únicamente en `127.0.0.1:8000`. El enlace al directorio utiliza StartTLS con validación de nombre y CA. Este archivo describe la implementación: los resultados reales de instalación y pruebas deben consultarse en las evidencias del trabajo.

## Instalación en app01

1. Instalar `python3-flask`, `python3-ldap3`, `gunicorn` y `nginx` desde Ubuntu. `requirements.txt` permite una alternativa con entorno virtual; si se usa, ajustar `ExecStart` a su Gunicorn.
2. Crear el usuario de sistema `arali-panel`, sin shell de acceso, y copiar `app.py`, `templates/` y `static/` a `/opt/arali-panel`, propiedad de `root:root`.
3. Copiar `panel.env.example` a `/etc/arali/panel.env`, propiedad de root y modo `0600`. Generar una contraseña aleatoria para `cn=panel` y una clave de sesión independiente de al menos 32 caracteres. `EnvironmentFile` es leído por systemd antes de bajar privilegios.
4. Importar la CA del laboratorio en `/usr/local/share/ca-certificates/` y ejecutar `update-ca-certificates`. Verificar que dir01 resuelva a `192.168.56.10`.
5. Emitir un certificado para `app01.cordero.arali.test` con SAN, instalarlo junto con su clave privada en las rutas de `nginx.conf` y proteger la clave con modo `0600`.
6. Instalar `arali-panel.service` y la configuración nginx. Ejecutar `nginx -t`, `systemctl daemon-reload` y habilitar ambos servicios. El firewall permite 443 desde pc01 y la administración designada.

No se coloca una contraseña en la línea de comandos, el historial, el repositorio ni una captura.

## Permisos del servicio LDAP

DN: `cn=panel,ou=services,dc=cordero,dc=arali,dc=test`. No utiliza `cn=admin` y no tiene acceso a `cn=config`, sudo, políticas ni secretos de servicios.

Las ACL deben conceder:

| Ámbito | Permiso necesario |
|---|---|
| `ou=people` | Añadir hijos; lectura de identidad, departamento, host, shell y estado. |
| Entradas posixAccount en people | Añadir/modificar únicamente `objectClass`, `uid`, `cn`, `givenName`, `sn`, `uidNumber`, `gidNumber`, `homeDirectory`, `loginShell`, `description`, `host`, `pwdPolicySubentry` y `pwdAccountLockedTime`. |
| `userPassword` dentro de people | Escritura sin lectura (`=w`) para provisión inicial; el cambio propio utiliza bind del usuario y LDAP Password Modify, con la política del servidor. |
| Estado operacional | Leer `pwdChangedTime`, `pwdReset` y `pwdAccountLockedTime`; no leer `pwdHistory` ni hashes. |
| Cuatro posixGroup de negocio | Leer `cn`, `gidNumber`, `memberUid`; modificar solo `memberUid`. |

Los permisos de creación deben incluir `entry`/`children` necesarios según OpenLDAP. Las reglas se prueban con operaciones permitidas y negativas. El permiso de provisión permite establecer claves en la OU de personas, por lo que la cuenta requiere protección fuerte y auditoría. La interfaz no expone un restablecimiento arbitrario de contraseñas.

## Funcionamiento

- Login con cuenta LDAP y contraseña. La contraseña solo vive durante esa solicitud; no se almacena en cookies ni registros.
- Una sesión dura diez minutos; cookie Secure, HttpOnly y SameSite=Strict. Todas las escrituras requieren CSRF.
- En cada solicitud se consulta otra vez el estado y el grupo del actor. Una baja o cambio de contraseña invalida la sesión; retirar TI quita inmediatamente el acceso administrativo.
- Cualquier cuenta activa cambia su propia contraseña con su credencial actual mediante RFC 3062. LDAP decide longitud, composición, edad mínima, historial y bloqueo.
- TI lista cuentas y estado, crea usuarios y asigna departamento, bloquea/desbloquea. No puede darse de baja ni cambiar su propio grupo desde el panel.
- Las altas usan un UID nuevo entre 20001 y 59999 y comienzan con `nologin`. Solo se activan después de establecer contraseña y membresía. Un fallo intermedio conserva la identidad inactiva para revisión.
- Un cambio de grupo suspende temporalmente `loginShell`, actualiza `memberUid`, `gidNumber`, política de contraseña y `host`, y reactiva al terminar. Un fallo deja la cuenta inactiva para evitar acceso parcial.
- `host` guarda la matriz central: TI tres equipos; Finanzas app01/pc01; Ventas y Externos pc01. Se añade `extensibleObject` para ese atributo.
- Baja: `pwdAccountLockedTime=000001010000Z`, `loginShell=/usr/sbin/nologin` y `description=estado=baja`. No borra identidad ni archivos.
- La lista distingue baja, bloqueo temporal y activa. El bloqueo temporal sigue los 900 segundos de la política del laboratorio.
- Un único proceso Gunicorn serializa altas para asignar UID. Si se incorporan otros creadores concurrentes, debe imponerse unicidad en LDAP.

## Rutas para las pruebas reales

GET `/login` entrega el CSRF inicial. POST de formulario `/login` recibe `uid`, `password`, `csrf_token`. Después del login cambia el token: leerlo del siguiente GET. Los clientes de prueba deben conservar cookie y validar la CA del servidor HTTPS.

| Operación | Ruta y campos POST |
|---|---|
| Cambio propio | `/password`: `current_password`, `new_password`, `confirm_password`, `csrf_token` |
| Alta P08 | `/users/create`: `uid`, `given_name`, `surname`, `group`, `initial_password`, `csrf_token` |
| Cambio P09 | `/users/<uid>/group`: `group`, `csrf_token` |
| Baja P10 | `/users/<uid>/status`: `action=block`, `csrf_token` |
| Desbloqueo | Misma ruta con `action=unblock` |

P08: crear en el panel, cambiar clave inicial si `pwdReset` lo requiere y autenticar en pc01 sin editarlo. P09: cambiar Ventas a Finanzas, abrir sesiones nuevas y probar SFTP, app01 y proxy. P10: bloquear desde el panel, comprobar rechazo en los tres equipos, panel y proxy y verificar que los archivos sigan presentes. Deben usarse cuentas de laboratorio y no fotografiar campos de contraseña.

## Auditoría y verificaciones

`journalctl -u arali-panel` contiene eventos `ARALI_AUDIT` con fecha UTC, actor, operación, objetivo, resultado y un HMAC SHA-256. Los logs de nginx completan la IP origen. No se registran contraseñas, cookies, cuerpo POST, hashes LDAP ni valores de claves. El HMAC detecta alteraciones de registros frente a una clave conservada, pero no sustituye un servidor remoto de auditoría ni demuestra que no se omitieron eventos.

Las pruebas unitarias de `test_panel.py` verifican controles de aplicación con un directorio simulado; no sustituyen las diez pruebas de aceptación en las VM. Ejecutar `python3 -m unittest -v test_panel` desde `/opt/arali-panel`.

Fuentes consultadas el 7 de diciembre de 2026: [seguridad de Flask](https://flask.palletsprojects.com/en/stable/web-security/), [configuración de sesiones](https://flask.palletsprojects.com/en/stable/config/), [operaciones extendidas ldap3](https://ldap3.readthedocs.io/en/latest/standard.html) y [modificación LDAP](https://ldap3.readthedocs.io/en/latest/modify.html).
