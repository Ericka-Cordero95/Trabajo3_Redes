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

## Límites

Faltan las pruebas de usuarios, grupos, clientes, políticas y demás servicios. La asistencia no sustituye la revisión ni la explicación del trabajo por parte de los integrantes.

Las consultas anteriores se conservan en la conversación y se incorporarán al registro completo de la entrega. No se atribuyen a Erick consultas que no se hayan registrado.
