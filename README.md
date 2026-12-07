# Trabajo 3 · Directorio centralizado para Aralí Logística

Universidad Técnica Nacional · ISW-612 · Profesor Marcos Castro. Ruta A, OpenLDAP con Ubuntu 24.04.5 LTS. Dominio `cordero.arali.test`.

**Realizado por Ericka Cordero Agüero y Erick Durán Sequeira.**

Ericka tiene a cargo las consultas y la revisión de OpenLDAP, TLS, SSSD, las políticas de contraseñas y los accesos. Erick tiene a cargo SFTP, Squid, el firewall y el panel web. Ambos tienen a cargo la revisión final de las evidencias y la demostración. El [reparto por tema](docs/reparto.md) complementa el registro de consultas de la bitácora de IA.

| Equipo | IP interna | Servicios de este trabajo | SSH de recuperación desde Windows |
|---|---|---|---|
| dir01 | `192.168.56.10` | OpenLDAP StartTLS y SSSD | `127.0.0.1:2223` |
| app01 | `192.168.56.20` | SSSD, SSH, SFTP 2222, HTTPS 443, Squid TLS 3128 | `127.0.0.1:2224` |
| pc01 | `192.168.56.30` | SSSD y SSH; navegación por proxy | `127.0.0.1:2225` |

Las VMs usan NAT en `enp0s3` y la red interna `arali-interna` en `enp0s8`. Los nombres se resuelven desde `/etc/hosts`. El reloj usa la zona `America/Costa_Rica`. Se conservaron las cuatro instantáneas existentes. El nombre de estas instantáneas puede ser anterior a los cambios activos del disco.

## Reproducción de la ampliación

1. Conservar los discos existentes y la cuenta local de recuperación. Respaldar `/etc` del laboratorio y exportar la configuración y los datos LDAP a un directorio exclusivo de `root`. En una instalación nueva, preparar la IP, FQDN, resolución y hora de la tabla, e instalar `slapd ldap-utils`. Aplicar el LDIF de CA/TLS y ACL inicial de `Lunes/Ericka Cordero/ldap`. La CA propia debe emitir un certificado para `dir01.cordero.arali.test`.
2. En dir01, usar el CSV y `generar_ldif.py` de `Lunes/Erick Durán/importacion/`. Cargar estructura, usuarios y grupos en ese orden. Crear `lector-sssd` y sus credenciales exclusivamente dentro de la VM. Cargar módulo, políticas, asignaciones y overlay desde `ldap/politicas/`. Para cambios administrativos locales se usa `ldapi:///`, SASL EXTERNAL y un respaldo previo.
3. En una ampliación de este estado, consultar `configuracion/prepare.sh`, `deploy-dir.py` y `ldap-host-groups.py`. Los scripts usan el esquema sudo del proyecto oficial y las rutas privadas que se describen en los scripts. Generan secretos aleatorios, aplican TLS obligatorio, dan de baja a Luis Mora, crean los roles de sudo y asignan los grupos de concesión. Ejecutar el script de grupos después del de directorio. La ACL panel se limita a la OU `people` y los grupos permitidos para escrituras. `userPassword` y `pwdHistory` no se devuelven a las cuentas de servicio. Mantener los archivos privados con modo `0600` dentro de las VM.
4. Instalar SSSD y las dependencias descritas en `configuracion/prepare.sh`. Usar `configuracion/deploy-client.sh` en cada VM desde la red privada y con las rutas de instalación indicadas en el script. Copiar `panel/` y `proxy/` en `~/trabajo3/arali-code/` de app01. El panel y Squid comparten un certificado de servidor válido para app01 y usan cuentas de servicio LDAP distintas. Consultar `panel/README.md` y `proxy/README.md` para la instalación manual. SFTP usa un proceso SSH aparte en 2222 y queda confinado a `/srv/arali`.
5. Aplicar `firewall/<equipo>.nft` con `firewall/apply.sh`. Verificar el nombre de las interfaces y las IP del resolvedor asignado por NAT antes de aplicar. Confirmar desde una sesión SSH nueva antes de que venza la reversión automática. Las redes `192.168.56.0/24` y NAT de VirtualBox tienen reglas separadas. El puerto 636 no tiene servicio escuchando; se usa StartTLS sobre 389.
6. Ejecutar las pruebas desde pc01. `configuracion/acceptance.py` usa huellas SSH verificadas de las propias VM y credenciales de prueba provistas por un administrador dentro de `/root/arali-private`. Usar un usuario de prueba con home inexistente para la prueba 03. Evitar repetir en pocos minutos los rechazos SSH desde la misma IP: Fail2ban puede impedir la conexión antes de probar LDAP. `configuracion/local-checks.sh` aísla PAM y sudo del bloqueo por IP. Revisar los archivos de `Evidencias/` y `capturas/` antes de incorporarlos a una entrega.

## Controles y archivos

- `host` y los grupos `arali-login-*` indican las concesiones por equipo en OpenLDAP. `ti` entra a las tres VM, `finanzas` a app01 y pc01, `ventas` y `externos` a pc01. SFTP tiene autorización independiente de la terminal interactiva.
- Diego Araya tiene privilegios completos. Elena Quesada y Erick Durán reciben únicamente los comandos de soporte definidos en LDAP en app01 y pc01. La cuenta `ericka` de recuperación es local.
- Las carpetas `ventas`, `finanzas` y `ti` usan setgid; `publico` tiene setgid más sticky. Se conservaron las ACL de lectura de María Castillo en Ventas y de Pablo Jiménez en Finanzas. La matriz comprobada desde pc01 figura en `Evidencias/sftp.txt`.
- En `docs/` están la investigación y el diagrama. `informe/` contiene el informe PDF. `Evidencias/` conserva capturas y registros nuevos junto al avance histórico y `capturas/` reúne los PCAP sin claves de descifrado.
- `BITACORA_TRABAJO.md` y `BITACORA_IA.md` documentan el trabajo y sus verificaciones.

El estado exacto de cada prueba y cualquier limitación figuran en `Evidencias/RESULTADOS.md`. Los cambios se aplican a sesiones nuevas. Un túnel o una sesión activa puede requerir cierre explícito al revocar acceso.
