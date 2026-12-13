import streamlit as st
from services.whatsapp_service import parse_simple
from services.validacion_whatsapp import validate_rows
from services.purchase_service import parse as parse_purchase, save as save_purchase
from services.prompt_service import invoice_prompt
from services.prompt_unificado import build_unified_prompt
from config.app_config import DOCS

def render():
    tabs=st.tabs(['Recepcion','Prompt unificado'])
    with tabs[0]:
        st.code('#GASTO | #INGRESO | #TRANSFERENCIA | #REEMBOLSO | #INGRESO_ESPERADO | #GASTO_ESPERADO')
        text=st.text_area('Pegue movimientos',key='simple_text')
        if st.button('Validar movimientos') and text:
            try: st.session_state.simple_preview,st.session_state.simple_errors=parse_simple(text)
            except Exception as exc: st.error(str(exc))
        if 'simple_preview' in st.session_state:
            from services.database import options
            accounts=options('cuentas','nombre')
            preview=st.session_state.simple_preview
            if isinstance(preview,tuple):
                preview,parse_errors=preview
                st.session_state.simple_preview=preview
                st.session_state.simple_errors=parse_errors
            valid,review=validate_rows(preview,accounts)
            st.dataframe(preview,use_container_width=True)
            parse_errors=st.session_state.get('simple_errors')
            if parse_errors is not None and not parse_errors.empty:
                st.warning('Algunas lineas no pudieron interpretarse; revise los errores.')
                st.dataframe(parse_errors,use_container_width=True)
            st.caption(f'Movimientos completos: {len(valid)}. Pendientes de revisión: {len(review)}.')
            if review:
                st.warning('Hay movimientos que necesitan revisión antes de registrarse.')
                st.json(review)
            st.info('Vista previa sin escritura financiera. La consolidación se habilitará después de validar la persistencia y la contabilidad.')
    with tabs[0]:
        st.code('''#COMPRA | fecha | comercio | factura | persona | total
#PRODUCTO | categoría | subcategoría | producto | marca | presentación | cantidad | unidad | precio
#PAGO | cuenta | valor''')
        detailed=st.text_area('Pegue la factura estructurada',key='purchase_text')
        if st.button('Validar compra') and detailed:
            try: st.session_state.purchase_preview=parse_purchase(detailed);st.success('Revise la vista previa.')
            except Exception as exc: st.error(str(exc))
        if 'purchase_preview' in st.session_state:
            pkg=st.session_state.purchase_preview
            st.json(pkg)
            if st.button('Guardar compra'):
                try: save_purchase(pkg);st.success('Compra guardada.')
                except Exception as exc: st.error(str(exc))
    with tabs[1]:
        prompt=build_unified_prompt()
        st.text_area('Prompt unificado para WhatsApp',prompt,height=650)
        st.download_button('Descargar prompt unico',prompt,'PROMPT_UNIFICADO_FINANZAS.txt')
        st.caption('Los catalogos se consultan al abrir esta pestana. No se registran movimientos automaticamente.')
