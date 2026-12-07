# Trabajo 3 — Directorio centralizado para Aralí Logística

**Curso:** ISW-612.  
**Universidad:** Universidad Técnica Nacional.  
**Integrantes:** Ericka Cordero Agüero y Erick Durán Sequeira.  
**Tecnología:** OpenLDAP sobre Ubuntu.  
**Dominio:** cordero.arali.test.  
**Actualización:** 6 de diciembre de 2026, hora de Costa Rica.

## Objetivo

Administrar usuarios, grupos y acceso a los servicios del laboratorio mediante un directorio centralizado.

## Equipos

| Máquina | Función | IP interna | Estado comprobado |
|---|---|---|---|
| dir01 | Servidor OpenLDAP | 192.168.56.10 | Directorio, TLS, ACL y cuentas funcionando |
| app01 | Aplicaciones y servicios | 192.168.56.20 | SSSD e inicio de sesión LDAP comprobados |
| pc01 | Cliente del directorio | 192.168.56.30 | SSSD e inicio de sesión LDAP comprobados |

Las máquinas se crearon desde la VM del Trabajo 2. La red interna se llama arali-interna.

pc01 conserva temporalmente su adaptador NAT para la preparación. Su configuración final debe retirar la salida directa y utilizar el proxy requerido.

## Avance comprobado en dir01

- Nombre dir01.cordero.arali.test, red interna y hora de Costa Rica configurados.
- Acceso SSH mediante llave, sin acceso por contraseña ni acceso SSH de root.
- Identidad y llaves del servidor renovadas.
- Servicios heredados ollama, iachat y nginx detenidos.
- OpenLDAP activo con base dc=cordero,dc=arali,dc=test.
- CA propia y certificado del servidor instalados.
- Autenticación mediante StartTLS con validación del certificado.
- Autenticación sin cifrado rechazada con error 13.
- ACL que impiden la lectura anónima de los datos.
- CSV y script propio utilizados para cargar y comprobar 20 cuentas.
- Cuatro grupos: ventas, finanzas, ti y externos.
- Cuenta lector-sssd creada y consulta autenticada comprobada.

## Avance comprobado en pc01

- Nombre pc01.cordero.arali.test y dirección interna 192.168.56.30/24.
- Acceso administrativo por SSH con llave.
- Hora de Costa Rica sincronizada.
- CA del laboratorio instalada y conexión StartTLS comprobada.
- Paquetes de SSSD, NSS, PAM y herramientas LDAP instalados.
- Configuración de SSSD validada sin problemas y servicio activo.
- getent e id reconocen a ericka.cordero: UID 20001 y grupo ti, GID 20002.
- La consulta exclusiva a los usuarios locales no encuentra esa cuenta.
- Inicio de sesión real en la consola de VirtualBox con la contraseña LDAP.
- Creación automática de /home/ericka.cordero.

Se comprobó el inicio de sesión de ericka.cordero y la creación de su carpeta personal en pc01 y app01. La matriz completa de acceso sigue pendiente.

## Cuentas

Se importaron ocho cuentas del Taller 8, los dos integrantes y diez cuentas de laboratorio.

Se activaron ericka.cordero y lab.ti01. La segunda cuenta se utilizó para comprobar las políticas de contraseñas y bloqueo. Las otras 18 cuentas no tienen activación comprobada. Luis Mora conserva el estado de baja; falta completar y verificar su bloqueo central.

Las políticas centrales están configuradas. Se comprobaron rechazos de contraseñas débiles y bloqueo por cinco intentos fallidos con lab.ti01.

## Archivos principales

- Lunes/Ericka Cordero/ldap/: configuración de TLS y ACL.
- Lunes/Erick Durán/importacion/: CSV, script, LDIF y verificación de la carga.
- clientes/pc01/sssd.conf.example: plantilla de SSSD sin contraseña.
- Evidencias/: capturas reales de configuración y pruebas.
- BITACORA_TRABAJO.md: actividades, resultados y participación.
- BITACORA_IA.md: asistencia recibida y verificaciones.

## Evidencias del cliente

- 31-pc01-sssd-consulta-ldap.png: SSSD activo, consulta del usuario y ausencia en la fuente local.
- 32-pc01-login-ldap-home.png: inicio de sesión por consola y creación de la carpeta personal.

## Pendientes de la entrega final

- Completar las pruebas de historial, caducidad, desbloqueo automático y baja de cuentas.
- Completar las restricciones por equipo, sudo y permisos de archivos.
- Implementar y probar el proxy y la aplicación web.
- Completar el firewall y retirar el NAT temporal de pc01.
- Ejecutar la matriz completa de pruebas y las capturas de tráfico.
- Completar el informe, la investigación, el diagrama y la demostración.

## Organización y fechas

El trabajo comenzó el lunes 30 de noviembre de 2026 con la revisión y planificación.

Las carpetas por día e integrante representan la organización del trabajo. La bitácora registra las fechas de ejecución y los commits conservan sus fechas reales.

La ubicación de un archivo en la carpeta de un integrante no acredita por sí sola su ejecución.

## Seguridad

No se publican contraseñas, llaves privadas, respaldos sensibles ni discos de las VM.

La configuración real de SSSD contiene un secreto y permanece fuera del repositorio. La plantilla publicada requiere completar ese secreto dentro de la VM.

## Avance de app01 y políticas de contraseñas

Verificación realizada el 6 de diciembre de 2026, hora de Costa Rica.

### app01

- Nombre app01.cordero.arali.test y dirección interna 192.168.56.20/24.
- Comunicación con dir01 y hora sincronizada.
- Acceso administrativo SSH mediante llave.
- Integración LDAP mediante SSSD y confianza en la CA del laboratorio.
- Inicio de sesión de ericka.cordero y creación de /home/ericka.cordero.
- Comprobaciones PAM de autorización: Finanzas permitido; Ventas y Externos rechazados.
- Rechazo de acceso de lab.ti01 durante su bloqueo en LDAP.

La configuración actual permite los grupos ti y finanzas mediante SSSD.
Falta completar la administración central de la matriz de acceso.

### Políticas LDAP

| Regla | General | TI |
|---|---|---|
| Longitud mínima | 12 | 16 |
| Vigencia máxima | 90 días | 60 días |
| Edad mínima | 1 día | 1 día |
| Historial configurado | 5 | 5 |
| Intentos fallidos para bloqueo | 5 | 5 |
| Ventana de fallos | 15 minutos | 15 minutos |
| Duración del bloqueo | 15 minutos | 15 minutos |

Se configuró PPM para exigir mayúsculas, minúsculas y números, y rechazar
contraseñas que contengan el identificador del usuario.

Con lab.ti01 se comprobaron el rechazo por longitud, el rechazo por
composición, el cambio a una contraseña válida y el bloqueo por cinco
intentos fallidos. LDAP registró pwdAccountLockedTime y app01 rechazó
el acceso durante el bloqueo.

La configuración del historial y de la caducidad no sustituye sus
pruebas de comportamiento, que siguen pendientes.

### Archivos de este avance

- clientes/app01/sssd.conf.example: plantilla pública sin contraseña.
- ldap/politicas/: generador, configuración de calidad y cinco LDIF.
- Evidencias/: capturas 40 a 45 correspondientes a este avance.

Los LDIF de políticas corresponden a pasos de instalación y no deben
reaplicarse indiscriminadamente sobre una configuración ya existente.
