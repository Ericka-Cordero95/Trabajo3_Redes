# Investigación del Trabajo 3

**Realizado por Ericka Cordero Agüero y Erick Durán Sequeira.** Véase el [reparto de consultas](reparto.md).

## Comparación de tecnologías

| Criterio | OpenLDAP | FreeIPA | Active Directory Domain Services |
|---|---|---|---|
| Identidad | LDAP con esquemas ampliables | LDAP 389 Directory Server y Kerberos | LDAP, Kerberos, DNS y servicios de dominio |
| Autenticación | Bind simple con TLS; SASL opcional | Tickets de Kerberos e integración Linux | Kerberos integrado con clientes Windows |
| Administración | LDIF, `cn=config`, scripts y clientes LDAP | CLI, API y consola web para identidades y políticas | AD Administrative Center, PowerShell y GPMC |
| Políticas por equipo | Filtros, grupos LDAP y SSSD | HBAC, grupos de hosts y reglas sudo | GPO, OU, grupos y derechos de inicio de sesión |
| Clientes | Linux vía NSS/PAM/SSSD; aplicaciones LDAP | Linux administrado por SSSD; confianza con AD disponible | Windows unido al dominio; Linux mediante SSSD/realmd |
| Licencia | OpenLDAP Public License | Código abierto; licencias de sus componentes | Windows Server propietario; licenciamiento y CAL según despliegue |
| Operación | Requiere integrar TLS, reglas, sudo, clientes y respaldo | Integra CA, DNS y KDC; exige nombres y hora correctos | Herramientas integradas en Windows; requiere operar controladores y DNS |

La ruta A aprovecha tres Ubuntu existentes y permite observar por separado qué comprueba LDAP, qué valida PAM, qué permisos conserva Linux y qué autorización aplica cada servicio. FreeIPA integraría más funciones de administración del dominio. AD DS sería pertinente con estaciones Windows y gestión intensiva por GPO.

## Del Taller 8 al directorio

| Regla | Ubicación en el laboratorio | Equivalente en Windows |
|---|---|---|
| P-01 Identidades y root | Identidades y grupos en LDAP. Root y cuenta de emergencia locales. | Usuarios/grupos en AD; Windows LAPS y derechos de acceso por GPO. |
| P-02 Contraseñas | `ppolicy` en dir01. General 12 caracteres y 90 días; TI 16 y 60. Aviso 7 días, edad mínima 1 día, cinco anteriores y verificación PPM. | Política de dominio y directivas finas de contraseña para grupos. |
| P-03 Bloqueo | `ppolicy`: cinco fallos, intervalo y duración de 900 segundos. | Directiva de bloqueo de cuentas y umbral en AD. |
| P-04 Sudo | Reglas `sudoRole` en LDAP. SSSD entrega las reglas al host. | Delegación; roles o Just Enough Administration para tareas concretas. |
| P-05 Carpetas | Grupos en LDAP; setgid, sticky y ACL POSIX en el volumen de app01. | ACL NTFS y grupos de seguridad de AD. |
| P-06 Cuotas | Cuotas de disco son locales. El enunciado nuevo no pide desplegarlas. | Disk Quotas o File Server Resource Manager. |
| P-07 Horario Ventas | Identidad en LDAP y horario de navegación en Squid, zona de Costa Rica. | Horas de inicio en AD y horario de navegación en el proxy corporativo. |
| P-08 Baja y vigencia | Baja central y archivos conservados. Vigencia especial del auditor e inactividad requieren política adicional. | Deshabilitar cuenta y configurar fecha de expiración en AD. |
| P-09 Auditoría | Registro de operaciones del panel, proxy y `journal`. Las reglas de `auditd` son del host. | Advanced Audit Policy por GPO y Windows Event Forwarding. |
| P-10 Sesión | Umask de SFTP en app01; banner y temporizador de inactividad son del servicio/host. | Interactive logon, bloqueo por inactividad y ACL heredadas por GPO/NTFS. |

## Qué viaja por la red

En LDAP con bind simple el cliente envía un DN y la contraseña al directorio. La primera captura, `02-bind-sin-tls.pcap`, contiene un marcador ficticio legible y el servidor devuelve `confidentialityRequired` (13). Rechazar el bind no evita que un cliente mal configurado emita sus bytes antes de la respuesta. Por eso SSSD, el proxy y el panel negocian StartTLS obligatoriamente y verifican CA y nombre. En `02-bind-starttls.pcap` se observa el establecimiento de TLS sobre TCP/389 y el bind válido queda dentro de los registros cifrados. La contraseña válida no aparece en los bytes capturados.

Kerberos usa un centro de distribución de claves (KDC). Tras el intercambio inicial el cliente conserva un TGT. Solicita tiques para servicios concretos y presenta cada tique con un autenticador. El servicio verifica su tique con su propia clave y puede autenticar al cliente sin recibir su contraseña. Los tiques tienen vida limitada, dependen de relojes sincronizados y se almacenan en la caché de credenciales. Los dos PCAP reproducen LDAP en este laboratorio. La parte de Kerberos describe el protocolo documentado por MIT, ya que la ruta A no incluye un KDC.

## Disponibilidad y compromiso

Dir01 es el punto de fallo del laboratorio. Si se detiene, el inicio LDAP nuevo no puede verificar la contraseña y los helpers del proxy y el panel fallan cerrados. Los procesos y túneles que ya estaban abiertos no se cancelan automáticamente. Los permisos POSIX asignados a un proceso siguen vigentes hasta que termina. SSSD mantiene identidad en caché por un plazo breve y tiene `cache_credentials=false`. Una cuenta local de emergencia mantiene el acceso administrativo por la consola o la llave autorizada del host.

Un atacante con control administrativo de dir01 podría leer los verificadores de contraseñas, alterar grupos, reglas sudo y permisos de host, desbloquear identidades o suplantar la operación de servicios. Si también obtiene la clave de la CA, debe considerarse comprometida la confianza TLS. Reducen el riesgo la segmentación, el TLS obligatorio, los secretos fuera del repositorio, los roles limitados, el monitoreo de cambios y las copias de seguridad cifradas con restauración ensayada. En producción convendría alojar la CA raíz fuera del servidor, replicar con `syncrepl` sobre TLS, monitorizar la replicación y mantener SLA/RTO/RPO explícitos. Después de un compromiso corresponde revisar roles y registros desde una estación confiable, rotar claves y contraseñas afectadas y reemitir certificados si se expuso la CA.

## Fuentes

- [OpenLDAP 2.6, guía de administración](https://www.openldap.org/doc/admin26/).
- [Ubuntu 24.04, proveedor LDAP de SSSD](https://manpages.ubuntu.com/manpages/noble/man5/sssd-ldap.5.html).
- [Proyecto sudo, esquema de OpenLDAP](https://github.com/sudo-project/sudo/blob/main/docs/schema.olcSudo).
- [FreeIPA, funciones del cliente](https://www.freeipa.org/page/Client).
- [Microsoft, descripción de Group Policy](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview).
- [MIT, manejo de tiques Kerberos](https://web.mit.edu/kerberos/krb5-latest/doc/user/tkt_mgmt.html).
- [Squid, ACL](https://wiki.squid-cache.org/SquidFaq/SquidAcl).
