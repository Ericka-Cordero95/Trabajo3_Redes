#!/bin/sh
# Gestiona únicamente table inet arali. Reversión automática a los 120s hasta confirmar.
set -eu
[ "$(id -u)" -eq 0 ] || { echo 'Se requiere root' >&2; exit 1; }
state=/var/lib/arali-firewall
install -d -m 700 "$state"
install -d -m 755 /etc/arali
umask 077
replace_table() {
    candidate=$1
    transaction=$(mktemp "$state/transaction.XXXXXX")
    if nft list table inet arali >/dev/null 2>&1; then
        printf '%s\n' 'delete table inet arali' > "$transaction"
    fi
    cat "$candidate" >> "$transaction"
    if ! nft -c -f "$transaction"; then
        rm -f -- "$transaction"
        return 1
    fi
    nft -f "$transaction"
    rm -f -- "$transaction"
}
case "${1:-}" in
    apply)
        [ "$#" -eq 2 ] || exit 2
        if systemctl is-active --quiet arali-firewall-rollback.timer; then
            echo 'Ya hay una aplicación pendiente: confirmar o revertir primero.' >&2
            exit 1
        fi
        nft list table inet arali > "$state/previous.nft" 2>/dev/null || : > "$state/previous.nft"
        install -m 600 "$2" "$state/pending.nft"
        systemd-run --collect --unit=arali-firewall-rollback --on-active=120s /usr/local/sbin/arali-firewall rollback
        replace_table "$state/pending.nft"
        echo 'Reglas aplicadas temporalmente. Abrir otra conexión SSH y luego ejecutar: arali-firewall confirm'
        ;;
    confirm)
        test -s "$state/pending.nft"
        systemctl is-active --quiet arali-firewall-rollback.timer || { echo 'El plazo expiró; aplicar de nuevo antes de confirmar.' >&2; exit 1; }
        systemctl stop arali-firewall-rollback.timer
        replace_table "$state/pending.nft"
        install -m 600 "$state/pending.nft" /etc/arali/firewall.nft
        systemctl enable arali-firewall.service
        echo 'Reglas confirmadas y persistentes.'
        ;;
    rollback)
        test -f "$state/previous.nft"
        replace_table "$state/previous.nft"
        echo 'Tabla arali devuelta al estado anterior.'
        ;;
    boot)
        replace_table /etc/arali/firewall.nft
        ;;
    *) echo 'Uso: arali-firewall apply ARCHIVO | confirm | rollback | boot' >&2; exit 2 ;;
esac
