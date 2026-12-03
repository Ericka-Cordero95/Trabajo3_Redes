# Trabajo 3 — Directorio centralizado para Aralí Logística

**Curso:** ISW-612.
**Universidad:** Universidad Técnica Nacional.
**Integrantes:** Ericka Cordero Agüero y Erick Durán Sequeira.
**Tecnología:** OpenLDAP sobre Ubuntu.
**Dominio:** cordero.arali.test.

## Objetivo

Implementar un directorio centralizado para administrar usuarios, grupos y acceso a los servicios del laboratorio.

## Equipos

| Máquina | Función prevista | IP interna |
|---|---|---|
| dir01 | Servidor OpenLDAP | 192.168.56.10 |
| app01 | Servidor de aplicaciones y servicios | 192.168.56.20 |
| pc01 | Cliente del directorio | 192.168.56.30 |

Las tres máquinas fueron creadas desde la VM del Trabajo 2. La configuración interna y las pruebas descritas a continuación corresponden a dir01. Las direcciones de app01 y pc01 son las previstas y todavía requieren comprobación.

## Avance comprobado

- dir01 ejecuta Ubuntu 24.04.5 LTS.
- Nombre completo: dir01.cordero.arali.test.
- Interfaz NAT: 10.0.2.15/24.
- Interfaz interna: 192.168.56.10/24.
- Hora de Costa Rica sincronizada.
- Configuración SSH con llaves habilitadas, acceso por contraseña desactivado y acceso de root denegado.
- Identidad del clon y llaves del servidor renovadas.
- Servicios heredados ollama, iachat y nginx detenidos.
- OpenLDAP instalado y servicio slapd activo.
- Base LDAP: dc=cordero,dc=arali,dc=test.
- Certificado de dir01 emitido por una CA propia.
- Configuración de TLS aplicada mediante LDIF sobre cn=config.
- Autenticación del administrador con StartTLS y validación del certificado correcta.
- Intento de autenticación sin cifrado rechazado con Confidentiality required (13).

Las pruebas de TLS se ejecutaron desde dir01 el 2 de diciembre de 2026. Todavía falta comprobarlas desde los clientes y realizar la captura de tráfico.

## Pendientes

- Configurar y probar las ACL de lectura anónima.
- Cargar y verificar las 20 cuentas y los cuatro grupos.
- Preparar app01 y pc01.
- Configurar los clientes y demostrar un inicio de sesión real en pc01.
- Completar políticas de contraseñas, acceso, sudo y permisos.
- Implementar y probar proxy, firewall y aplicación web.
- Completar las pruebas, el informe y la demostración.

R1 y R3 todavía no están completos. No se registra como realizada ninguna prueba pendiente.

## Organización

- Lunes, Martes, Miercoles, Jueves y Viernes: carpetas por integrante.
- Evidencias: capturas reales de la ejecución.
- BITACORA_TRABAJO.md: actividades y resultados comprobados.
- BITACORA_IA.md: asistencia de IA y verificación.

Las carpetas por día representan la organización del trabajo; las fechas reales se conservan en las bitácoras y los commits.

## Seguridad

El repositorio contiene documentación, configuraciones públicas y evidencias. Las contraseñas, llaves privadas, respaldos sensibles y discos de las VM permanecen fuera de GitHub.
