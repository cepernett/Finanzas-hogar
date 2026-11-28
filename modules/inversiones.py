import streamlit as st
from services.database import read,replace
def render():
 d=read('inversiones');e=st.data_editor(d,use_container_width=True,num_rows='dynamic');
 if st.button('Guardar inversiones'):replace('inversiones',e);st.success('Guardado.')
