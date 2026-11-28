import pandas as pd,streamlit as st
from services.database import read,replace
def edit(table,cols,key):
 d=read(table)
 if d.empty:d=pd.DataFrame(columns=cols)
 e=st.data_editor(d,use_container_width=True,num_rows='dynamic',key=key)
 if st.button('Guardar',key='save_'+key):replace(table,pd.DataFrame(e));st.success('Guardado. Propietarios y entidades se derivan de estas cuentas.')
def render():
 tabs=st.tabs(['Cuentas, saldos y propietarios','Inversiones iniciales','Otros activos','Pasivos','Catálogos derivados'])
 with tabs[0]:edit('cuentas',['propietario','entidad','nombre','tipo','saldo_inicial','fecha_saldo','moneda','incluir_patrimonio','estado'],'accounts')
 with tabs[1]:edit('inversiones',['id','fecha_normalizada','propietario','entidad','portafolio','saldo_anterior','aportes','retiros','rendimiento','comisiones','saldo_nuevo','estado'],'invest')
 with tabs[2]:edit('activos_apertura',['nombre','categoria','valor','destino','entidad','propietario'],'assets')
 with tabs[3]:edit('pasivos_apertura',['nombre','categoria','valor'],'liabilities')
 with tabs[4]:
  c=read('cuentas');st.write('Personas identificadas');st.dataframe(pd.DataFrame({'propietario':sorted(c.propietario.dropna().astype(str).unique())}) if not c.empty else pd.DataFrame());st.write('Entidades identificadas');st.dataframe(pd.DataFrame({'entidad':sorted(c.entidad.dropna().astype(str).unique())}) if not c.empty else pd.DataFrame())
