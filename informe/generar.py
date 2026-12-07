#!/usr/bin/python3
"""Genera el informe a partir del registro real de pruebas y la investigación."""
import html,io,json,re,sys
from pathlib import Path
from PIL import Image as PillowImage
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.units import cm
from reportlab.graphics.shapes import Drawing,Rect,Line,String,Polygon
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image,KeepTogether

root=Path(sys.argv[1])
evidence=root/'Evidencias'
result=json.loads((evidence/'resultados.json').read_text(encoding='utf-8-sig'))
docs=root/'docs'
target=root/'informe'/'ISW612_Trabajo3_Arali.pdf'
target.parent.mkdir(exist_ok=True)
ink=colors.HexColor('#10283c'); teal=colors.HexColor('#087b75'); light=colors.HexColor('#edf5f5'); gray=colors.HexColor('#46596a')
ss=getSampleStyleSheet()
ss.add(ParagraphStyle(name='BodyArali',fontName='Helvetica',fontSize=10,leading=15,textColor=ink,spaceAfter=8))
ss.add(ParagraphStyle(name='Cell',fontName='Helvetica',fontSize=8.6,leading=11,textColor=ink))
ss.add(ParagraphStyle(name='HeadCell',fontName='Helvetica-Bold',fontSize=8.8,leading=12,textColor=colors.white))
ss.add(ParagraphStyle(name='SectionArali',fontName='Helvetica-Bold',fontSize=20,leading=24,textColor=ink,spaceAfter=15))
ss.add(ParagraphStyle(name='SubArali',fontName='Helvetica-Bold',fontSize=12,leading=16,textColor=teal,spaceBefore=7,spaceAfter=5))
ss.add(ParagraphStyle(name='TitleArali',fontName='Helvetica-Bold',fontSize=36,leading=40,textColor=ink,spaceAfter=19))
ss.add(ParagraphStyle(name='Kicker',fontName='Helvetica-Bold',fontSize=10,leading=14,textColor=teal,spaceAfter=15))
for directory,regular,bold in ((Path('C:/Windows/Fonts'),'arial.ttf','arialbd.ttf'),(Path('/usr/share/fonts/truetype/dejavu'),'DejaVuSans.ttf','DejaVuSans-Bold.ttf')):
    if (directory/regular).is_file() and (directory/bold).is_file():
        pdfmetrics.registerFont(TTFont('AraliRegular',str(directory/regular)))
        pdfmetrics.registerFont(TTFont('AraliBold',str(directory/bold)))
        for name in ('BodyArali','Cell'):ss[name].fontName='AraliRegular'
        for name in ('SectionArali','SubArali','TitleArali','HeadCell','Kicker'):ss[name].fontName='AraliBold'
        break
story=[]

def markup(s):
    s=html.escape(s).replace('→','a')
    s=re.sub(r'`([^`]+)`',r'<font face="Courier">\1</font>',s)
    return re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link href="\2" color="#087b75">\1</link>',s)
def para(s,style='BodyArali'): return Paragraph(markup(s),ss[style])
def p(s,style='BodyArali'): story.append(para(s,style))
def h(s): p(s,'SectionArali')
def sub(s): p(s,'SubArali')
def table(rows,widths):
    t=Table([[para(str(x),'HeadCell' if i==0 else 'Cell') for x in r] for i,r in enumerate(rows)],widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),teal),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,light]),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),7),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,-1),(-1,-1),.5,teal)]))
    story.extend([t,Spacer(1,10)])

def footer(canvas,doc):
    canvas.setStrokeColor(teal);canvas.setLineWidth(.5);canvas.line(43,37,552,37)
    canvas.setFillColor(gray);canvas.setFont('Helvetica',8)
    canvas.drawString(43,24,'UTN · ISW-612 · Aralí Logística')
    canvas.drawRightString(552,24,f'7 de diciembre de 2026   /   {doc.page}')

