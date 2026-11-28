import uuid
from pathlib import Path
import pandas as pd
from services.database import replace, read

EXPECTED_HEADERS = {
    'Cuentas': {'Activo', 'Propietario', 'Entidad', 'Cuenta o producto', 'Tipo'},
    'Inversiones': {'Activo', 'Propietario', 'Entidad', 'Producto'},
    'Ingresos_Esperados': {'Activo', 'Persona', 'Concepto', 'Valor esperado'},
    'Gastos_Esperados': {'Activo', 'Persona', 'Concepto', 'Valor esperado'},
    'Categorias': {'Activo', 'Tipo', 'Categoría', 'Subcategoría'},
    'Activos': {'Activo', 'Nombre', 'Categoría', 'Valor actual'},
    'Pasivos': {'Activo', 'Concepto', 'Categoría', 'Saldo'},
    'Precios': {'Fecha', 'Producto original', 'Producto normalizado', 'Precio total'},
}


def _clean_label(value):
    return str(value).strip() if not pd.isna(value) else ''


def _header_row(path, sheet):
    raw = pd.read_excel(path, sheet_name=sheet, header=None, engine='openpyxl', nrows=12)
    expected = EXPECTED_HEADERS.get(sheet, set())
    best_index, best_score = 0, -1
    for index, row in raw.iterrows():
        labels = {_clean_label(value) for value in row.tolist() if _clean_label(value)}
        score = len(labels & expected)
        if score > best_score:
            best_index, best_score = index, score
    minimum = 2 if len(expected) <= 4 else 3
    if expected and best_score < minimum:
        raise ValueError(f"No se encontró la fila de encabezados de la hoja '{sheet}'. Encabezados reconocidos: {best_score} de {len(expected)}.")
    return best_index


def preview(path):
    excel = pd.ExcelFile(path, engine='openpyxl')
    result = {}
    for sheet in excel.sheet_names:
        if sheet == 'Instrucciones':
            continue
        header = _header_row(path, sheet)
        frame = pd.read_excel(path, sheet_name=sheet, header=header, engine='openpyxl')
        frame.columns = [_clean_label(column) for column in frame.columns]
        frame = frame.loc[:, [column for column in frame.columns if column and not column.startswith('Unnamed:')]]
        frame = frame.dropna(how='all').reset_index(drop=True)
        result[sheet] = frame
    return result


def pending(value):
    if pd.isna(value) or value == '' or value == 0:
        return None
    return float(value)


def active_rows(frame):
    if frame is None or frame.empty:
        return frame
    if 'Activo' not in frame.columns:
        return frame.copy()
    active = pd.to_numeric(frame['Activo'], errors='coerce').fillna(1).astype(int)
    return frame[active == 1].copy()


def _series(frame, name, default=''):
    if name in frame.columns:
        return frame[name]
    return pd.Series([default] * len(frame), index=frame.index)


def _merge_accounts(incoming):
    keys = ['propietario', 'entidad', 'nombre', 'tipo', 'moneda']
    for key in keys:
        incoming[key] = incoming[key].fillna('').astype(str).str.strip()
    incoming = incoming.drop_duplicates(keys, keep='last')
    current = read('cuentas').drop(columns=['id'], errors='ignore')
    if not current.empty:
        for key in keys:
            current[key] = current[key].fillna('').astype(str).str.strip()
        incoming_keys = set(map(tuple, incoming[keys].to_numpy()))
        current = current[~current[keys].apply(tuple, axis=1).isin(incoming_keys)]
        return pd.concat([current, incoming], ignore_index=True), len(incoming)
    return incoming, len(incoming)


