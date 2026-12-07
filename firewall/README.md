# Firewall — R9

Archivos diseñados para las interfaces existentes: NAT `enp0s3` e interna `enp0s8` (`arali-interna`). Las IP internas son dir01 `.10`, app01 `.20` y pc01 `.30` en `192.168.56.0/24`. Revisar interfaces/IP **reales** antes de aplicar. La preparación del diseño no equivale a una prueba ejecutada.

| Máquina | Entrada permitida | Salida permitida |
|---|---|---|
| dir01 | SSH 22; LDAP 389/636 desde red interna | DNS, NTP, DHCP, SSH interno, web para mantenimiento, servicios app01 |
| app01 | SSH 22; SFTP 2222; panel HTTPS 443; proxy TLS 3128 | DNS, NTP, DHCP, SSH interno, LDAP a dir01, web para proxy/mantenimiento |
| pc01 | SSH 22 | DNS, NTP, DHCP, SSH interno, LDAP a dir01; 443/2222/3128 a app01 |

Los tres conservan el SSH NAT desde `10.0.2.2` (host VirtualBox); esto mantiene los reenvíos Windows 2223/2224/2225 hacia 22. No se abre el listener web del panel sobre NAT. Loopback, conexiones de retorno e ICMP necesario están permitidos. Las cadenas `input`, `forward` y `output` usan denegación predeterminada; la familia `inet` cubre IPv4/IPv6. pc01 rechaza web directa (80/443) y QUIC (UDP443), incluso conexiones web preexistentes; IPv6 no da una ruta alternativa. La única excepción TCP443 es el panel de app01.

LDAP389 sigue abierto para StartTLS; es OpenLDAP quien debe rechazar un bind simple sin TLS. Un firewall por puerto no distingue StartTLS de un bind inseguro.

## Aplicación con reversión

Instalar dependencias antes de cerrar la salida directa de pc01. Inspeccionar `sudo nft list ruleset` y `sudo ufw status verbose`: este diseño administra únicamente `table inet arali`; no elimina otras tablas. Si otra herramienta filtra el mismo tráfico, coordinar sus reglas y preservar su respaldo. No activar simultáneamente gestores que sobrescriban las reglas.

```sh
sudo apt-get install nftables
sudo install -m 755 apply.sh /usr/local/sbin/arali-firewall
sudo install -m 644 arali-firewall.service /etc/systemd/system/arali-firewall.service
sudo systemctl daemon-reload
sudo /usr/local/sbin/arali-firewall apply pc01.nft
```

Cambiar `pc01.nft` por el nombre real del equipo. La aplicación valida sintaxis, guarda la tabla anterior en `/var/lib/arali-firewall/previous.nft` (root), programa reversión en 120 segundos y sustituye solo la tabla Aralí en una transacción.

Abrir **otra conexión SSH** y comprobar LDAP y los servicios requeridos. Dentro del plazo:

```sh
sudo /usr/local/sbin/arali-firewall confirm
```

La confirmación cancela el temporizador, guarda `/etc/arali/firewall.nft` y habilita `arali-firewall.service` para próximos arranques. Si expira el plazo, las reglas previas se restauran; volver a aplicar después de corregir. Reversión manual disponible: `sudo arali-firewall rollback`. No restaurar instantáneas para este cambio.

## Evidencia requerida

Guardar fecha/equipo/usuario, `nft list table inet arali`, `ss -lntup`, estado del servicio y los escaneos `nmap` reales por VM. En pc01, probar curl directo HTTP/HTTPS (rechazo), proxy sin credenciales (407), proxy autenticado por cada grupo y acceso al panel. Para evaluar todos los puertos de entrada desde otro equipo, documentar que un filtro de salida en el origen puede producir `filtered`; usar un origen autorizado cuyo filtro permita el escaneo o capturar ambos extremos. No declarar puertos cerrados por un escaneo que no llegó al destino.

La prohibición de salida web se aplica a todos los usuarios locales de pc01. `root` o un administrador con sudo completo puede cambiar el firewall: proteger las cuentas administrativas sigue siendo indispensable.

Fuentes: [Ubuntu: nftables](https://documentation.ubuntu.com/security/security-features/network/firewall/nftables/) y [Ubuntu: firewall](https://documentation.ubuntu.com/security/security-features/network/firewall/), consultadas el 7 de diciembre de 2026.
