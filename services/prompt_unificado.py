"""One live prompt for detailed purchases and six financial movement types."""
from services.database import read
from services.prompt_service import invoice_prompt
from config.app_config import DOCS

def _items(df,*columns):
    if df is None or df.empty:return []
    for column in columns:
        if column in df.columns:
            return sorted({str(v).strip() for v in df[column].dropna() if str(v).strip()})
    return []

def build_unified_prompt():
    accounts=read('cuentas');budgets=read('presupuestos')
    names=_items(accounts,'nombre')
    owners=_items(accounts,'propietario','persona')
    categories=_items(budgets,'categoria','grupo')
    subs=_items(budgets,'subcategoria','rubro')
    currencies=_items(accounts,'moneda')
    def fmt(items):return ', '.join(items) if items else '(no configurado en esta base)'
    purchase_template=(DOCS/'PROMPT_FACTURA_COMPRA.md').read_text(encoding='utf-8')
    purchase_section=invoice_prompt(purchase_template)
    return '\n'.join([
        'PROMPT UNICO DE FINANZAS FAMILIARES - actualizado con los catalogos de la base abierta.',
        'Convierte mensajes a registros estructurados. No inventes cuentas, personas, categorias, fechas ni valores.',
        'Cuentas / medios de pago: '+fmt(names),
        'Personas / propietarios: '+fmt(owners),
        'Categorias: '+fmt(categories),
        'Subcategorias: '+fmt(subs),
        'Monedas: '+fmt(currencies or ['COP']),
        'Admite #GASTO, #INGRESO, #TRANSFERENCIA, #REEMBOLSO, #INGRESO_ESPERADO y #GASTO_ESPERADO.',
        'Formato de gastos, ingresos y reembolsos: #TIPO FECHA | CUENTA | VALOR | CATEGORIA | SUBCATEGORIA | DESCRIPCION | PERSONA | ENTIDAD',
        'Formato transferencia: #TRANSFERENCIA FECHA | CUENTA_ORIGEN | CUENTA_DESTINO | VALOR | DESCRIPCION | PERSONA',
        'Si solo una cuenta de transferencia es interna, marca PENDIENTE_REVISION y solicita clasificacion economica; no presumas gasto o ingreso.',
        'Los movimientos esperados son previsiones y NO deben modificar saldos reales.',
        'Cuando falte una cuenta, categoria, persona o fecha valida, marca PENDIENTE_REVISION.',
        'No declares que un movimiento esta guardado ni que se ha consolidado.',
        'COMPRAS DETALLADAS: conserva el formato #COMPRA, #PRODUCTO y #PAGO del siguiente bloque.',
        purchase_section,
    ])
