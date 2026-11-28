import pandas as pd
import streamlit as st
from pandas.api.types import is_datetime64_any_dtype, is_bool_dtype, is_numeric_dtype

MONEY_WORDS = (
    'valor', 'saldo', 'monto', 'total', 'precio', 'presupuesto',
    'aporte', 'retiro', 'comision', 'rendimiento', 'deuda',
    'ingreso', 'gasto', 'trm'
)
DATE_WORDS = ('fecha', 'vigencia', 'date')
PERCENT_WORDS = ('porcent', 'rentabilidad', 'tasa porcentual')


def config_for(df):
    """Devuelve configuracion compatible con el tipo real de cada columna.

    Las fechas tienen prioridad sobre las palabras monetarias. Por ejemplo,
    'Fecha saldo' es una fecha aunque el nombre contenga la palabra 'saldo'.
    """
    cfg = {}
    for column in df.columns:
        name = str(column)
        low = name.lower().strip()
        series = df[column]

        if is_datetime64_any_dtype(series) or any(word in low for word in DATE_WORDS):
            cfg[column] = st.column_config.DateColumn(name, format='DD/MM/YYYY')
        elif is_bool_dtype(series):
            cfg[column] = st.column_config.CheckboxColumn(name)
        elif any(word in low for word in PERCENT_WORDS):
            cfg[column] = st.column_config.NumberColumn(name, format='%.2f%%')
        elif is_numeric_dtype(series) and any(word in low for word in MONEY_WORDS):
            fmt = '%.4f' if 'trm' in low else '$ %,.2f'
            cfg[column] = st.column_config.NumberColumn(name, format=fmt)
    return cfg


def editor(df, key, disabled=()):
    editable = df.copy()
    # Garantiza que las columnas con nombre de fecha sean compatibles con DateColumn.
    for column in editable.columns:
        if any(word in str(column).lower() for word in DATE_WORDS):
            editable[column] = pd.to_datetime(editable[column], errors='coerce')
    return pd.DataFrame(
        st.data_editor(
            editable,
            use_container_width=True,
            num_rows='dynamic',
            key=key,
            column_config=config_for(editable),
            disabled=list(disabled),
        )
    )


def dataframe(df):
    st.dataframe(df, use_container_width=True, column_config=config_for(df))
