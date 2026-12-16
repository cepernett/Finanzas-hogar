"""Read-only recurring suggestions; proposals require explicit approval."""
from decimal import Decimal, InvalidOperation

def suggestions(rules, events, threshold=Decimal('0.05')):
    result=[]
    for rule in rules:
        name=str(rule.get('concepto') or '').strip()
        if not name:continue
        try:expected=Decimal(str(rule.get('valor_esperado')))
        except (InvalidOperation,TypeError):continue
        if expected<=0:continue
        matching=[e for e in events if str(e.get('concepto') or '').casefold()==name.casefold()]
        for event in matching:
            try:actual=Decimal(str(event.get('valor_proyectado')))
            except (InvalidOperation,TypeError):continue
            deviation=(actual-expected)/expected
            if abs(deviation)>threshold:
                result.append({'concepto':name,'esperado':str(expected),'observado':str(actual),'desviacion_pct':str((deviation*100).quantize(Decimal('0.01'))),'estado':'sugerencia_pendiente_aprobacion','accion':'No modificar presupuesto automáticamente'})
    return result