def architecture():
    d=Drawing(507,160)
    d.add(Rect(0,2,507,155,rx=10,ry=10,fillColor=light,strokeColor=colors.HexColor('#b6d3d1')))
    d.add(String(15,139,'ARALI-INTERNA  /  192.168.56.0/24',fontName='Helvetica-Bold',fontSize=9,fillColor=teal))
    boxes=[(14,'pc01 · .30','SSSD / PAM','Egreso web filtrado'),(198,'app01 · .20','Panel y proxy TLS','SFTP /srv/arali'),(382,'dir01 · .10','OpenLDAP y CA','ppolicy y sudoRole')]
    for x,title,main,subline in boxes:
        d.add(Rect(x,61,111,63,rx=5,ry=5,fillColor=ink,strokeColor=None))
        for y,label,style in [(106,title,'Helvetica-Bold'),(90,main,'Helvetica'),(77,subline,'Helvetica')]:
            d.add(String(x+9,y,label,fontName=style,fontSize=9,fillColor=colors.white))
    for x1,x2,a,b in [(125,198,'443 / 2222','3128 TLS'),(309,382,'389','StartTLS')]:
        d.add(Line(x1,92,x2-4,92,strokeColor=teal,strokeWidth=1.2))
        d.add(Polygon([x2-7,96,x2,92,x2-7,88],fillColor=teal,strokeColor=None))
        d.add(String((x1+x2)/2,102,a,textAnchor='middle',fontSize=8,fillColor=ink))
        d.add(String((x1+x2)/2,76,b,textAnchor='middle',fontSize=8,fillColor=ink))
    d.add(Line(69,61,69,35,strokeColor=teal));d.add(Line(69,35,437,35,strokeColor=teal))
    d.add(Line(437,35,437,56,strokeColor=teal));d.add(Polygon([433,55,437,61,441,55],fillColor=teal,strokeColor=None))
    d.add(String(253,21,'pc01 también consulta dir01 por LDAP StartTLS en 389',textAnchor='middle',fontSize=8,fillColor=ink))
    return d

story.append(Spacer(1,1.0*cm))
p('UNIVERSIDAD TÉCNICA NACIONAL  /  ISW-612  /  TRABAJO 3','Kicker')
p('Directorio centralizado para Aralí Logística','TitleArali')
p('Ruta A · OpenLDAP en Ubuntu 24.04 LTS · cordero.arali.test','SubArali')
p('Realizado por Ericka Cordero Agüero y Erick Durán Sequeira.','SubArali')
p('Profesor: Marcos Castro.')
story.append(Spacer(1,12))
h('Arquitectura del laboratorio')
story.append(architecture());story.append(Spacer(1,12))
p('Los tres equipos comparten el segmento arali-interna 192.168.56.0/24. VirtualBox añade NAT para administración y servicios permitidos. Los reenvíos de Windows, limitados a 127.0.0.1, son 2223, 2224 y 2225 para las tres consolas SSH. El diagrama editable se entrega en docs/arquitectura.mmd.')
p('Las cuatro instantáneas previas se conservaron. Las bitácoras documentan el avance y el cierre asistido del 7 de diciembre.')
sub('Reparto de consultas y revisión')
table([['Responsable','Temas asignados'],
       ['Ericka Cordero Agüero','OpenLDAP, TLS y SSSD (R1–R3), contraseñas (R4), matriz de acceso y sudo (R5–R6).'],
       ['Erick Durán Sequeira','Archivos y SFTP (R7), Squid y firewall (R8–R9), panel web y auditoría (R10).'],
       ['Ambos integrantes','Revisión de evidencias e informe, y preparación de la demostración.']], [174,333])
p('La bitácora de IA conserva el registro de las consultas enviadas y el reparto de su revisión. El detalle por tema está en docs/reparto.md.')
story.append(PageBreak())
h('Instalación y alcance de red')
sub('dir01 · Directorio y políticas')
p('Se partió de OpenLDAP y de una CA propios. Se comprobaron la carga de 20 identidades y los cuatro grupos de departamento y se añadieron concesiones LDAP por equipo. Se reforzó TLS obligatorio, se conservó el overlay ppolicy y se cargaron los dos roles sudo desde el esquema oficial. Luis Mora conserva su identidad y tiene baja central permanente.')
sub('app01 · Servicios internos')
p('SSSD obtiene usuarios, grupos y sudo. OpenSSH atiende la terminal en 22 y un servicio independiente confinado atiende SFTP en 2222. Squid exige credenciales de LDAP y recibe la conexión inicial por TLS. Nginx publica la app Flask por HTTPS; Gunicorn queda en 127.0.0.1:8000.')
sub('pc01 · Cliente de pruebas')
p('SSSD resuelve identidades y PAM autentica por StartTLS. PAM crea el home al primer ingreso. El firewall permite LDAP, administración del segmento y aplicaciones de app01. El egreso web directo IPv4, IPv6 y QUIC se rechaza.')
table([['VM','TCP que el inventario local observó','Alcance e interpretación'],
       ['dir01','22, 389','SSH del laboratorio y LDAP StartTLS. No existe un servicio en 636.'],
       ['app01','22, 80, 443, 2222, 3128','80 es una escucha local de Nginx que el firewall bloquea desde la red interna. 2222 es SFTP y 3128 es proxy TLS.'],
       ['pc01','22, 80, 443','80 y 443 son escuchas heredadas y se bloquean para conexiones entrantes internas.']], [58,149,300])
