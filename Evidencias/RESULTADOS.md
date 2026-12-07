# Aceptación en las máquinas virtuales

**Realizado por Ericka Cordero Agüero y Erick Durán Sequeira.**

7 de diciembre de 2026 · hora de Costa Rica. Este índice reúne los resultados más recientes de cada control y conserva los intentos iniciales como registro de diagnóstico.

| Prueba | Estado | Evidencia |
|---|---|---|
| 1 | APROBADA | [01-03-y-primera-ronda.txt](01-03-y-primera-ronda.txt) |
| 2 | APROBADA | [01-03-y-primera-ronda.txt](01-03-y-primera-ronda.txt), [02-bind-sin-tls.pcap](../capturas/02-bind-sin-tls.pcap), [02-bind-starttls.pcap](../capturas/02-bind-starttls.pcap) |
| 3 | APROBADA | [01-03-y-primera-ronda.txt](01-03-y-primera-ronda.txt), [pc01-consola.png](pc01-consola.png) |
| 4 | APROBADA | [04-matriz-app01.txt](04-matriz-app01.txt), [grupos-ldap.txt](grupos-ldap.txt) |
| 5 | APROBADA | [01-03-y-primera-ronda.txt](01-03-y-primera-ronda.txt), [local-dir01.txt](local-dir01.txt), [local-app01.txt](local-app01.txt), [local-pc01.txt](local-pc01.txt), [08-10-panel.txt](08-10-panel.txt), [05-desbloqueo-automatico.txt](05-desbloqueo-automatico.txt) |
| 6 | APROBADA | [local-dir01.txt](local-dir01.txt), [local-app01.txt](local-app01.txt), [local-pc01.txt](local-pc01.txt) |
| 7 | APROBADA | [07-proxy-y-primera-alta.txt](07-proxy-y-primera-alta.txt), [reporte-proxy.csv](reporte-proxy.csv), [firewall-pc01.txt](firewall-pc01.txt) |
| 8 | APROBADA | [08-10-panel.txt](08-10-panel.txt), [panel-auditoria.txt](panel-auditoria.txt) |
| 9 | APROBADA | [08-10-panel.txt](08-10-panel.txt), [09-proxy-horario.txt](09-proxy-horario.txt), [sftp.txt](sftp.txt) |
| 10 | APROBADA | [08-10-panel.txt](08-10-panel.txt), [panel-auditoria.txt](panel-auditoria.txt), [reporte-proxy.csv](reporte-proxy.csv) |

Las capturas de consola provienen de VirtualBox. Los PCAP son capturas TCP de pc01, el reporte salió del access.log real de Squid y el registro del panel salió de `journalctl`. El control de horario utilizó un proceso Squid temporal en UTC con el mismo archivo de política y autenticación real. El proxy habitual y la hora del sistema se mantuvieron en Costa Rica.

La prueba 4 se repitió desde dir01, después de observar el bloqueo temporal por IP de Fail2ban sobre pc01. Para la prueba 5 se usó el servicio PAM `sshd` dentro de cada VM; el intento de clave débil y el cambio correcto se comprobó desde el flujo de alta del mismo usuario en el panel. Se verificó aparte el desbloqueo automático. La prueba 6 se realizó con `sudo -l` como las tres identidades indicadas.

La política ppolicy configura historial de cinco claves, edad mínima de un día y vencimiento de 90/60 días. Se observó la edad mínima, pero no se avanzó artificialmente el reloj para ensayar un vencimiento natural de 60 o 90 días ni se recorrieron cinco rotaciones consecutivas.

El control complementario de [desbloqueo por panel](panel-desbloqueo.txt) registró HTTP 401 con la cuenta bloqueada y 302 después de habilitarla. Se dejó de baja la cuenta de prueba.

La revisión del informe, las evidencias y la demostración corresponde a ambos integrantes. Consultá el [reparto por tema](../docs/reparto.md).
