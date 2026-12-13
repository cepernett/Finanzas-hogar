import streamlit as st
from services.whatsapp_service import parse_simple
from services.validacion_whatsapp import validate_rows
from services.purchase_service import parse as parse_purchase, save as save_purchase
from services.prompt_service import invoice_prompt
from services.prompt_whatsapp_context import build_prompt
from config.app_config import DOCS

def render():
    tabs=st.tabs(['Movimientos simples','Compras detalladas','Prompt factura','Prompt movimientos'])
    with tabs[0]:
        st.code('#GASTO | #INGRESO | #TRANSFERENCIA | #REEMBOLSO | #INGRESO_ESPERADO | #GASTO_ESPERADO')
        text=st.text_area('Pegue movimientos',key='simple_text')
        if st.button('Validar movimientos') and text:
            try: st.session_state.simple_preview=parse_simple(text)
            except Exception as exc: st.error(str(exc))
        if 'simple_preview' in st.session_state:
            from services.database import options
            accounts=options('cuentas','nombre')
            valid,review=validate_rows(st.session_state.simple_preview,accounts)
            st.dataframe(st.session_state.simple_preview,use_container_width=True)
            st.caption(f'Movimientos completos: {len(valid)}. Pendientes de revisión: {len(review)}.')
            if review:
                st.warning('Hay movimientos que necesitan revisión antes de registrarse.')
                st.json(review)
            st.info('Vista previa sin escritura financiera. La consolidación se habilitará después de validar la persistencia y la contabilidad.')
    with tabs[1]:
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
    with tabs[2]:
        template=(DOCS/'PROMPT_FACTURA_COMPRA.md').read_text(encoding='utf-8')
        prompt=invoice_prompt(template)
        st.text_area('Prompt para IA de WhatsApp',prompt,height=520)
        st.download_button('Descargar prompt',prompt,'PROMPT_FACTURA_COMPRA.md')

    with tabs[3]:
        prompt_mov=build_prompt()
        st.text_area('Prompt personalizado para movimientos',prompt_mov,height=480)
        st.download_button('Descargar prompt de movimientos',prompt_mov,'PROMPT_MOVIMIENTOS_FAMILIARES.txt')
        st.info('Este prompt ayuda a estructurar movimientos. No guarda datos automáticamente.')
