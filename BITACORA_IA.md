# Bitácora de uso de IA

**Herramienta:** ChatGPT.
**Persona que realizó las consultas registradas:** Ericka Cordero Agüero.

## Uso durante la preparación

Se utilizó asistencia para interpretar las instrucciones, preparar comandos y revisar capturas de VirtualBox, SSH, red y OpenLDAP. La ejecución en las VM fue realizada por Ericka.

Las sugerencias se verificaron mediante los resultados mostrados en las terminales. No se consideran terminadas las tareas que únicamente tienen instrucciones preparadas.

## Consultas relacionadas con esta publicación

| Fecha | Prompt literal | Asistencia | Verificación |
|---|---|---|---|
| 2 de diciembre de 2026 | si recuerdas que debo subir commits al github | Revisión de la evidencia de TLS y preparación de documentación. | La captura muestra autenticación con StartTLS correcta y rechazo sin TLS con error 13. |
| 3 de diciembre de 2026 | no pude, no se completar eso, mejor vamos paso a paso dame todo y yo lo subo paso a paso me dices donde con bash | Instrucciones para clonar el repositorio y preparar la publicación desde Git Bash. | Las capturas muestran el remoto correcto, rama main, sin commits y carpeta Evidencias pendiente de seguimiento. |

## Verificaciones técnicas observadas

- slapd activo y sufijo LDAP correcto.
- Certificado del servidor verificado.
- LDIF aplicado mediante ldapmodify.
- ldapwhoami con StartTLS y validación del certificado devuelve el DN del administrador.
- ldapwhoami sin TLS devuelve Confidentiality required (13).

## Límites registrados al 3 de diciembre

La carga de usuarios y grupos está verificada. Faltan las pruebas de inicio de sesión desde clientes, las políticas y los demás servicios. La asistencia no sustituye la revisión ni la explicación del trabajo por parte de los integrantes.

Las consultas anteriores se conservan en la conversación y se incorporarán al registro completo de la entrega. No se atribuyen a Erick consultas que no se hayan registrado.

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
