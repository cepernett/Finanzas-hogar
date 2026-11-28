import streamlit as st
from services.database import read,replace
def render():
 d=read('movimientos');e=st.data_editor(d,use_container_width=True,num_rows='dynamic');
 if st.button('Guardar movimientos'):replace('movimientos',e);st.success('Guardado.')
