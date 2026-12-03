# Bitácora del trabajo

**Integrantes:** Ericka Cordero Agüero y Erick Durán Sequeira.

**Inicio del trabajo:** lunes 30 de noviembre de 2026.

**Actualización:** 3 de diciembre de 2026.

## Actividades realizadas

| Fecha | Actividad | Resultado |
|---|---|---|
| 30 de noviembre | Revisión de la consigna | Se identificaron los requisitos del avance y de la entrega final, incluyendo el directorio, usuarios, clientes, documentación y evidencias. |
| 30 de noviembre | Planificación del laboratorio | Se definió trabajar con dir01, app01 y pc01, tomando como base la VM del Trabajo 2. Se preparó el diseño inicial de red. |
| 30 de noviembre | Organización del trabajo | Se preparó la distribución de carpetas de lunes a viernes para Ericka y Erick, junto con la documentación inicial del proyecto. |
| 1 de diciembre | Creación manual de las VM | dir01, app01 y pc01 creadas desde la VM del Trabajo 2. |
| 1 de diciembre | Preparación del acceso SSH | Se preparó una llave nueva y se desactivó nuevamente el acceso por contraseña. |
| 1 de diciembre | Configuración de dir01 | Nombre dir01.cordero.arali.test, IP interna 192.168.56.10/24 y NAT 10.0.2.15/24. |
| 1 de diciembre | Preparación del sistema | Hora de Costa Rica sincronizada; ollama, iachat y nginx detenidos. |
| 1 de diciembre | Renovación de identidad | Generación de identificador propio y nuevas llaves del servidor SSH. |
| 2 de diciembre | Actualización de índices | apt update completado. |
| 2 de diciembre | Instalación de OpenLDAP | slapd activo, base dc=cordero,dc=arali,dc=test y administrador verificados. |
| 2 de diciembre | Configuración de TLS | CA propia, certificado del servidor y LDIF aplicados. |
| 2 de diciembre | Pruebas de autenticación | StartTLS correcto; intento sin cifrado rechazado con error 13. |
| 3 de diciembre | Preparación de la publicación en GitHub | Repositorio clonado en Windows y carpeta Evidencias agregada. Documentación preparada para el primer commit desde esta PC. |

## Problemas y soluciones

- Las descargas no funcionaron: se continuó con instrucciones y comandos para copiar y pegar.
- No se recordaba la frase de la llave anterior: se preparó una nueva llave para el trabajo.
- Se ejecutó un comando de Windows dentro de Ubuntu: se aclaró en qué terminal ejecutar cada paso.
- Algunos comandos se pegaron juntos: se continuó con comandos individuales o bloques completos.
- Una conexión SSH fue rechazada después de apagar la VM: se indicó iniciar dir01 antes de conectar.

## Alcance de las evidencias

El trabajo comenzó el 30 de noviembre con la revisión, planificación y preparación de la documentación. Las configuraciones y pruebas posteriores se registran con las fechas observadas durante su ejecución.

Las pruebas de OpenLDAP y TLS corresponden a dir01. No demuestran todavía autenticación desde pc01, carga de usuarios, políticas completas ni funcionamiento de los demás servicios.

La evidencia de la instantánea anterior a LDAP no se ha confirmado.

## Participación

La operación de las VM mostrada hasta este punto fue realizada por Ericka con asistencia de ChatGPT. Las carpetas asignadas a Erick representan el reparto previsto; sus aportes se registrarán cuando se realicen o revisen.

Las carpetas por día organizan el trabajo. Las fechas de ejecución se consultan en esta bitácora y las fechas de los commits corresponden al momento en que se guardan los cambios en Git.

## Próximo paso técnico

Configurar las ACL de OpenLDAP antes de cargar las cuentas. Después, preparar y comprobar el acceso desde los clientes.
