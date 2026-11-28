import streamlit as st,json
from pathlib import Path
from services.version_compare import compare
def render():
 old=st.text_input('Carpeta anterior');new=st.text_input('Carpeta nueva',str(Path(__file__).resolve().parents[1]))
 if st.button('Comparar'):
  try:r=compare(old,new);text=json.dumps(r,ensure_ascii=False,indent=2);st.code(text);st.download_button('Descargar informe',text,'INFORME_COMPARACION_VERSIONES.txt')
  except Exception as e:st.error(str(e))
