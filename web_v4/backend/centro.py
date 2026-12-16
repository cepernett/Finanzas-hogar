"""V4 Center of Information, demo-only. No production writes or password persistence."""
from contextlib import closing
import hashlib,io,json,sqlite3,base64
from pathlib import Path
from . import servidor_local as server

TYPES={'#GASTO','#INGRESO','#TRANSFERENCIA','#REEMBOLSO','#INGRESO_ESPERADO','#GASTO_ESPERADO','#COMPRA','#SALDO'}
def parse_whatsapp(text):
    good=[];bad=[]
    for n,line in enumerate(text.splitlines(),1):
        line=line.strip()
        if not line:continue
        tag=line.split(maxsplit=1)[0].upper()
        if tag not in TYPES:bad.append({'linea':n,'motivo':'Tipo no reconocido','texto':line[:150]});continue
        fields=[x.strip() for x in line.split('|')]
        if len(fields)<3:bad.append({'linea':n,'motivo':'Campos incompletos','texto':line[:150]});continue
        good.append({'linea':n,'tipo':tag,'campos':fields,'estado':'pendiente_revision'})
    return {'interpretados':good,'errores':bad,'consolidados':0}

def profiles():
    with closing(sqlite3.connect(server.DB)) as db:
        db.execute('CREATE TABLE IF NOT EXISTS perfiles_demo (id INTEGER PRIMARY KEY,nombre TEXT NOT NULL UNIQUE,entidad TEXT,patron TEXT,activo INTEGER DEFAULT 1,ejemplo TEXT)')
        db.commit()
        return [dict(zip(['id','nombre','entidad','patron','activo','ejemplo'],r)) for r in db.execute('SELECT id,nombre,entidad,patron,activo,ejemplo FROM perfiles_demo ORDER BY nombre')]

def save_profile(data):
    if not isinstance(data,dict):raise ValueError('Formato inválido')
    name=str(data.get('nombre','')).strip();entity=str(data.get('entidad','')).strip();pattern=str(data.get('patron','')).strip();example=str(data.get('ejemplo','')).strip()
    if not name or len(name)>80 or len(entity)>80 or len(pattern)>100 or len(example)>5000:raise ValueError('Perfil incompleto o demasiado largo')
    if data.get('id') is not None and not isinstance(data['id'],int):raise ValueError('ID inválido')
    with closing(sqlite3.connect(server.DB)) as db:
        db.execute('CREATE TABLE IF NOT EXISTS perfiles_demo (id INTEGER PRIMARY KEY,nombre TEXT NOT NULL UNIQUE,entidad TEXT,patron TEXT,activo INTEGER DEFAULT 1,ejemplo TEXT)')
        if data.get('id'):
            cur=db.execute('UPDATE perfiles_demo SET nombre=?,entidad=?,patron=?,activo=?,ejemplo=? WHERE id=?',(name,entity,pattern,int(bool(data.get('activo',True))),example,data['id']))
            if cur.rowcount!=1:raise ValueError('Perfil inexistente')
        else:db.execute('INSERT INTO perfiles_demo(nombre,entidad,patron,activo,ejemplo) VALUES(?,?,?,?,?)',(name,entity,pattern,int(bool(data.get('activo',True))),example))
        db.commit()
    return {'guardado':True}

def extract_document(data,filename,password=''):
    suffix=Path(filename).suffix.lower()
    if suffix=='.pdf':
        try:import fitz
        except ImportError:return {'estado':'dependencia_pdf_faltante','mensaje':'PyMuPDF no está instalado en este entorno.'}
        try:
            doc=fitz.open(stream=data,filetype='pdf')
            if doc.needs_pass:
                if not password:return {'estado':'requiere_contrasena'}
                if not doc.authenticate(password):return {'estado':'contrasena_incorrecta'}
            text='\n'.join(page.get_text() for page in list(doc)[:12]);pages=len(doc)
            preview=doc.tobytes(encryption=0) if password else data
            doc.close()
            return {'estado':'pendiente_revision','texto':text[:12000],'paginas':pages,'preview_mime':'application/pdf','preview_b64':base64.b64encode(preview).decode('ascii')}
        except Exception:return {'estado':'documento_invalido'}
    if suffix in ('.png','.jpg','.jpeg','.webp'):
        mime={' .png':'image/png'}.get(' '+suffix,{' .jpg':'image/jpeg',' .jpeg':'image/jpeg',' .webp':'image/webp'}.get(' '+suffix,'image/png'))
        return {'estado':'pendiente_revision','texto':'Imagen recibida; OCR no disponible en esta versión.','preview_mime':mime,'preview_b64':base64.b64encode(data).decode('ascii')}
    if suffix in ('.txt','.csv'):
        return {'estado':'pendiente_revision','texto':data.decode('utf-8-sig',errors='replace')[:12000]}
    return {'estado':'formato_no_compatible','mensaje':'Esta versión admite PDF, TXT y CSV. Excel e imágenes siguen pendientes.'}

def match_profile(text,filename):
    found=[]
    for p in profiles():
        if not p['activo']:continue
        token=(p['patron'] or '').lower().strip()
        if token and (token in text.lower() or token in filename.lower()):found.append(p)
    return found[0]['nombre'] if len(found)==1 else None

def prompt():
    a=server.rows('cuentas');b=server.rows('presupuestos')
    def vals(rows,*keys):return ', '.join(sorted({str(r[k]) for r in rows for k in keys if r.get(k)})) or '(sin configurar)'
    return '\n'.join([
      'PROMPT ÚNICO FINANZAS FAMILIARES - COMPRAS Y MOVIMIENTOS',
      'No inventes datos. Usa exactamente las opciones de los catálogos disponibles.',
      'Cuentas y medios de pago: '+vals(a,'nombre'),
      'Titulares: '+vals(a,'propietario'),
      'Monedas: '+vals(a,'moneda'),
      'Categorías: '+vals(b,'categoria','grupo'),
      'Subcategorías: '+vals(b,'subcategoria','rubro'),
      'TIPOS: #GASTO | #INGRESO | #TRANSFERENCIA | #REEMBOLSO | #INGRESO_ESPERADO | #GASTO_ESPERADO | #COMPRA | #SALDO',
      'Para movimientos: #TIPO FECHA | CUENTA | VALOR | CATEGORIA | SUBCATEGORIA | DESCRIPCION | PERSONA | ENTIDAD.',
      'Para transferencias: #TRANSFERENCIA FECHA | CUENTA_ORIGEN | CUENTA_DESTINO | VALOR | DESCRIPCION | PERSONA.',
      'Para compras detalladas: #COMPRA, #PRODUCTO y #PAGO con fecha, comercio, producto, cantidad, precio, cuenta y titular.',
        'VALIDACIÓN OBLIGATORIA DE COMPRA: suma cantidad × precio unitario de cada producto y concilia con el subtotal y total de factura.',
        'Si hay impuestos, servicio o propina, identifica cada importe y distribúyelo proporcionalmente entre los productos según su subtotal, usando precisión decimal.',
        'Ajusta la diferencia de redondeo en el último producto para que la suma de costos asignados coincida EXACTAMENTE con el total pagado.',
        'Si el total, impuestos o propina no cuadran, devuelve PENDIENTE_REVISION; nunca inventes productos ni importes.',
      'Transferencias internas requieren dos cuentas registradas; una cuenta externa requiere revisión y clasificación económica.',
      '#SALDO indica una observación para conciliación, nunca un ingreso o gasto.',
      'Los movimientos esperados no afectan los saldos reales.',
      'Si falta un campo, usa PENDIENTE_REVISION. No afirmes que un movimiento está guardado.',
    ])
