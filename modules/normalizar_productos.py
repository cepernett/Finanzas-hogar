import pandas as pd,streamlit as st
from services.database import read,replace
from services.product_service import suggest
def render():
 d=read('compra_items')
 if d.empty:st.info('Sin productos.');return
 if 'seleccionar' not in d:d['seleccionar']=0
 edit=pd.DataFrame(st.data_editor(d,use_container_width=True,num_rows='dynamic',key='normalize_grid'));fields=['producto_normalizado','marca','presentacion','categoria','subcategoria','unidad'];field=st.selectbox('Campo a normalizar',fields);selected=edit[edit.seleccionar.astype(bool)];proposal=st.text_input('Sugerencia editable',suggest(selected.producto_original.tolist()) if not selected.empty and field=='producto_normalizado' else '')
 a,b=st.columns(2)
 if a.button('Sugerir valor estándar'):
  st.info(proposal or 'No fue posible sugerir un valor. Edítelo manualmente.')
 if b.button('Aplicar y guardar'):
  if selected.empty:st.warning('Marque la columna seleccionar en uno o más registros.')
  elif not proposal:st.warning('Ingrese o acepte un valor estándar.')
  else:edit.loc[edit.seleccionar.astype(bool),field]=proposal;edit['seleccionar']=0;replace('compra_items',edit);st.success(f'{len(selected)} registros normalizados.')
