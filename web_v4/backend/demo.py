"""Disposable synthetic database for visual and interaction testing only."""
from contextlib import closing
import sqlite3
from pathlib import Path
from datetime import date,timedelta

def create(path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():path.unlink()
    with closing(sqlite3.connect(path)) as db:
        db.executescript('''
        CREATE TABLE cuentas(id INTEGER PRIMARY KEY,propietario TEXT,entidad TEXT,nombre TEXT,tipo TEXT,saldo_inicial REAL,fecha_saldo TEXT,moneda TEXT,incluir_patrimonio INTEGER,estado TEXT);
        CREATE TABLE presupuestos(id INTEGER PRIMARY KEY,tipo TEXT,grupo TEXT,rubro TEXT,esencialidad TEXT,frecuencia TEXT,monto REAL,presupuesto_mensual REAL,presupuesto_anual REAL,categoria TEXT,subcategoria TEXT,vigencia TEXT,propietario TEXT);
        CREATE TABLE movimientos(id TEXT PRIMARY KEY,documento_id TEXT,hash_registro TEXT UNIQUE,fecha_original TEXT,fecha_normalizada TEXT,descripcion TEXT,cuenta TEXT,cuenta_destino TEXT,propietario TEXT,entidad TEXT,valor REAL,saldo REAL,tipo TEXT,categoria TEXT,subcategoria TEXT,estado TEXT,observaciones TEXT,origen TEXT);
        CREATE TABLE documentos(id TEXT PRIMARY KEY,hash TEXT UNIQUE,nombre TEXT,tipo TEXT,perfil TEXT,propietario TEXT,entidad TEXT,fecha_documento TEXT,fecha_carga TEXT,filas INT,estado TEXT);
        CREATE TABLE inversiones(id INTEGER PRIMARY KEY,nombre TEXT,propietario TEXT,capital_aportado REAL,valor_actual REAL,moneda TEXT);
        CREATE TABLE precios(id INTEGER PRIMARY KEY,producto_normalizado TEXT,precio_total REAL,precio_comparable REAL,comercio TEXT);
        CREATE TABLE reglas_flujo(id INTEGER PRIMARY KEY,concepto TEXT,naturaleza TEXT,valor_esperado REAL,frecuencia TEXT,persona TEXT);
        CREATE TABLE eventos_flujo(id TEXT PRIMARY KEY,concepto TEXT,valor_proyectado REAL,fecha_proyectada TEXT,estado TEXT);
        ''')
        db.executemany('INSERT INTO cuentas VALUES (?,?,?,?,?,?,?,?,?,?)',[
          (1,'Persona A','Banco de prueba','Cuenta corriente','Cuenta',4200000,'2026-12-01','COP',1,'activa'),
          (2,'Persona B','Banco de prueba','Cuenta de ahorros','Cuenta',3100000,'2026-12-01','COP',1,'activa'),
          (3,'Persona A','Billetera ficticia','Billetera','Billetera',650000,'2026-12-01','COP',1,'activa')])
        categories=[('Gasto','Hogar','Arriendo',2350000),('Gasto','Alimentación','Mercado',850000),('Gasto','Transporte','Movilidad',320000),('Gasto','Servicios','Servicios públicos',280000),('Ingreso','Ingresos','Salario',7200000),('Ahorro','Ahorro','Reserva',500000),('Inversión','Inversiones','ETF',350000)]
        for i,(typ,cat,sub,value) in enumerate(categories,1):
            db.execute('INSERT INTO presupuestos VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',(i,typ,cat,sub,'Necesario','Mensual',value,value,value*12,cat,sub,'2026','Persona A' if i%2 else 'Persona B'))
        today=date(2026,12,15)
        rows=[]
        for i in range(1,25):
            day=today-timedelta(days=(i-1)%28)
            typ='ingreso' if i%6==0 else 'gasto'
            cat='Ingresos' if typ=='ingreso' else ['Alimentación','Hogar','Transporte','Servicios'][i%4]
            val=3200000 if typ=='ingreso' else [48000,175000,89000,120000][i%4]
            rows.append((f'DEMO-{i}',None,f'DEMO-HASH-{i}',str(day),str(day),f'Movimiento ficticio {i}', ['Cuenta corriente','Cuenta de ahorros','Billetera'][i%3],None,['Persona A','Persona B'][i%2],'Entidad de prueba',val,0,typ,cat,'General','confirmado','','DEMO'))
        db.executemany('INSERT INTO movimientos VALUES ('+','.join('?'*18)+')',rows)
        db.executemany('INSERT INTO inversiones VALUES (?,?,?,?,?,?)',[(1,'Fondo de prueba','Persona A',2500000,2800000,'COP'),(2,'ETF ficticio','Persona B',1200000,1320000,'COP')])
        db.executemany('INSERT INTO precios VALUES (?,?,?,?,?)',[(1,'Arroz',12000,4000,'Tienda A'),(2,'Arroz',11000,3667,'Tienda B'),(3,'Leche',5500,5500,'Tienda A')])
        db.executemany('INSERT INTO reglas_flujo VALUES (?,?,?,?,?,?)',[(1,'Salario','ingreso',7200000,'Mensual','Persona A'),(2,'Arriendo','gasto',2350000,'Mensual','Persona B'),(3,'Internet','gasto',100000,'Mensual','Persona A'),(4,'Seguro','gasto',220000,'Mensual','Persona B')])
        db.executemany('INSERT INTO eventos_flujo VALUES (?,?,?,?,?)',[('EV1','Salario',7200000,'2026-12-30','esperado'),('EV2','Arriendo',2350000,'2026-12-20','esperado'),('EV3','Internet',108000,'2026-12-22','esperado'),('EV4','Seguro',220000,'2027-01-05','esperado')])
        db.commit()
    return path
