# Trabajo 3 — Directorio centralizado para Aralí Logística

**Curso:** ISW-612.
**Universidad:** Universidad Técnica Nacional.
**Integrantes:** Ericka Cordero Agüero y Erick Durán Sequeira.
**Tecnología:** OpenLDAP sobre Ubuntu.
**Dominio:** cordero.arali.test.
**Actualización:** 3 de diciembre de 2026.

## Objetivo

Implementar un directorio centralizado para administrar usuarios, grupos y acceso a los servicios del laboratorio.

## Equipos

| Máquina | Función prevista | IP interna |
|---|---|---|
| dir01 | Servidor OpenLDAP | 192.168.56.10 |
| app01 | Servidor de aplicaciones y servicios | 192.168.56.20 |
| pc01 | Cliente del directorio | 192.168.56.30 |

Las tres máquinas fueron creadas desde la VM del Trabajo 2. La configuración comprobada corresponde a dir01. Las direcciones internas de app01 y pc01 todavía requieren configuración y verificación.

## Avance comprobado

- dir01 ejecuta Ubuntu 24.04.5 LTS.
- Nombre completo: dir01.cordero.arali.test.
- Interfaz NAT: 10.0.2.15/24.
- Interfaz interna: 192.168.56.10/24, conectada a arali-interna.
- Hora de Costa Rica sincronizada.
- Configuración SSH con llaves habilitadas, acceso por contraseña desactivado y acceso de root denegado.
- Identidad del clon y llaves del servidor renovadas.
- Servicios heredados ollama, iachat y nginx detenidos.
- OpenLDAP instalado y servicio slapd activo.
- Base LDAP: dc=cordero,dc=arali,dc=test.
- Certificado de dir01 emitido por una CA propia.
- Autenticación del administrador mediante StartTLS con validación del certificado.
- Autenticación sin cifrado rechazada con Confidentiality required (13).
- ACL configuradas para impedir la lectura anónima de los datos del directorio.
- CSV validado y archivos LDIF generados mediante un script propio.
- 20 cuentas cargadas y verificadas mediante una consulta autenticada.
- Cuatro grupos cargados: ventas, finanzas, ti y externos.
- Consulta anónima posterior a la carga sin acceso a los usuarios y grupos.

## Cuentas importadas

El CSV contiene ocho cuentas del Taller 8, los dos integrantes y diez cuentas ficticias de laboratorio.

Las cuentas se importaron sin una contraseña utilizable. La activación se realizará posteriormente mediante TLS. Luis Mora conserva el estado de baja y no debe activarse.

Crear las cuentas no demuestra todavía que puedan iniciar sesión en pc01.

## Archivos principales

- Lunes/Ericka Cordero/ldap/01-tls.ldif: configuración de TLS.
- Lunes/Ericka Cordero/ldap/02-acl.ldif: reglas de acceso.
- Lunes/Erick Durán/importacion/usuarios.csv: cuentas que se importaron.
- Lunes/Erick Durán/importacion/generar_ldif.py: validación y generación de LDIF.
- Lunes/Erick Durán/importacion/ldif/: archivos utilizados para la carga.
- Lunes/Erick Durán/importacion/verificacion.ldif: resultado de la consulta autenticada, sin contraseñas.
- Evidencias/: capturas reales.
- BITACORA_TRABAJO.md: actividades y resultados.
- BITACORA_IA.md: asistencia de IA y verificaciones.

## Pendientes

- Configurar las políticas y activar las cuentas que correspondan.
- Preparar app01 y pc01.
- Configurar los clientes y demostrar un inicio de sesión real en pc01 con creación de su carpeta personal.
- Comprobar la confianza en la CA y el uso de TLS desde los clientes.
- Completar las políticas de acceso, sudo y permisos.
- Implementar y probar proxy, firewall y aplicación web.
- Realizar las capturas de tráfico y las demás pruebas exigidas.
- Completar el informe, el diagrama de la implementación y la demostración.

La carga de usuarios y grupos está comprobada. La autenticación de clientes correspondiente a R3 continúa pendiente.

## Organización y fechas

El trabajo comenzó el lunes 30 de noviembre de 2026 con la revisión y planificación.

Las carpetas de lunes a viernes organizan los archivos por integrante. Las fechas reales de ejecución están en la bitácora y las fechas de los commits corresponden al momento de guardar los cambios en Git.

## Seguridad

El repositorio contiene documentación, configuraciones públicas y evidencias. Las contraseñas, llaves privadas, respaldos sensibles y discos de las VM permanecen fuera de GitHub.