p('Salidas de Nmap: Evidencias/nmap-dir01.txt, nmap-app01.txt y nmap-pc01.txt. Un sondeo local por la IP de la VM ve puertos que la política filtra desde otra VM. La primera ronda de rechazos activó Fail2ban; las comprobaciones de PAM y sudo se repitieron directamente en cada máquina.')
story.append(PageBreak())
h('Matriz y pruebas de aceptación')
table([['Grupo','dir01','app01','pc01'],['TI','Sí','Sí','Sí'],['Finanzas','No','Sí','Sí'],['Ventas','No','No','Sí'],['Externos','No','No','Sí']], [160,115,115,117])
names=['Consulta anónima desde pc01','Bind sin TLS y con StartTLS','Inicio LDAP y creación de home','Ventas y Finanzas en app01','Cinco intentos y cambio débil','Sudo de administración, soporte y Ventas','Acceso mediante Squid','Alta desde el panel','Traslado de Ventas a Finanzas','Baja central y archivos conservados']
rows=[['Nº','Prueba','Resultado registrado']]
for i,title in enumerate(names,1):
    status=result.get(str(i),{})
    rows.append([i,title,status.get('estado','SIN EVIDENCIA')])
table(rows,[34,290,183])
p('La evidencia detallada, con los controles aprobados y los resultados adversos, está en Evidencias/RESULTADOS.md y sus archivos enlazados. Los PCAP de la prueba 02 se conservaron en capturas/. La captura sin TLS utiliza un marcador de prueba ficticio.')
p('La prueba SFTP verificó lectura, escritura y denegación para cuatro personas representativas. El horario se verificó con el mismo ACL en un proceso Squid temporal en UTC: la cuenta de prueba pasó de 403 en Ventas a 200 en Finanzas. El proxy habitual conservó la zona de Costa Rica.')
story.append(PageBreak())
h('Investigación y decisiones')
lines=(docs/'investigacion.md').read_text(encoding='utf-8-sig').splitlines()[1:]
i=0
while i<len(lines):
    line=lines[i].strip()
    if line.startswith('## '):
        if line[3:] in ('Qué viaja por la red','Disponibilidad y compromiso'):
            story.append(PageBreak()); h(line[3:])
        elif line[3:]=='Del Taller 8 al directorio':
            story.append(PageBreak()); h(line[3:])
        else: sub(line[3:])
    elif line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].startswith('|'):
            values=[x.strip() for x in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-+:?',x) for x in values): rows.append(values)
            i+=1
        table(rows,[96,137,137,137] if len(rows[0])==4 else [104,205,198]);continue
    elif line and not line.startswith('**Realizado por'):p(line.removeprefix('- '))
    i+=1

sub('Incidentes resueltos y trabajo efectuado')
p('Squid devolvía errores de resolución hasta que se permitió en nftables el DNS asignado por la red NAT. Se comprobaron los puertos mediante Nmap y se separó el acceso SFTP del login interactivo. Se preservó la protección de Fail2ban. El README documenta el procedimiento de reproducción y la bitácora registra qué se verificó en vivo.')
for node in ('dir01','app01','pc01'):
    path=evidence/(node+'-consola.png')
    if path.exists():
        story.append(PageBreak()); h(node+' · Consola de VirtualBox')
        p('Captura original en Evidencias/'+node+'-consola.png. La vista del informe recorta el espacio en blanco de la consola para facilitar la lectura.')
        png=PillowImage.open(path).convert('RGB')
        xy=png.getbbox()
        if xy:
            x0,y0,x1,y1=xy; png=png.crop((max(0,x0-12),max(0,y0-12),min(png.width,x1+12),min(png.height,y1+12)))
        data=io.BytesIO(); png.save(data,format='PNG'); data.seek(0)
        story.append(Image(data,width=505,height=520,kind='proportional',hAlign='LEFT'))

SimpleDocTemplate(str(target),pagesize=(595.3,841.9),leftMargin=43,rightMargin=44,topMargin=47,bottomMargin=52,
    title='Directorio centralizado para Aralí Logística',author='Ericka Cordero Agüero y Erick Durán Sequeira').build(story,onFirstPage=footer,onLaterPages=footer)
print(target)
