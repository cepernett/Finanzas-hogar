"""MEJ-002: pure validation for parsed WhatsApp movements. No DB writes."""
from math import isfinite

REAL={'gasto','ingreso','reembolso','transferencia'}
EXPECTED={'ingreso_esperado','gasto_esperado'}

def validate_rows(frame, account_names):
    """Return accepted rows and issues; ambiguous rows are NEVER auto-confirmed."""
    valid=[];review=[]
    accounts=set(account_names)
    if frame is None or frame.empty:return valid,review
    for _,series in frame.iterrows():
        row=series.to_dict();issues=[]
        typ=str(row.get('tipo','')).lower()
        try:
            amount=float(row.get('valor'))
            if not isfinite(amount) or amount==0:issues.append('Valor invalido')
        except (ValueError,TypeError):issues.append('Valor invalido')
        if not str(row.get('fecha_normalizada','')).strip():issues.append('Fecha ausente')
        if not str(row.get('descripcion','')).strip():issues.append('Descripcion ausente')
        src=str(row.get('cuenta','')).strip();dst=str(row.get('cuenta_destino','')).strip()
        if typ=='transferencia':
            if src==dst:issues.append('Origen y destino deben ser diferentes')
            if src not in accounts or dst not in accounts:
                issues.append('Transferencia externa: requiere clasificacion economica')
        elif typ in REAL and src not in accounts:
            issues.append('Cuenta no registrada')
        elif typ in EXPECTED:
            issues.append('Prevision: no consolidar en saldos reales')
        else:
            if typ not in REAL:issues.append('Tipo no reconocido')
        if typ in ('gasto','ingreso','reembolso'):
            if not str(row.get('categoria','')).strip() or not str(row.get('subcategoria','')).strip():
                issues.append('Categoria o subcategoria ausente')
        if issues:review.append({'registro':row,'motivos':issues})
        else:valid.append(row)
    return valid,review
