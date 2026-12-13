"""MEJ-002 increment 3: transactional SQLite writer, gated to test databases.
Production enablement is deliberately deferred until ledger semantics are verified.
"""
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from uuid import uuid4

COLUMNS=('id','documento_id','hash_registro','fecha_original','fecha_normalizada',
         'descripcion','cuenta','cuenta_destino','propietario','entidad','valor',
         'saldo','tipo','categoria','subcategoria','estado','observaciones','origen')

def _safe_path(db_path):
    if os.environ.get('FHL_TEST_MODE')!='1':
        raise PermissionError('MEJ-002: guardado no habilitado en datos reales')
    root=os.environ.get('FHL_TEST_ROOT')
    if not root:raise PermissionError('Falta FHL_TEST_ROOT')
    root=Path(root).resolve();db=Path(db_path).resolve()
    if root not in db.parents or root==Path(os.environ.get('TEMP','/')).resolve():
        raise PermissionError('La base no esta dentro del entorno temporal de pruebas')
    return db

def _digest(row):
    keys=('origen','fecha_normalizada','descripcion','cuenta','cuenta_destino',
          'valor','tipo','propietario','entidad')
    payload=json.dumps([row.get(k) for k in keys],ensure_ascii=False,default=str)
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()

def save_validated(db_path,valid_rows):
    """All-or-nothing insert; duplicates skipped by stable hash, not random id.

    The caller must first validate the movements. Expected movements and
    transfers are rejected until dedicated accounting flows are implemented.
    """
    db=_safe_path(db_path)
    rows=[dict(x) for x in valid_rows]
    for r in rows:
        if r.get('tipo') not in ('gasto','ingreso','reembolso'):
            raise ValueError('Tipo requiere flujo contable separado: '+str(r.get('tipo')))
        if r.get('estado') not in ('confirmado',None,''):
            raise ValueError('Solo se aceptan registros confirmados')
        if not r.get('cuenta') or not r.get('fecha_normalizada') or not r.get('descripcion'):
            raise ValueError('Datos obligatorios incompletos')
    con=sqlite3.connect(db)
    try:
        con.execute('BEGIN IMMEDIATE')
        actual={r[1] for r in con.execute('PRAGMA table_info(movimientos)')}
        if not set(COLUMNS).issubset(actual):
            raise RuntimeError('Esquema de movimientos incompatible; sin cambios')
        hashes={r[0] for r in con.execute('SELECT hash_registro FROM movimientos WHERE hash_registro IS NOT NULL')}
        added=duplicate=0
        for r in rows:
            digest=r.get('hash_registro') or _digest(r)
            if digest in hashes:
                duplicate+=1;continue
            r['id']=r.get('id') or 'WA-'+uuid4().hex[:12]
            r['hash_registro']=digest
            r['documento_id']=r.get('documento_id') or 'WHATSAPP'
            r['estado']='confirmado'
            r['origen']=r.get('origen') or 'WhatsApp'
            values=[r.get(c) for c in COLUMNS]
            con.execute('INSERT INTO movimientos ('+','.join(COLUMNS)+') VALUES ('+','.join('?' for _ in COLUMNS)+')',values)
            hashes.add(digest);added+=1
        con.commit()
        return {'guardados':added,'duplicados':duplicate}
    except Exception:
        con.rollback();raise
    finally:con.close()
