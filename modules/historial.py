import streamlit as st
from services.database import read
def render():st.dataframe(read('historial'),use_container_width=True)
