"""Local-only V4 HTTP server using Python standard library, read-only SQLite."""
from contextlib import closing
import json
import os
import sqlite3
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, unquote
import hashlib
import uuid
import sys

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
DB=Path(os.environ.get('FHL_V4_DB',str(ROOT/'database'/'finanzas.db'))).resolve()
TABLES={'cuentas','movimientos','presupuestos','reglas_flujo','eventos_flujo','inversiones','precios','compras','compra_items','documentos','conciliaciones_saldo','puntos_saldo','tasas_cambio','activos_apertura','pasivos_apertura','pagos_compra','historial','catalogos','orden_eventos_saldo'}

def rows(table):
    if table not in TABLES:raise KeyError('Tabla no autorizada')
    if not DB.is_file():raise FileNotFoundError('No se encontro SQLite')
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as con:
        con.row_factory=sqlite3.Row
        con.execute('PRAGMA query_only=ON')
        exists=con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone()
        return [dict(r) for r in con.execute('SELECT * FROM "'+table+'" LIMIT 500')] if exists else []

def summary():
    a=rows('cuentas');m=rows('movimientos');b=rows('presupuestos');i=rows('inversiones')
    by={}
    for account in a:
        cur=str(account.get('moneda') or 'SIN_MONEDA')
        item=by.setdefault(cur,{'cuentas':0,'saldo_inicial':0.0})
        item['cuentas']+=1;item['saldo_inicial']+=float(account.get('saldo_inicial') or 0)
    return {'cuentas':len(a),'movimientos':len(m),'presupuestos':len(b),'inversiones':len(i),'por_moneda':by,'advertencia':'Los saldos son iniciales; no representan saldos conciliados actuales.'}

def bootstrap():
    accounts=rows('cuentas');budgets=rows('presupuestos')
    # Preserve original V4 array contracts, but source from SQLite.
    # Do not mix currencies in the account total.
    currencies={str(a.get('moneda') or 'COP') for a in accounts}
    account_rows=[]
    for a in accounts:
        if len(currencies)>1:
            # Prevent the original V4 aggregate from presenting mixed currencies as COP.
            amount=0
        else:
            amount=float(a.get('saldo_inicial') or 0)
        account_rows.append([str(a.get('propietario') or 'Sin titular'),str(a.get('nombre') or 'Cuenta'),amount])
    item_rows=[]
    for r in budgets:
        typ=str(r.get('tipo') or 'Gasto').title()
        value=r.get('presupuesto_mensual') or r.get('monto') or 0
        try:value=float(value)
        except (TypeError,ValueError):value=0
        item_rows.append([typ,str(r.get('rubro') or r.get('subcategoria') or 'Sin rubro'),str(r.get('categoria') or r.get('grupo') or 'Sin categoría'),value,str(r.get('frecuencia') or 'Mensual'),(str(r.get('vigencia'))+'-01-15' if len(str(r.get('vigencia') or ''))==4 else str(r.get('vigencia') or '2027-01-15')),str(r.get('propietario') or 'Sin titular')])
    owners=sorted({x[0] for x in account_rows}|{x[6] for x in item_rows})
    cats=sorted({x[2] for x in item_rows})
    return {'accounts':account_rows,'items':item_rows,'owners':owners,'catalogos':{'personas':owners,'categorias':cats},'monedas':sorted(currencies),'advertencia':'Valores del presupuesto y saldos iniciales; no representan saldos actuales conciliados.'}

# Only direct, non-derived fields. Computed balances and accounting identifiers are protected.
EDITABLE={
 'cuentas':{'propietario','entidad','nombre','tipo','saldo_inicial','fecha_saldo','moneda','incluir_patrimonio','estado'},
 'presupuestos':{'propietario','tipo','grupo','rubro','esencialidad','frecuencia','monto','presupuesto_mensual','presupuesto_anual','categoria','subcategoria','vigencia'},
 'inversiones':{'nombre','propietario','capital_aportado','valor_actual','moneda'},
 'precios':{'producto_normalizado','precio_total','precio_comparable','comercio'},
 'reglas_flujo':{'concepto','naturaleza','valor_esperado','frecuencia','persona'},
 'eventos_flujo':{'concepto','valor_proyectado','fecha_proyectada','estado'},
}
NUMERIC={'saldo_inicial','monto','presupuesto_mensual','presupuesto_anual','capital_aportado','valor_actual','precio_total','precio_comparable','valor_esperado','valor_proyectado'}

