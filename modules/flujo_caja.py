import pandas as pd,streamlit as st,plotly.express as px
from services.database import read,replace
from services.cashflow_service import project
from components.financial_table import editor,dataframe
def render():
 tabs=st.tabs(['Resumen quincenal','Ingresos esperados','Gastos esperados','Real vs. proyectado'])
 with tabs[0]:
  d=project(st.slider('Quincenas',2,24,6));st.plotly_chart(px.bar(d,x='periodo',y=['ingresos_esperados','gastos_esperados','flujo_proyectado'],barmode='group'),use_container_width=True);dataframe(d)
 for idx,nat in [(1,'Ingreso'),(2,'Gasto')]:
  with tabs[idx]:
   allr=read('reglas_flujo');d=allr[allr.naturaleza==nat];e=editor(d,'flow_'+nat)
   if st.button('Guardar '+nat,key='save_'+nat):replace('reglas_flujo',pd.concat([allr[allr.naturaleza!=nat],e],ignore_index=True));st.rerun()
 with tabs[3]:
  d=project(12);st.plotly_chart(px.line(d,x='periodo',y=['flujo_proyectado','flujo_real'],markers=True),use_container_width=True);dataframe(d)
