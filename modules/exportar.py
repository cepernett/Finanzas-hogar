import streamlit as st
from config.app_config import DOCS
from services.export_service import generate_export

def render():
    st.subheader('Exportación financiera')
    st.write('Genere el informe actualizado con balance, presupuesto, movimientos, compras y gráficos editables.')
    if st.button('Generar Excel actualizado', type='primary'):
        try:
            data=generate_export()
            st.download_button('Descargar informe financiero',data,file_name='Finanzas_Familiares.xlsx',mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        except Exception as exc:
            st.error(f'No fue posible generar el informe: {exc}')
    template=DOCS/'Plantilla_Exportacion_Finanzas_Familiares.xlsx';example=DOCS/'Ejemplo_Exportacion_Finanzas_Familiares_Datos_Simulados.xlsx'
    if template.exists():st.download_button('Descargar plantilla de exportación',template.read_bytes(),file_name=template.name)
    else:st.info('La plantilla estática no está incluida. Puede generar el informe actualizado con el botón superior.')
    if example.exists():st.download_button('Descargar ejemplo con datos simulados',example.read_bytes(),file_name=example.name)
    else:st.info('El ejemplo estático no está incluido. La exportación dinámica continúa disponible.')
