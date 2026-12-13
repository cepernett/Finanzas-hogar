"""HU-014: validation and atomic persistence for financial intake."""
import hashlib
import json
import math
import sqlite3
from datetime import date
from uuid import uuid4

TAGS={'#GASTO':'gasto','#INGRESO':'ingreso','#REEMBOLSO':'reembolso','#TRANSFERENCIA':'transferencia','#INGRESO_ESPERADO':'ingreso_esperado','#GASTO_ESPERADO':'gasto_esperado'}

def fingerprint(parts):
    return hashlib.sha256(json.dumps(parts,ensure_ascii=False,sort_keys=True,default=str).encode('utf-8')).hexdigest()

def account_names(connection):
    return {str(x[0]).strip() for x in connection.execute('SELECT nombre FROM cuentas') if x[0]}

def validate_movement(row, accounts):
    issues=[]
    value=row.get('valor')
    try:
        value=float(value)
        if not math.isfinite(value) or value==0:issues.append('Valor invalido')
    except (ValueError,TypeError):issues.append('Valor invalido')
    try:date.fromisoformat(str(row.get('fecha_normalizada','')))
    except ValueError:issues.append('Fecha invalida')
    if not str(row.get('descripcion','')).strip():issues.append('Descripcion obligatoria')
    typ=str(row.get('tipo','')).lower()
    origin=str(row.get('cuenta','')).strip();dest=str(row.get('cuenta_destino','')).strip()
    if typ=='transferencia':
        if origin and dest and origin==dest:issues.append('Origen y destino iguales')
        if not (origin in accounts or dest in accounts):issues.append('Ninguna cuenta registrada')
        if not (origin in accounts and dest in accounts):issues.append('Transferencia externa: clasificacion economica pendiente')
    elif typ not in ('ingreso_esperado','gasto_esperado') and origin not in accounts:
        issues.append('Cuenta no registrada')
    if typ in ('ingreso','gasto','reembolso') and (not str(row.get('categoria','')).strip() or not str(row.get('subcategoria','')).strip()):
        issues.append('Categoria o subcategoria sin validar')
    return issues

def persist_movements(db_path,rows):
    """One transaction: all valid records inserted, duplicates skipped, invalid sent to review."""
    con=sqlite3.connect(db_path)
    try:
        con.execute('BEGIN IMMEDIATE')
        accounts=account_names(con)
        inserted=duplicates=review=0
        for row in rows:
            r=dict(row);issues=validate_movement(r,accounts)
            if r.get('tipo') in ('ingreso_esperado','gasto_esperado'):
                # Forecasts do not enter the real ledger.
                issues.append('Prevision: requiere registro separado en flujo de caja')
            if issues:r['estado']='pendiente_clasificacion';review+=1
            else:r['estado']='confirmado'
            columns=['id','documento_id','hash_registro','fecha_original','fecha_normalizada','descripcion','cuenta','cuenta_destino','propietario','entidad','valor','saldo','tipo','categoria','subcategoria','estado','observaciones','origen']
            r.setdefault('id','MOV-'+uuid4().hex[:12]);r.setdefault('documento_id','');r.setdefault('saldo',0)
            r['observaciones']=(str(r.get('observaciones',''))+'; '+'; '.join(issues)).strip('; ')
            if not r.get('hash_registro'):
                r['hash_registro']=fingerprint([r.get(k) for k in ('origen','fecha_normalizada','descripcion','cuenta','cuenta_destino','valor','tipo','propietario')])
            sql='INSERT OR IGNORE INTO movimientos ('+','.join(columns)+') VALUES ('+','.join('?' for _ in columns)+')'
            cursor=con.execute(sql,[r.get(k) for k in columns])
            inserted+=cursor.rowcount;duplicates+=int(cursor.rowcount==0)
        con.commit()
        return {'guardados':inserted,'duplicados':duplicates,'revision':review}
    except Exception:
        con.rollback();raise
    finally:con.close()
