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

Las pruebas de OpenLDAP y TLS corresponden a dir01. La carga de usuarios y grupos ya está verificada. Todavía faltan las pruebas desde pc01, las políticas completas y los demás servicios.

La captura 13 muestra el nombre dir01-antes-ldap en la ventana de VirtualBox. Falta comprobar su fecha de creación en el listado de instantáneas.

## Participación

La operación de las VM mostrada hasta este punto fue realizada por Ericka con asistencia de ChatGPT. Las carpetas asignadas a Erick representan el reparto previsto; sus aportes se registrarán cuando se realicen o revisen.

Las carpetas por día organizan el trabajo. Las fechas de ejecución se consultan en esta bitácora y las fechas de los commits corresponden al momento en que se guardan los cambios en Git.

## Próximo paso técnico

Preparar las políticas y la activación de cuentas, configurar los clientes y comprobar el inicio de sesión en pc01.

## Avance comprobado del 3 de diciembre de 2026

| Actividad | Resultado | Evidencia |
|---|---|---|
| Primera publicación en GitHub | Commit 7a83ee5 publicado en la rama main. | 17-github-primer-push.png |
| Revisión de permisos iniciales | Se identificó una regla que permitía lectura anónima. | 18-dir01-acl-iniciales.png |
| Aplicación de ACL | La consulta anónima no muestra la base; el administrador sí puede consultarla mediante TLS. | 19-dir01-pruebas-acl.png |
| Preparación de la carga | CSV validado con 20 cuentas y generación de tres LDIF mediante Python. | 20-dir01-csv-y-ldif-preparados.png |
| Importación | Se ejecutaron las cargas de estructura, usuarios y grupos mediante TLS. | 21-dir01-carga-ldap.png |
| Verificación del directorio | La consulta autenticada devuelve las 20 cuentas del CSV y los cuatro grupos esperados. La consulta anónima devuelve No such object (32). | 22-dir01-usuarios-grupos-y-acl.png |

La ejecución en dir01 fue realizada por Ericka con asistencia de ChatGPT. Los archivos de importación se organizan en la carpeta asignada a Erick; su ubicación no acredita por sí sola una revisión o ejecución suya.

Las cuentas permanecen sin contraseña utilizable. No se ha demostrado todavía un inicio de sesión desde pc01.
