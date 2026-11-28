import streamlit as st
from services.database import read,replace
def render():
 tabs=st.tabs(['Compras','Productos','Pagos'])
 with tabs[0]:
  d=read('compras');e=st.data_editor(d,use_container_width=True,num_rows='dynamic');
  if st.button('Guardar compras'):replace('compras',e);st.success('Guardado.')
 with tabs[1]:
  d=read('compra_items');e=st.data_editor(d,use_container_width=True,num_rows='dynamic');
  if st.button('Guardar productos'):replace('compra_items',e);st.success('Guardado.')
 with tabs[2]:st.dataframe(read('pagos_compra'),use_container_width=True)
