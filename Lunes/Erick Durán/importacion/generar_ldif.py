#!/usr/bin/env python3
"""Valida el CSV y prepara LDIF; no modifica el servidor LDAP."""
import argparse
import base64
import csv
from pathlib import Path
import re
import sys

BASE = "dc=cordero,dc=arali,dc=test"
GRUPOS = {"ventas": 20000, "finanzas": 20001, "ti": 20002, "externos": 20003}
CAMPOS = ["usuario", "nombre", "apellido", "grupo", "uid", "origen", "estado"]
INTEGRANTES = {"ericka.cordero", "erick.duran"}
TALLER8 = {
    "ana.rojas": "ventas", "luis.mora": "ventas", "sofia.vargas": "ventas",
    "maria.castillo": "finanzas", "carlos.solis": "finanzas",
    "diego.araya": "ti", "elena.quesada": "ti", "pablo.jimenez": "externos",
}


def leer_validar(ruta):
    with Path(ruta).open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        if lector.fieldnames != CAMPOS:
            raise ValueError("Encabezado esperado: " + ",".join(CAMPOS))
        filas = list(lector)

    nombres, numeros = set(), set()
    for numero, fila in enumerate(filas, start=2):
        if None in fila or any(v is None for v in fila.values()):
            raise ValueError(f"Fila {numero}: numero incorrecto de columnas.")
        if any(not v.strip() or any(ord(c) < 32 for c in v) for v in fila.values()):
            raise ValueError(f"Fila {numero}: campos vacios o caracteres de control.")
        if any(v != v.strip() for v in fila.values()):
            raise ValueError(f"Fila {numero}: quitar espacios al inicio o final.")

        usuario = fila["usuario"]
        if not re.fullmatch(r"[a-z][a-z0-9._-]{0,30}", usuario):
            raise ValueError(f"Fila {numero}: usuario invalido.")
        if usuario in nombres:
            raise ValueError(f"Usuario duplicado: {usuario}.")
        nombres.add(usuario)

        if not re.fullmatch(r"[0-9]+", fila["uid"]):
            raise ValueError(f"Fila {numero}: UID debe ser un entero.")
        uid = int(fila["uid"])
        if not 20000 <= uid <= 60000 or uid in numeros:
            raise ValueError(f"Fila {numero}: UID repetido o fuera de rango.")
        numeros.add(uid)

        if fila["grupo"] not in GRUPOS:
            raise ValueError(f"Fila {numero}: grupo desconocido.")
        if fila["origen"] not in {"integrante", "taller8", "laboratorio"}:
            raise ValueError(f"Fila {numero}: origen desconocido.")
        if fila["estado"] not in {"alta", "baja"}:
            raise ValueError(f"Fila {numero}: estado desconocido.")
        if fila["origen"] == "taller8" and TALLER8.get(usuario) != fila["grupo"]:
            raise ValueError(f"Fila {numero}: cuenta o grupo distinto del Taller 8.")
        if usuario == "luis.mora" and fila["estado"] != "baja":
            raise ValueError("Luis Mora debe conservar su estado de baja.")
        if usuario in INTEGRANTES and (
            fila["grupo"] != "ti" or fila["origen"] != "integrante"
        ):
            raise ValueError("Ambos integrantes deben estar en TI.")
        if fila["origen"] == "integrante" and usuario not in INTEGRANTES:
            raise ValueError("Solo hay dos integrantes confirmados.")

    if not INTEGRANTES <= nombres:
        raise ValueError("Falta uno de los integrantes.")
    taller = {f["usuario"] for f in filas if f["origen"] == "taller8"}
    if taller != set(TALLER8):
        raise ValueError("Deben estar las ocho personas del Taller 8.")
    if len(filas) < 20:
        raise ValueError(f"Se requieren al menos 20 usuarios; hay {len(filas)}.")
    return filas


def atributo(clave, valor):
    # Conserva tildes y caracteres especiales en formato LDIF.
    valor = str(valor)
    if (not valor.isascii() or valor.startswith((" ", ":", "<"))
            or valor.endswith(" ") or any(ord(c) < 32 for c in valor)):
        codificado = base64.b64encode(valor.encode("utf-8")).decode("ascii")
        return f"{clave}:: {codificado}"
    return f"{clave}: {valor}"


def entrada(pares):
    return "\n".join(atributo(k, v) for k, v in pares) + "\n\n"


def generar(filas):
    estructura = "version: 1\n\n"
    for ou in ["people", "groups", "services", "policies", "sudoers"]:
        estructura += entrada([
            ("dn", f"ou={ou},{BASE}"),
            ("objectClass", "organizationalUnit"),
            ("ou", ou),
        ])

    usuarios = "version: 1\n\n"
    for f in filas:
        u = f["usuario"]
        usuarios += entrada([
            ("dn", f"uid={u},ou=people,{BASE}"),
            ("objectClass", "inetOrgPerson"),
            ("objectClass", "posixAccount"),
            ("uid", u),
            ("cn", f'{f["nombre"]} {f["apellido"]}'),
            ("givenName", f["nombre"]),
            ("sn", f["apellido"]),
            ("uidNumber", f["uid"]),
            ("gidNumber", GRUPOS[f["grupo"]]),
            ("homeDirectory", f"/home/{u}"),
            ("loginShell", "/usr/sbin/nologin" if f["estado"] == "baja" else "/bin/bash"),
            ("description", "estado=" + f["estado"]),
            # No permite autenticarse hasta asignar una clave privada.
            ("userPassword", "{CRYPT}!"),
        ])

    grupos = "version: 1\n\n"
    for grupo, gid in GRUPOS.items():
        pares = [
            ("dn", f"cn={grupo},ou=groups,{BASE}"),
            ("objectClass", "posixGroup"),
            ("cn", grupo),
            ("gidNumber", gid),
        ]
        pares += [
            ("memberUid", f["usuario"])
            for f in filas if f["grupo"] == grupo
        ]
        grupos += entrada(pares)

    return {
        "10-estructura.ldif": estructura,
        "20-usuarios.ldif": usuarios,
        "30-grupos.ldif": grupos,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--validar", action="store_true")
    parser.add_argument("--salida", type=Path, default=Path("generado"))
    args = parser.parse_args()

    try:
        filas = leer_validar(args.csv)
        if args.validar:
            print(f"CSV valido: {len(filas)} usuarios, 8 del Taller 8 y ambos integrantes en TI.")
            return 0

        archivos = generar(filas)
        args.salida.mkdir(parents=True, exist_ok=False)
        for nombre, contenido in archivos.items():
            (args.salida / nombre).write_text(contenido, encoding="utf-8")

        print(f"Preparados {len(archivos)} LDIF en {args.salida}.")
        print("No se ha cargado nada en LDAP.")
        print("Las cuentas todavia no tienen una clave utilizable.")
        return 0
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
