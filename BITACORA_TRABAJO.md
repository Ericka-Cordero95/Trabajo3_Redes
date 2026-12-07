# Bitácora del trabajo

**Realizado por Ericka Cordero Agüero y Erick Durán Sequeira.**

**Inicio del trabajo:** lunes 30 de noviembre de 2026.

**Actualización:** 6 de diciembre de 2026.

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

## Alcance de las evidencias al 3 de diciembre

El trabajo comenzó el 30 de noviembre con la revisión, planificación y preparación de la documentación. Las configuraciones y pruebas posteriores se registran con las fechas observadas durante su ejecución.

Las pruebas de OpenLDAP y TLS corresponden a dir01. La carga de usuarios y grupos ya está verificada. Todavía faltan las pruebas desde pc01, las políticas completas y los demás servicios.

La captura 13 muestra el nombre dir01-antes-ldap en la ventana de VirtualBox. Falta comprobar su fecha de creación en el listado de instantáneas.

## Participación

En esta etapa, el registro de operación de las VM quedó a cargo de Ericka, con asistencia de ChatGPT. El reparto de la entrega se documenta en [docs/reparto.md](docs/reparto.md).

Las carpetas por día organizan el trabajo. Las fechas de ejecución se consultan en esta bitácora y las fechas de los commits corresponden al momento en que se guardan los cambios en Git.

## Paso previsto al 3 de diciembre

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

Ericka registró la ejecución en dir01 con asistencia de ChatGPT. Los archivos de importación se organizan en la carpeta de Erick.

Las cuentas permanecen sin contraseña utilizable. No se ha demostrado todavía un inicio de sesión desde pc01.

## Avance comprobado del 6 de diciembre de 2026

Este apartado actualiza el estado del trabajo. Los apartados anteriores conservan los resultados conocidos en sus respectivas fechas.

| Actividad | Resultado |
|---|---|
| Preparación de pc01 | Nombre pc01.cordero.arali.test, IP interna 192.168.56.30/24 y hora de Costa Rica configurados. |
| Acceso administrativo | Conexión desde PowerShell mediante SSH con llave. |
| Confianza TLS | CA instalada en pc01 y conexión StartTLS con validación del certificado comprobada. |
| Cuenta de consulta | lector-sssd consulta los datos del usuario mediante TLS. |
| Activación del usuario | Contraseña de ericka.cordero establecida y autenticación LDAP verificada. |
| Integración del cliente | SSSD validado sin problemas y servicio activo. |
| Consulta de identidad | UID 20001, grupo ti con GID 20002 y cuenta ausente de la fuente local de usuarios. |
| Inicio de sesión | Acceso real de ericka.cordero por la consola de pc01. |
| Carpeta personal | Creación automática de /home/ericka.cordero. |

Evidencias principales: 31-pc01-sssd-consulta-ldap.png y 32-pc01-login-ldap-home.png.

Ericka registró la ejecución y las capturas de esta etapa con asistencia de ChatGPT.

Se resolvieron dificultades de acceso SSH y de escritura en la consola utilizando PowerShell y una llave autorizada. La configuración final de SSSD se publica solamente como plantilla sin contraseña.

Próximo trabajo: preparar app01 y continuar las políticas y servicios pendientes. El acceso LDAP desde pc01 ya está comprobado; esto no acredita todavía la totalidad de los requisitos.

## Continuación del 6 de diciembre: app01 y políticas LDAP

| Actividad | Resultado |
|---|---|
| Preparación de app01 | Instantánea previa, red interna 192.168.56.20/24, nombre y hora configurados. |
| Acceso administrativo | Conexión SSH con llave y autenticación por contraseña deshabilitada. |
| Integración LDAP | Inicio de sesión de ericka.cordero y creación de su carpeta personal. |
| Autorización inicial | Finanzas permitido; Ventas y Externos rechazados en las comprobaciones PAM. |
| Políticas centrales | Políticas general, TI y servicios creadas; configuración de slapd validada. |
| Calidad de contraseñas | lab.ti01 rechazó una contraseña corta y otra sin la composición requerida. |
| Cambio de contraseña | lab.ti01 estableció una contraseña válida mediante TLS. |
| Bloqueo central | Cinco intentos fallidos generaron Account locked y pwdAccountLockedTime. |
| Prueba desde app01 | El inicio de sesión de lab.ti01 fue rechazado durante el bloqueo. |

Evidencias correspondientes: 40 a 45.

Ericka registró estas pruebas con asistencia de ChatGPT y aportó las capturas de configuración y bloqueo de esta etapa.

Quedan pendientes las pruebas de historial, caducidad y desbloqueo automático,
la matriz central completa de acceso, sudo, archivos, proxy, aplicación web,
firewall y los documentos finales.

## Cierre del 7 de diciembre de 2026

| Actividad | Validación real |
|---|---|
| Inspección de VirtualBox y copias locales de recuperación | Tres Ubuntu activos, red interna y cuatro instantáneas previas preservadas. |
| TLS, ppolicy, grupos por equipo y sudo | PCAP de rechazo y cifrado, matriz app01, tres verificaciones PAM y `sudo -l` por perfil. |
| SFTP, panel, Squid y firewall | Cuatro identidades sobre SFTP. Altas, cambio, traslado y baja desde pc01. Reporte Squid y sondeos Nmap locales. |
| Incidentes | DNS de NAT bloqueado inicialmente; se permitió el resolvedor asignado. Fail2ban impactó varios rechazos de la misma IP; se repitieron pruebas por PAM local o desde otra VM existente. |
| Evidencia y documentación | Capturas de consolas reales, PCAP, logs y PDF guardados localmente. Véase `Evidencias/RESULTADOS.md`. |

Ericka coordinó el acceso administrativo local. El reparto de consultas y revisión de la entrega asigna a Ericka la identidad y los accesos (R1–R6) y a Erick los servicios de archivos, red y panel (R7–R10). Ambos quedan a cargo de revisar la entrega, sus evidencias y la demostración. Véase el [detalle por tema](docs/reparto.md).
