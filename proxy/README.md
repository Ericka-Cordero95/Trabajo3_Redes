# Proxy autenticado — R8

Configuración destinada a app01 (192.168.56.20), con cliente pc01 (192.168.56.30).
La preparación de estos archivos no demuestra su ejecución. Los resultados reales se registran en las evidencias generales del trabajo.

## Funcionamiento

Squid recibe un proxy explícito por **HTTPS en 3128**. Basic queda dentro de TLS entre pc01 y app01; el helper valida las credenciales contra OpenLDAP por StartTLS obligatorio y valida la CA y el nombre de dir01. No se intercepta el TLS del sitio visitado (no hay SSL bump).

El helper de autorización consulta LDAP en cada solicitud y no conserva respuestas. La caché de autenticación de Squid dura un segundo; el estado y el grupo se revisan además en cada solicitud. El bloqueo permanente, bloqueo temporal vigente, expiración, `pwdReset` y desaparición de la cuenta provocan rechazo. El grupo primario LDAP (`gidNumber`) decide la política, con 20000 Ventas, 20001 Finanzas, 20002 TI y 20003 Externos. El alta o traslado debe actualizar también `memberUid` para mantener consistencia con NSS.

| Grupo | Navegación |
|---|---|
| TI | Sin horario ni lista social; únicamente puertos web 80/443 y destinos públicos. |
| Ventas | Lunes a viernes, 07:00–18:00 de Costa Rica; lista social/video bloqueada. |
| Finanzas | Sin restricción horaria; lista social/video bloqueada. |
| Externos | Denegación total. |

La lista contiene 16 dominios y alcanza sus subdominios. Se rechazan IP literales para usuarios restringidos. Una lista de dominios no es un categorizador exhaustivo: dominios nuevos, VPN sobre HTTPS o servicios de retransmisión requieren controles adicionales. Los túneles CONNECT ya establecidos no se revocan por una nueva consulta LDAP; la baja exige cerrar sesiones activas si también debe interrumpir conexiones existentes. Las pruebas de baja abren conexiones nuevas.

## Instalación en app01

Antes de instalar, respaldar `/etc/squid` y revisar los servicios actuales. Desde la carpeta `proxy/` copiada dentro de app01:

```sh
sudo apt-get install squid-openssl python3-ldap3
sudo timedatectl set-timezone America/Costa_Rica
sudo install -d -m 755 /usr/local/lib/arali /etc/arali
sudo install -d -m 750 -o root -g proxy /etc/squid/tls
sudo install -m 755 squid_ldap.py /usr/local/lib/arali/squid_ldap.py
sudo install -m 755 reporte_proxy.py /usr/local/lib/arali/reporte_proxy.py
sudo install -m 644 arali-sociales.txt /etc/squid/arali-sociales.txt
sudo install -m 644 squid.conf /etc/squid/squid.conf
sudo install -m 640 -o root -g proxy proxy.json.example /etc/arali/proxy.json
```

Completar el secreto de `/etc/arali/proxy.json` **solamente dentro de la VM**, sin publicarlo ni incluirlo en argumentos de comandos. La cuenta `cn=proxy,ou=services,...` requiere lectura de los atributos `uid`, `gidNumber`, `pwdAccountLockedTime`, `pwdPolicySubentry`, `pwdReset`, `shadowExpire`, `pwdChangedTime`, `pwdEndTime` en `ou=people`, y `pwdLockoutDuration`/`pwdMaxAge` en `ou=policies`. No necesita `userPassword`, escritura, sudo ni acceso a `cn=config`. Aplicarle la política de servicios.

Instalar el certificado público firmado por la CA existente como `/etc/squid/tls/app01.crt` (644), y su clave **generada/conservada dentro de app01** como `/etc/squid/tls/app01.key` (root:proxy 640). El certificado debe contener `subjectAltName=DNS:app01.cordero.arali.test,IP:192.168.56.20`, `extendedKeyUsage=serverAuth` y fechas válidas. Nunca copiar la clave de la CA a app01. La CA pública debe estar instalada en el almacén de confianza de app01 y pc01.

```sh
sudo squid -k parse
sudo systemctl restart squid
sudo systemctl enable squid
sudo ss -lntp | grep 3128
```

En pc01, comprobar resolución de app01 y usar un cliente con soporte de proxy HTTPS:

```sh
curl --max-time 20 --proxy https://app01.cordero.arali.test:3128 https://example.com/
curl --max-time 20 --proxy https://app01.cordero.arali.test:3128 --proxy-user ana.rojas https://www.youtube.com/
curl --max-time 20 --proxy https://app01.cordero.arali.test:3128 --proxy-user ericka.cordero https://www.youtube.com/
```

`--proxy-user` sin contraseña solicita el secreto de forma interactiva. No usar `usuario:contraseña` en la línea de comandos. Con CA pública fuera del almacén, agregar `--proxy-cacert RUTA_CA_PUBLICA`. No usar `--proxy-insecure`. Un error de red/origen no prueba un bloqueo por política: contrastar código y `access.log`.

## Informe por usuario

```sh
sudo python3 /usr/local/lib/arali/reporte_proxy.py /var/log/squid/access.log > reporte-proxy.csv
sudo python3 /usr/local/lib/arali/reporte_proxy.py /var/log/squid/access.log --json > reporte-proxy.json
```

El reporte agrupa usuario, dominio, resultado, HTTP, solicitudes y bytes; elimina rutas, consultas y posibles componentes userinfo de URLs. `TCP_DENIED`/407 se diferencian de un 403 del origen. El log no incluye cabeceras, contraseñas ni consultas de URL. Revisar los archivos antes de incluirlos como evidencia.

## Fuentes técnicas

- [Squid: autenticación](https://www.squid-cache.org/Doc/config/auth_param/).
- [Squid: autorización externa y caché](https://www.squid-cache.org/Doc/config/external_acl_type/).
- [Squid: controles de acceso y horario](https://wiki.squid-cache.org/SquidFaq/SquidAcl).
- [Squid: listener HTTPS](https://www.squid-cache.org/Doc/config/https_port/).
- [Squid: formato de registros](https://www.squid-cache.org/Doc/config/logformat/).

Consultadas el 7 de diciembre de 2026. Verificar versión instalada con `squid -v`; las directivas corresponden a Squid 6/7.
