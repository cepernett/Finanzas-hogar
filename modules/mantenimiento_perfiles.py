import json,copy,streamlit as st
from streamlit_drawable_canvas import st_canvas
from services.profile_service import list_profiles,load,validate,install
from services.document_service import open_document,render as render_document,page_size
from config.app_config import DOCS
def render():
 tabs=st.tabs(['Inventario','Editor visual','Probar perfil','Cargar perfil nuevo','Prompt IA'])
 profiles=list_profiles()
 with tabs[0]:st.dataframe(profiles,use_container_width=True)
 with tabs[1]:
  name=st.selectbox('Perfil',[p['archivo'] for p in profiles]);up=st.file_uploader('Documento de prueba',type=['pdf','png','jpg','jpeg']);password=st.text_input('Contraseña',type='password');
  if up:
   try:
    doc=open_document(up.getvalue(),up.name,password);p=load(name);page=st.selectbox('Página',[int(k)+1 for k in p['pages']])-1;field=st.selectbox('Campo',list(p['pages'][str(page)]['columns']));im=render_document(doc,page);st.image(im,use_container_width=True,caption=f'Página {page+1} · campo {field}');st.info('La edición visual conserva el JSON original. Guarde cambios como una nueva versión de perfil.')
   except Exception as e:st.error(str(e))
 with tabs[2]:st.info('Use un documento conocido para comparar la extracción antes y después de ajustar el perfil.')
 with tabs[3]:
  method=st.radio('Método',['Archivo JSON','Pegar JSON'],horizontal=True);data=None
  if method=='Archivo JSON':
   f=st.file_uploader('Perfil JSON',type=['json'],key='profile_json')
   if f:
    try:data=json.loads(f.getvalue().decode())
    except Exception as e:st.error(str(e))
  else:
   text=st.text_area('Contenido JSON',height=300)
   if text:
    try:data=json.loads(text)
    except Exception as e:st.error(str(e))
  if data:
   errors=validate(data)
   if errors:[st.error(x) for x in errors]
   elif st.button('Instalar perfil nuevo'):name,errors=install(data);st.success(f'Perfil instalado: {name}') if name else st.error('; '.join(errors))
 with tabs[4]:st.text_area('Prompt completo', (DOCS/'PROMPT_CREAR_PERFIL.md').read_text(encoding='utf-8'),height=600)
