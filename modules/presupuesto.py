import tempfile,pandas as pd,streamlit as st,plotly.express as px
from services.database import read,replace
from services.financial_service import budget_tracking
from services.balance_import_service import analyse,save
from services.cashflow_service import project
from components.financial_table import editor,dataframe

def render():
    tabs=st.tabs(['Importar Balance.xlsx','Presupuesto importado','Presupuesto autoconstruido','Real vs. esperado','Editar mapeos'])
    with tabs[0]:
        f=st.file_uploader('Adjunte el documento Balance.xlsx',type=['xlsx'],key='budget_excel')
        if f and st.button('Analizar Balance.xlsx'):
            try:
                with tempfile.NamedTemporaryFile(suffix='.xlsx',delete=False) as x:x.write(f.getvalue());path=x.name
                st.session_state.balance_preview=analyse(path);st.success('Archivo analizado. Revise la vista previa.')
            except Exception as exc:st.error(str(exc))
        if 'balance_preview' in st.session_state:
            budget,assets=st.session_state.balance_preview;dataframe(budget);dataframe(assets)
            if st.button('Confirmar importación'):save(budget,assets);st.success('Importado.');st.rerun()
    with tabs[1]:
        d=budget_tracking();
        if not d.empty:st.plotly_chart(px.bar(d,x='rubro',y=['presupuesto_mensual','ejecutado'],barmode='group'),use_container_width=True)
        dataframe(d)
    with tabs[2]:
        d=project(12);st.plotly_chart(px.bar(d,x='periodo',y=['ingresos_esperados','gastos_esperados','flujo_proyectado'],barmode='group'),use_container_width=True);dataframe(d)
    with tabs[3]:
        d=project(12);st.plotly_chart(px.line(d,x='periodo',y=['flujo_proyectado','flujo_real'],markers=True),use_container_width=True);dataframe(d)
    with tabs[4]:
        d=read('presupuestos');e=editor(d,'budget_map')
        if st.button('Guardar presupuesto'):replace('presupuestos',e);st.rerun()
