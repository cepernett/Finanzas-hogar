import streamlit as st
from config.app_config import APP_TITLE,MODULES
from services.database import init
from modules import analisis_financiero,configuracion_financiera,presupuesto,cargar_documentos,registrar_whatsapp,centro_revision,compras_productos,conciliar_compra_pago,normalizar_productos,movimientos,inversiones,mantenimiento_perfiles,historial,exportar,configuracion_inicial,conciliacion_saldos,flujo_caja,comparador_precios,comparar_versiones
init();st.set_page_config(page_title=APP_TITLE,layout='wide');st.title(APP_TITLE)
ROUTES={'Análisis financiero':analisis_financiero.render,'Configuración financiera':configuracion_financiera.render,'Cargar documentos':cargar_documentos.render,'Registrar por WhatsApp':registrar_whatsapp.render,'Centro de revisión':centro_revision.render,'Compras y productos':compras_productos.render,'Conciliar compra y pago':conciliar_compra_pago.render,'Normalizar productos':normalizar_productos.render,'Presupuesto':presupuesto.render,'Movimientos':movimientos.render,'Inversiones':inversiones.render,'Mantenimiento de perfiles':mantenimiento_perfiles.render,'Historial':historial.render,'Exportar':exportar.render,'Configuración inicial':configuracion_inicial.render,'Actualización y conciliación de saldos':conciliacion_saldos.render,'Flujo de caja y previsión':flujo_caja.render,'Comparador de precios':comparador_precios.render,'Comparar versiones':comparar_versiones.render}
selection=st.sidebar.radio('Navegación',MODULES)
try:ROUTES[selection]()
except Exception as exc:st.error('No fue posible completar la operación.');st.exception(exc)
