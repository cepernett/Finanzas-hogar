import datetime
import pandas as pd
import plotly.express as px
import streamlit as st
from components.financial_table import editor,dataframe
from services.reconciliation_service import products,save_checkpoints,checkpoints,same_day_pending,save_event_order,reconciliation_history

def render():
 tabs=st.tabs(['Actualizar saldos','Orden del mismo día','Diferencias','Historial de saldos'])
 with tabs[0]:
  st.info('Cada valor crea un punto de control histórico. No reemplaza los saldos anteriores. Los movimientos previos reconstruyen la historia y los posteriores actualizan el saldo esperado.')
  catalogue=products()
  if catalogue.empty:st.warning('Primero registre cuentas o inversiones en Configuración inicial.')
  else:
   labels={r.producto_clave:f"{r.producto} · {r.propietario} · {r.entidad} · {r.moneda}" for _,r in catalogue.iterrows()}
   chosen=st.multiselect('Productos a actualizar',list(labels),format_func=lambda x:labels[x])
   general_date=st.date_input('Fecha general del saldo',datetime.date.today());general_time=st.time_input('Hora general',datetime.time(23,59));cut=st.selectbox('Tipo de corte',['cierre','apertura','instantaneo','hora_desconocida']);source=st.selectbox('Fuente',['Aplicación bancaria','Extracto','Certificado','Consulta web','Dato manual','WhatsApp','Correo','Documento','Valor estimado']);quality=st.selectbox('Calidad',['Confirmado','Provisional','Estimado','Pendiente de validar'])
   base=[]
   for key in chosen:
    r=catalogue[catalogue.producto_clave==key].iloc[0]
    base.append({**r.to_dict(),'incluir':True,'saldo_informado':None,'fecha':general_date,'hora':general_time,'tipo_corte':cut,'fuente':source,'calidad':quality,'observaciones':''})
   edited=editor(pd.DataFrame(base),'balance_capture') if base else pd.DataFrame()
   if st.button('Guardar puntos de control',type='primary',disabled=edited.empty):
    try:
     valid=edited[edited.incluir.astype(bool)&edited.saldo_informado.notna()]
     result=save_checkpoints(valid.to_dict('records'));st.success(f'{len(result)} saldos guardados.');dataframe(result);st.rerun()
    except Exception as exc:st.error(str(exc))
 with tabs[1]:
  st.info('Para los movimientos que compartan fecha con un saldo, indique si están incluidos, ocurrieron después o permanecen pendientes.')
  d=same_day_pending()
  if d.empty:st.info('No hay cruces de saldo y movimiento en la misma fecha.')
  else:
   column_config={'relacion_corte':st.column_config.SelectboxColumn('Relación con el saldo',options=['incluido_en_saldo','posterior_al_saldo','orden_pendiente'],required=True),'orden_dia':st.column_config.NumberColumn('Orden del día',min_value=1,step=1)}
   e=st.data_editor(d,use_container_width=True,num_rows='fixed',disabled=['punto_saldo_id','movimiento_id','fecha','producto','descripcion','valor'],column_config=column_config,key='same_day_order')
   if st.button('Guardar orden del mismo día'):save_event_order(pd.DataFrame(e));st.success('Orden guardado.');st.rerun()
 with tabs[2]:
  d=reconciliation_history()
  if d.empty:st.info('Todavía no hay diferencias de conciliación.')
  else:
   a,b,c=st.columns(3);a.metric('Diferencia neta',f"$ {d.diferencia_pendiente.sum():,.0f}");b.metric('Diferencia absoluta',f"$ {d.diferencia_pendiente.abs().sum():,.0f}");c.metric('Pendientes',int((d.estado=='pendiente').sum()))
   chart=d.copy();chart['mes']=pd.to_datetime(chart.fecha,errors='coerce').dt.to_period('M').astype(str);monthly=chart.groupby('mes',as_index=False).agg(diferencia_neta=('diferencia_pendiente','sum'),diferencia_absoluta=('diferencia_pendiente',lambda x:x.abs().sum()))
   st.plotly_chart(px.line(monthly,x='mes',y=['diferencia_neta','diferencia_absoluta'],markers=True,title='Evolución de desfases'),use_container_width=True)
   e=editor(d,'reconciliation_history')
   from services.database import replace
   if st.button('Guardar análisis de diferencias'):replace('conciliaciones_saldo',e);st.success('Análisis guardado.');st.rerun()
 with tabs[3]:dataframe(checkpoints())
