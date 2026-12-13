"""MEJ-002: prompt context from existing catalogs; no financial writes."""
from services.database import read
TYPES=('#GASTO','#INGRESO','#TRANSFERENCIA','#REEMBOLSO','#INGRESO_ESPERADO','#GASTO_ESPERADO')

def _values(frame,*names):
    if frame is None or frame.empty:return []
    for name in names:
        if name in frame.columns:
            return sorted({str(v).strip() for v in frame[name].dropna() if str(v).strip()})
    return []

def build_prompt():
    accounts=read('cuentas');budgets=read('presupuestos')
    owners=_values(accounts,'propietario','persona')
    names=_values(accounts,'nombre')
    categories=_values(budgets,'categoria','grupo')
    subcategories=_values(budgets,'subcategoria','rubro')
    currencies=_values(accounts,'moneda')
    def fmt(items):return ', '.join(items) if items else '(sin valores configurados)'
    return '\n'.join([
        'Convierte mensajes de finanzas familiares a registros estructurados, sin inventar datos.',
        'Tipos permitidos: '+', '.join(TYPES),
        'Cuentas y medios de pago: '+fmt(names),
        'Personas: '+fmt(owners),
        'Categorias: '+fmt(categories),
        'Subcategorias: '+fmt(subcategories),
        'Monedas: '+fmt(currencies or ['COP']),
        'Formato gasto/ingreso/reembolso: #TIPO FECHA | CUENTA | VALOR | CATEGORIA | SUBCATEGORIA | DESCRIPCION | PERSONA | ENTIDAD',
        'Formato transferencia: #TRANSFERENCIA FECHA | CUENTA_ORIGEN | CUENTA_DESTINO | VALOR | DESCRIPCION | PERSONA',
        'Para transferencias internas exige dos cuentas registradas; si una es externa indicalo expresamente y solicita clasificacion economica.',
        'Para #INGRESO_ESPERADO y #GASTO_ESPERADO identifica fecha, valor, persona, categoria y cuenta si existe; no lo marques como movimiento realizado.',
        'Si falta informacion, devuelve PENDIENTE_REVISION y explica que campo falta.',
        'No dupliques movimientos, no infieras moneda ni cuentas, no afirmes que los datos estan guardados.',
    ])