def editable_schema(table):
    if table not in EDITABLE:raise ValueError('Tabla no habilitada para edicion directa')
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as con:
        cols={r[1]:r[2] for r in con.execute('PRAGMA table_info("'+table+'")')}
    return {k:cols[k] for k in EDITABLE[table] if k in cols}

def edit_batch(table,updates):
    if os.environ.get('FHL_V4_DEMO')!='1' or DB.name!='demo_temporal.db':
        raise PermissionError('Solo se permite editar la base de demostracion')
    schema=editable_schema(table)
    if not isinstance(updates,list) or not updates or len(updates)>100:raise ValueError('Lote invalido')
    prepared=[]
    for entry in updates:
        if not isinstance(entry,dict) or not isinstance(entry.get('changes'),dict):raise ValueError('Formato invalido')
        rowid=entry.get('id');changes=entry['changes'];previous=entry.get('previous')
        if not isinstance(rowid,int) or not changes or not set(changes).issubset(schema) or not isinstance(previous,dict):raise ValueError('Campos no autorizados')
        converted={}
        for key,value in changes.items():
            if isinstance(value,(list,dict)) or value is None:raise ValueError('Valor invalido')
            if key in NUMERIC:
                try:value=float(value)
                except (ValueError,TypeError):raise ValueError('Numero invalido')
                import math
                if not math.isfinite(value) or value<0:raise ValueError('Numero fuera de rango')
            else:
                value=str(value).strip()
                if len(value)>500:raise ValueError('Texto demasiado largo')
            converted[key]=value
        prepared.append((rowid,converted,previous))
    with closing(sqlite3.connect(DB)) as con:
        con.row_factory=sqlite3.Row
        con.execute('BEGIN IMMEDIATE')
        for rowid,changes,previous in prepared:
            current=con.execute('SELECT * FROM "'+table+'" WHERE id=?',(rowid,)).fetchone()
            if current is None:raise ValueError('Registro inexistente')
            for field in changes:
                if field not in previous:raise ValueError('Falta valor original')
                if str(current[field] if current[field] is not None else '')!=str(previous[field] if previous[field] is not None else ''):
                    raise ValueError('Registro modificado por otro proceso; recargue')
            keys=list(changes)
            con.execute('UPDATE "'+table+'" SET '+','.join('"'+k+'"=?' for k in keys)+' WHERE id=?',[changes[k] for k in keys]+[rowid])
        con.commit()
    return {'guardados':len(prepared),'tabla':table}


