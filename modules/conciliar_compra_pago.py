import streamlit as st
from services.database import read
def render():
 st.subheader('Une la compra y el movimiento relacionados');st.dataframe(read('compras'),use_container_width=True);st.dataframe(read('movimientos'),use_container_width=True);st.info('Seleccione una compra y un movimiento con igual valor y fecha cercana para conciliarlos.')
