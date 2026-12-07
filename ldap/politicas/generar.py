from pathlib import Path
import base64
import csv
import re

base = "dc=cordero,dc=arali,dc=test"
carpeta = Path(__file__).resolve().parent
csv_path = Path.home() / "trabajo3/importacion/usuarios.csv"

with csv_path.open(encoding="utf-8-sig", newline="") as archivo:
    filas = list(csv.DictReader(archivo))

if len(filas) != 20:
    raise SystemExit("Detenido: se esperaban las 20 cuentas del CSV.")

usuarios = [fila["usuario"] for fila in filas]
if len(set(usuarios)) != len(usuarios):
    raise SystemExit("Detenido: hay usuarios repetidos.")

for fila in filas:
    if not re.fullmatch(r"[a-z][a-z0-9._-]*", fila["usuario"]):
        raise SystemExit("Detenido: nombre de usuario no valido.")
    if fila["grupo"] not in {"ti", "ventas", "finanzas", "externos"}:
        raise SystemExit("Detenido: grupo no reconocido.")

calidad = """minQuality 3
checkRDN 1
checkAttributes uid
useCracklib 0
maxConsecutivePerClass 0
class-upperCase ABCDEFGHIJKLMNOPQRSTUVWXYZ 1 1 0
class-lowerCase abcdefghijklmnopqrstuvwxyz 1 1 0
class-digit 0123456789 1 1 0
"""
argumento = base64.b64encode(calidad.encode()).decode()

archivos = {
    "01-modulo.ldif": """dn: cn=module{0},cn=config
changetype: modify
add: olcModuleLoad
olcModuleLoad: ppolicy
""",
    "02-proteger-historial.ldif": """dn: olcDatabase={1}mdb,cn=config
changetype: modify
add: olcAccess
olcAccess: {1}to attrs=pwdHistory by * none
""",
}

politicas = []
for nombre, longitud, dias in [
    ("general", 12, 90),
    ("ti", 16, 60),
    ("servicios", 32, 0),
]:
    humana = nombre != "servicios"
    lineas = [
        f"dn: cn={nombre},ou=policies,{base}",
        "objectClass: top",
        "objectClass: organizationalRole",
        "objectClass: pwdPolicy",
        "objectClass: pwdPolicyChecker",
        f"cn: {nombre}",
        "pwdAttribute: userPassword",
        "pwdCheckQuality: 2",
        f"pwdMinLength: {longitud}",
        f"pwdMinAge: {86400 if humana else 0}",
        f"pwdMaxAge: {dias * 86400}",
        "pwdInHistory: 5",
        "pwdExpireWarning: 604800",
        "pwdGraceAuthnLimit: 0",
        "pwdLockout: TRUE",
        "pwdMaxFailure: 5",
        "pwdFailureCountInterval: 900",
        "pwdLockoutDuration: 900",
        "pwdAllowUserChange: TRUE",
        "pwdSafeModify: FALSE",
        f"pwdMustChange: {'TRUE' if humana else 'FALSE'}",
        f"pwdUseCheckModule: {'TRUE' if humana else 'FALSE'}",
    ]
    if humana:
        lineas.append(f"pwdCheckModuleArg:: {argumento}")
    politicas.append("\n".join(lineas))

archivos["03-politicas.ldif"] = "\n\n".join(politicas) + "\n"

asignaciones = []
for fila in filas:
    nombre = "ti" if fila["grupo"] == "ti" else "general"
    asignaciones.append(
        f"dn: uid={fila['usuario']},ou=people,{base}\n"
        "changetype: modify\n"
        "replace: pwdPolicySubentry\n"
        f"pwdPolicySubentry: cn={nombre},ou=policies,{base}\n"
    )

asignaciones.append(
    f"dn: cn=lector-sssd,ou=services,{base}\n"
    "changetype: modify\n"
    "replace: pwdPolicySubentry\n"
    f"pwdPolicySubentry: cn=servicios,ou=policies,{base}\n"
)
archivos["04-asignaciones.ldif"] = "\n".join(asignaciones)

archivos["05-overlay.ldif"] = f"""dn: olcOverlay=ppolicy,olcDatabase={{1}}mdb,cn=config
objectClass: top
objectClass: olcOverlayConfig
objectClass: olcPPolicyConfig
olcOverlay: ppolicy
olcPPolicyDefault: cn=general,ou=policies,{base}
olcPPolicyHashCleartext: TRUE
olcPPolicyUseLockout: TRUE
olcPPolicyCheckModule: /usr/lib/ldap/ppm.so
"""

for nombre, contenido in archivos.items():
    (carpeta / nombre).write_text(contenido, encoding="utf-8")

(carpeta / "calidad-ppm.txt").write_text(calidad, encoding="utf-8")

print("Preparados cinco LDIF y la configuracion de calidad.")
print("Politicas asignadas en el archivo: 20 personas y lector-sssd.")
print("Todavia no se han aplicado cambios al directorio.")