class Handler(BaseHTTPRequestHandler):
    def respond(self,status,payload,content_type='application/json; charset=utf-8'):
        data=(json.dumps(payload,ensure_ascii=False,default=str).encode('utf-8') if not isinstance(payload,bytes) else payload)
        self.send_response(status);self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
    def do_GET(self):
        path=unquote(urlsplit(self.path).path)
        try:
            if path=='/':return self.respond(200,(ROOT/'v4.html').read_bytes(),'text/html; charset=utf-8')
            if path=='/recurrentes_v4.js':return self.respond(200,(ROOT/'recurrentes_v4.js').read_bytes(),'text/javascript; charset=utf-8')
            if path=='/inversiones_filtros.js':return self.respond(200,(ROOT/'inversiones_filtros.js').read_bytes(),'text/javascript; charset=utf-8')
            if path=='/centro_v4.js':return self.respond(200,(ROOT/'centro_v4.js').read_bytes(),'text/javascript; charset=utf-8')
            if path=='/edicion_inline.js':return self.respond(200,(ROOT/'edicion_inline.js').read_bytes(),'text/javascript; charset=utf-8')
            if path=='/api/health':return self.respond(200,{'estado':'ok','base_disponible':DB.is_file(),'modo':'demo editable' if os.environ.get('FHL_V4_DEMO')=='1' else 'solo lectura'})
            if path=='/api/resumen':return self.respond(200,summary())
            if path=='/api/centro/prompt':
                from backend.centro import prompt
                return self.respond(200,{'prompt':prompt()})
            if path=='/api/centro/perfiles':
                from backend.centro import profiles
                return self.respond(200,{'perfiles':profiles()})
            if path=='/api/v4/bootstrap':return self.respond(200,bootstrap())
            if path=='/api/recurrentes/sugerencias':
                from backend.recurrentes import suggestions
                return self.respond(200,{'umbral_pct':5,'sugerencias':suggestions(rows('reglas_flujo'),rows('eventos_flujo'))})
            if path.startswith('/api/demo/esquema/'):
                try:return self.respond(200,{'columnas':editable_schema(path.split('/')[-1])})
                except ValueError:return self.respond(404,{'error':'No editable'})
            if path=='/api/catalogos':
                a=rows('cuentas');b=rows('presupuestos')
                unique=lambda data,key:sorted({str(r[key]) for r in data if r.get(key) is not None})
                return self.respond(200,{'cuentas':unique(a,'nombre'),'personas':unique(a,'propietario'),'categorias':unique(b,'categoria'),'subcategorias':unique(b,'subcategoria'),'monedas':unique(a,'moneda')})
            if path.startswith('/api/tabla/'):
                table=path[len('/api/tabla/'):]
                return self.respond(200,{'tabla':table,'registros':rows(table)})
            return self.respond(404,{'error':'No encontrado'})
        except KeyError:return self.respond(404,{'error':'Tabla no autorizada'})
        except FileNotFoundError:return self.respond(503,{'error':'Base SQLite no disponible'})
        except Exception as exc:
            self.log_error('Consulta fallida: %s',type(exc).__name__)
            return self.respond(500,{'error':'Consulta no disponible'})
    def do_POST(self):
        path=urlsplit(self.path).path
        if os.environ.get('FHL_V4_DEMO')!='1':return self.respond(405,{'error':'Solo lectura'})
        if path=='/api/centro/documento':
            try:
                from backend.centro import extract_document,match_profile
                size=int(self.headers.get('Content-Length','0'))
                if size<1 or size>8_000_000:return self.respond(413,{'error':'Documento vacío o mayor a 8 MB'})
                filename=self.headers.get('X-Filename','documento.pdf')
                if Path(filename).suffix.lower() not in ('.pdf','.txt','.csv','.png','.jpg','.jpeg','.webp'):
                    return self.respond(415,{'error':'Formato no disponible. PDF, TXT o CSV.'})
                password=self.headers.get('X-Document-Password','')
                if len(password)>200:return self.respond(400,{'error':'Contraseña demasiado larga'})
                data=self.rfile.read(size)
                result=extract_document(data,filename,password)
                if result['estado']=='pendiente_revision':
                    result['perfil_sugerido']=match_profile(result.get('texto',''),filename)
                    result['consolidados']=0
                return self.respond(200,result)
            except Exception:return self.respond(400,{'error':'No se pudo interpretar el documento'})
        if path=='/api/centro/whatsapp':
            try:
                from backend.centro import parse_whatsapp
                size=int(self.headers.get('Content-Length','0'))
                if size<1 or size>100000:return self.respond(413,{'error':'Texto demasiado largo'})
                body=json.loads(self.rfile.read(size))
                return self.respond(200,parse_whatsapp(str(body.get('texto',''))))
            except Exception:return self.respond(400,{'error':'Texto no válido'})
        if path=='/api/centro/perfil':
            try:
                from backend.centro import save_profile
                size=int(self.headers.get('Content-Length','0'))
                if size<1 or size>12000:return self.respond(413,{'error':'Perfil demasiado grande'})
                return self.respond(200,save_profile(json.loads(self.rfile.read(size))))
            except (ValueError,sqlite3.IntegrityError) as exc:return self.respond(409,{'error':str(exc)})
            except Exception:return self.respond(400,{'error':'Perfil no válido'})
        if path=='/api/demo/editar-lote':
            try:
                size=int(self.headers.get('Content-Length','0'))
                if size<1 or size>150000:return self.respond(413,{'error':'Solicitud demasiado grande'})
                body=json.loads(self.rfile.read(size))
                return self.respond(200,edit_batch(body.get('tabla'),body.get('cambios')))
            except (ValueError,TypeError,PermissionError) as exc:
                return self.respond(409,{'error':str(exc)})
            except (sqlite3.Error,KeyError):return self.respond(409,{'error':'No se pudo completar el lote; sin cambios'})
        return self.respond(404,{'error':'Operacion no disponible'})
    def do_PUT(self):return self.respond(405,{'error':'Solo lectura'})
    def do_DELETE(self):return self.respond(405,{'error':'Solo lectura'})

def serve(port):
    server=ThreadingHTTPServer(('127.0.0.1',int(port)),Handler)
    print('Servidor V4 local, solo lectura, puerto',port,flush=True)
    try:server.serve_forever()
    finally:server.server_close()
if __name__=='__main__':
    import sys
    serve(int(sys.argv[1]))