def import_form(data):
    result = {}

    if 'Cuentas' in data:
        d = active_rows(data['Cuentas'])
        incoming = pd.DataFrame({
            'propietario': _series(d, 'Propietario'),
            'entidad': _series(d, 'Entidad'),
            'nombre': _series(d, 'Cuenta o producto'),
            'tipo': _series(d, 'Tipo'),
            'saldo_inicial': _series(d, 'Saldo inicial / deuda', None).map(pending),
            'fecha_saldo': _series(d, 'Fecha saldo', None),
            'moneda': _series(d, 'Moneda', 'COP').fillna('COP'),
            'incluir_patrimonio': pd.to_numeric(_series(d, 'Incluir en patrimonio líquido', 0), errors='coerce').fillna(0).astype(int),
            'estado': _series(d, 'Saldo inicial / deuda', None).map(lambda value: 'pendiente_saldo' if pd.isna(value) or value in ('', 0) else 'activo'),
        })
        out, count = _merge_accounts(incoming)
        replace('cuentas', out)
        result['cuentas'] = count

    if 'Inversiones' in data:
        d = active_rows(data['Inversiones'])
        product = _series(d, 'Producto').fillna('').astype(str).str.strip()
        portfolio = _series(d, 'Portafolio').fillna('').astype(str).str.strip()
        name = product.where(portfolio.eq(''), product + ' - ' + portfolio)
        starting = _series(d, 'Saldo inicial', None)
        out = pd.DataFrame({
            'id': [str(uuid.uuid4()) for _ in range(len(d))],
            'fecha_normalizada': _series(d, 'Fecha base', None),
            'propietario': _series(d, 'Propietario'),
            'entidad': _series(d, 'Entidad'),
            'portafolio': name,
            'saldo_anterior': starting.map(pending),
            'aportes': 0.0,
            'retiros': 0.0,
            'rendimiento': 0.0,
            'comisiones': 0.0,
            'saldo_nuevo': starting.map(pending),
            'estado': starting.map(lambda value: 'pendiente_saldo' if pd.isna(value) or value in ('', 0) else 'activo'),
        })
        replace('inversiones', out)
        result['inversiones'] = len(out)

    if 'Categorias' in data:
        d = active_rows(data['Categorias'])
        out = pd.DataFrame({
            'tipo': _series(d, 'Tipo'),
            'valor': _series(d, 'Categoría').astype(str) + ' | ' + _series(d, 'Subcategoría').astype(str),
        }).drop_duplicates()
        replace('catalogos', out)
        result['categorias'] = len(out)

    if 'Activos' in data:
        d = active_rows(data['Activos'])
        out = pd.DataFrame({
            'nombre': _series(d, 'Nombre'),
            'categoria': _series(d, 'Categoría'),
            'valor': pd.to_numeric(_series(d, 'Valor actual', 0), errors='coerce'),
            'destino': _series(d, 'Destino'),
            'entidad': _series(d, 'Entidad'),
            'propietario': _series(d, 'Propietario'),
        })
        replace('activos_apertura', out)
        result['activos'] = len(out)

    if 'Pasivos' in data:
        d = active_rows(data['Pasivos'])
        out = pd.DataFrame({
            'nombre': _series(d, 'Concepto'),
            'categoria': _series(d, 'Categoría'),
            'valor': pd.to_numeric(_series(d, 'Saldo', 0), errors='coerce'),
        })
        replace('pasivos_apertura', out)
        result['pasivos'] = len(out)

    if 'Precios' in data:
        d = active_rows(data['Precios'])
        rename = {
            'Fecha': 'fecha', 'Producto original': 'producto_original', 'Producto normalizado': 'producto_normalizado',
            'Familia': 'familia', 'Variante': 'variante', 'Marca': 'marca', 'Presentación': 'presentacion',
            'Cantidad paquete': 'cantidad_paquete', 'Unidad presentación': 'unidad_presentacion',
            'Contenido total': 'contenido_total', 'Unidad comparable': 'unidad_comparable',
            'Precio total': 'precio_total', 'Comercio': 'comercio', 'Promoción': 'promocion', 'Observaciones': 'observaciones',
        }
        out = d.rename(columns=rename)
        for column in ['fecha', 'producto_original', 'producto_normalizado', 'familia', 'variante', 'marca', 'presentacion', 'cantidad_paquete', 'unidad_presentacion', 'contenido_total', 'unidad_comparable', 'precio_total', 'comercio', 'promocion', 'observaciones']:
            if column not in out.columns:
                out[column] = None
        out['precio_comparable'] = pd.to_numeric(out['precio_total'], errors='coerce') / pd.to_numeric(out['contenido_total'], errors='coerce').replace(0, pd.NA)
        replace('precios', out[['fecha','producto_original','producto_normalizado','familia','variante','marca','presentacion','cantidad_paquete','unidad_presentacion','contenido_total','unidad_comparable','precio_total','precio_comparable','comercio','promocion','observaciones']])
        result['precios'] = len(out)

    rules = []
    for sheet, nature in [('Ingresos_Esperados', 'Ingreso'), ('Gastos_Esperados', 'Gasto')]:
        if sheet not in data:
            continue
        d = active_rows(data[sheet])
        for _, row in d.iterrows():
            rules.append({
                'activo': 1, 'naturaleza': nature, 'persona': row.get('Persona', ''),
                'concepto': row.get('Concepto', ''), 'categoria': row.get('Categoría', ''),
                'subcategoria': row.get('Subcategoría', ''),
                'entidad': row.get('Entidad origen', row.get('Beneficiario', '')),
                'cuenta_origen': row.get('Cuenta origen', ''), 'cuenta_destino': row.get('Cuenta destino', ''),
                'valor_esperado': pending(row.get('Valor esperado')),
                'frecuencia': row.get('Frecuencia', ''), 'intervalo': row.get('Intervalo', 1),
                'quincena': row.get('Quincena', ''), 'dia': row.get('Día esperado', row.get('Día vencimiento')),
                'fecha_inicio': row.get('Fecha inicio'), 'fecha_fin': row.get('Fecha fin'),
                'metodo': row.get('Método', ''), 'esencialidad': row.get('Esencialidad', ''),
                'prioridad': row.get('Prioridad', ''), 'permite_aplazar': row.get('Permite aplazar', ''),
                'observaciones': row.get('Observaciones', ''),
            })
    if rules:
        replace('reglas_flujo', pd.DataFrame(rules))
        result['reglas_flujo'] = len(rules)

    return result
