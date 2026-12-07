# Bitácora de uso de IA

**Realizado por Ericka Cordero Agüero y Erick Durán Sequeira.**

**Herramientas:** ChatGPT y Codex. Ericka envió las consultas registradas de esta conversación. La columna «Revisión asignada» y el [reparto por tema](docs/reparto.md) indican el trabajo de revisión que corresponde a cada integrante.

## Uso durante la preparación

Se utilizó asistencia para interpretar las instrucciones, preparar comandos y revisar capturas de VirtualBox, SSH, red y OpenLDAP. La ejecución en las VM fue realizada por Ericka.

Las sugerencias se verificaron mediante los resultados mostrados en las terminales. No se consideran terminadas las tareas que únicamente tienen instrucciones preparadas.

## Consultas relacionadas con esta publicación

| Fecha | Prompt literal | Asistencia | Verificación | Revisión asignada |
|---|---|---|---|---|
| 2 de diciembre de 2026 | si recuerdas que debo subir commits al github | Revisión de la evidencia de TLS y preparación de documentación. | La captura muestra autenticación con StartTLS correcta y rechazo sin TLS con error 13. | Ericka: TLS y evidencia del directorio. |
| 3 de diciembre de 2026 | no pude, no se completar eso, mejor vamos paso a paso dame todo y yo lo subo paso a paso me dices donde con bash | Instrucciones para clonar el repositorio y preparar la publicación desde Git Bash. | Las capturas muestran el remoto correcto, rama main, sin commits y carpeta Evidencias pendiente de seguimiento. | Erick: estructura del repositorio y entrega. |

## Verificaciones técnicas observadas

- slapd activo y sufijo LDAP correcto.
- Certificado del servidor verificado.
- LDIF aplicado mediante ldapmodify.
- ldapwhoami con StartTLS y validación del certificado devuelve el DN del administrador.
- ldapwhoami sin TLS devuelve Confidentiality required (13).

## Límites registrados al 3 de diciembre

La carga de usuarios y grupos está verificada. Faltan las pruebas de inicio de sesión desde clientes, las políticas y los demás servicios. La asistencia no sustituye la revisión ni la explicación del trabajo por parte de los integrantes.

Este apartado conserva el estado del 3 de diciembre. Las verificaciones posteriores se registran debajo y en el índice de evidencias.

## Continuación del 3 de diciembre de 2026

**Consulta aportada:** capturas de las ACL, validación del CSV, generación de LDIF y verificación de usuarios y grupos.

**Asistencia recibida:** explicación de los permisos, preparación del script de importación, comandos de carga mediante TLS y comparación entre el CSV y la consulta al directorio.

**Verificación realizada por Ericka:** 20 usuarios encontrados en LDAP, coincidencia con las cuentas del CSV y cuatro grupos: externos, finanzas, ti y ventas. La consulta anónima posterior no muestra los datos y devuelve No such object (32).

**Alcance:** se comprobó la carga del directorio. La activación de contraseñas y el inicio de sesión desde pc01 siguen pendientes.

## Continuación del 6 de diciembre de 2026

**Entradas utilizadas:** capturas de las terminales de dir01 y pc01, incluyendo la instalación de la CA, consultas LDAP, validación de SSSD e inicio de sesión por consola.

**Asistencia recibida:** instrucciones para transferir la configuración privada por SSH, instalar SSSD con permisos restringidos, habilitar la creación automática de carpetas y verificar el acceso.

**Verificación realizada por Ericka:** configuración sin problemas, SSSD activo, usuario LDAP reconocido, ausencia en la fuente local y acceso por consola con creación de /home/ericka.cordero.

**Documentación:** se preparó una plantilla pública de SSSD con el secreto sustituido por un marcador. La configuración privada no debe publicarse.

**Estado actualizado:** el inicio de sesión de ericka.cordero en pc01 está comprobado. Siguen pendientes app01, las políticas centrales y los demás servicios. Las instrucciones propuestas no se registran como pruebas ejecutadas.

## Continuación del 6 de diciembre: app01 y políticas

**Entradas:** capturas de app01, configuración de ppolicy, intentos fallidos
en dir01 y rechazo de acceso desde app01.

**Confirmación literal de Ericka:**

> todo a salido bien los rechaZOS Y TODO SI NO TE ENVIO ALGO ES PORQUE SALIO BIEN, SI SALE ALGO MAL TE LO ENVIARE

**Indicación literal sobre evidencias:**

> IGUAL DEBES IRME DICIENDO QUE CAPTURA GUARDAR EN EVIDENCIAS

**Asistencia:** preparación de comandos para integrar app01, configurar
ppolicy y PPM, verificar contraseñas y bloqueo, y documentar el avance.

**Verificación:** Ericka ejecutó las pruebas. Las capturas muestran las
políticas, cinco fallos registrados, Account locked y rechazo en app01.
Ericka confirmó también los rechazos de contraseñas débiles.

**Alcance:** se registran las pruebas realizadas; historial, caducidad,
desbloqueo automático y requisitos restantes conservan su estado pendiente.

## Continuación del 7 de diciembre de 2026

| Persona que consultó y fecha | Herramienta | Requisitos | Prompt literal | Respuesta o asistencia | Verificación | Revisión asignada |
|---|---|---|---|---|---|---|
| Ericka Cordero, 7/12/2026 | Codex | R1–R10 | «Continuá y completá el Trabajo 3 de ISW-612 (UTN, profesor Marcos Castro): “Directorio centralizado para Aralí Logística”.» (extracto de la solicitud extensa) | Inspección, contraste con el PDF, preparación e integración de configuraciones OpenLDAP, SSSD, permisos, Squid, nftables y Flask. | SSH directo a las VM; respaldos previos; resultados cruzados con el enunciado. | Ericka: directorio, clientes y políticas. |
| Ericka Cordero, 7/12/2026 | Codex | Evidencias y entrega | «has todo, hasta con las evidencias, las capturas de evidencias, actualiza el readme y las bitacoras» | Preparó pruebas de aceptación, capturas VirtualBox, PCAP, reporte, informe y actualización de ambas bitácoras. | Evidencias verificables enlazadas en `Evidencias/RESULTADOS.md`. | Erick: evidencias de servicios y presentación. |
| Ericka Cordero, 7/12/2026 | Codex | R4–R10 | «sigue en lo que estaqbas, termina el trabajo» | Retomó el despliegue, corrigió errores de DNS, revisó el impacto de Fail2ban y volvió a ejecutar los controles afectados. | Logs reales, `tcpdump`, Nmap, PAM, SFTP, sudo y auditoría del panel. | Ericka: ppolicy, permisos de ingreso y sudo; Erick: SFTP, proxy, firewall y panel. |
| Ericka Cordero, 7/12/2026 | Codex | Entrega | «que todo diga realizado por ericka y erick y reparte el reparto de las consultas, repartelas entre los dos» | Actualización de los créditos y del reparto de revisión por tema. | Créditos y reparto consistentes en informe, README y bitácoras. | Ericka y Erick: revisión final de la entrega. |

Los intercambios de acceso y los secretos del laboratorio se omitieron de esta bitácora. La IA preparó código y documentación. Los resultados citados provienen de comandos ejecutados en las VM y se separan de los pasos de reproducción.
