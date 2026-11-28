import pandas as pd,streamlit as st,plotly.express as px
from services.database import read,replace
from components.financial_table import editor,dataframe
def render():
 d=read('precios')
 if not d.empty:
  d['precio_comparable']=pd.to_numeric(d.precio_total,errors='coerce')/pd.to_numeric(d.contenido_total,errors='coerce').replace(0,pd.NA);best=d.sort_values('precio_comparable').groupby(['producto_normalizado','unidad_comparable'],as_index=False).first();st.subheader('Mejor precio comparable');dataframe(best);st.plotly_chart(px.bar(d,x='comercio',y='precio_comparable',color='producto_normalizado',barmode='group'),use_container_width=True)
 e=editor(d,'prices')
 if st.button('Guardar precios'):replace('precios',e);st.rerun()
