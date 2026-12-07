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
| app01 | Aplicaciones y servicios | 192.168.56.20 prevista | Preparación e integración pendientes |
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

Estas pruebas corresponden a ericka.cordero en pc01. La integración de app01 y las pruebas de los demás perfiles siguen pendientes.

## Cuentas

Se importaron ocho cuentas del Taller 8, los dos integrantes y diez cuentas de laboratorio.

Se estableció y comprobó la contraseña de ericka.cordero mediante TLS. No se ha comprobado la activación de las otras 19 cuentas. Luis Mora conserva el estado de baja.

Las políticas centrales de contraseñas y bloqueo todavía están pendientes.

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

- Preparar app01 e integrarlo al directorio.
- Aplicar y probar las políticas de contraseñas, bloqueo y baja de cuentas.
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
