import tempfile,pandas as pd,streamlit as st
from services.form_service import preview,import_form
from services.database import read,replace
from services.trm_service import consult,save
from services.reset_service import GROUPS,counts,reset_data,list_backups,restore_backup
from components.financial_table import editor,dataframe
def render():
 tabs=st.tabs(['Importar formulario','Cuentas','Inversiones','TRM','Reinicio y recuperación'])
 with tabs[0]:
  f=st.file_uploader('Formulario inicial',type=['xlsx'])
  if f and st.button('Analizar formulario'):
   with tempfile.NamedTemporaryFile(suffix='.xlsx',delete=False) as x:x.write(f.getvalue());path=x.name
   st.session_state.form_preview=preview(path)
  if 'form_preview' in st.session_state:
   st.info('Revise y edite la información antes de importarla. Puede agregar o eliminar filas en cada sección.')
   edited_preview={}
   for k,d in st.session_state.form_preview.items():
    st.subheader(k)
    edited_preview[k]=editor(d,'preview_'+k)
   st.session_state.form_preview=edited_preview
   if st.button('Importar configuración',type='primary'):
    try:st.success(str(import_form(st.session_state.form_preview)));st.rerun()
    except Exception as exc:st.error(f'No fue posible importar la configuración: {exc}')
 with tabs[1]:
  d=read('cuentas');e=editor(d,'cfg_accounts');
  if st.button('Guardar cuentas'):replace('cuentas',e);st.rerun()
 with tabs[2]:dataframe(read('inversiones'))
 with tabs[3]:
  fecha=st.date_input('Fecha TRM');manual=st.number_input('TRM manual',min_value=0.0,format='%.4f');a,b=st.columns(2)
  if a.button('Consultar en Internet'):
   try:v,raw=consult(fecha);st.session_state.trm=v;st.success(f'TRM consultada: $ {v:,.4f} COP por USD')
   except Exception as exc:st.error(str(exc))
  value=st.session_state.get('trm',manual)
  if b.button('Guardar TRM') and value:save(fecha,value,'Datos Abiertos Colombia' if 'trm' in st.session_state else 'Manual','TRM oficial' if 'trm' in st.session_state else 'Tasa manual');st.success('TRM guardada.');st.rerun()
  dataframe(read('tasas_cambio'))
 with tabs[4]:_render_reset()


def _render_reset():
 st.warning('Esta operación puede eliminar información financiera. Antes de borrar, la aplicación crea y valida una copia automática de la base de datos.')
 mode=st.radio('Alcance del reinicio',['Datos operativos','Configuración financiera','Selección manual','Todo'],horizontal=False,key='reset_mode')
 if mode=='Selección manual':
  all_tables=sorted(counts().keys())
  selected=st.multiselect('Tablas que se vaciarán',all_tables,key='reset_tables')
 else:selected=GROUPS[mode]
 impact=counts(selected)
 st.write('Registros que serán eliminados')
 dataframe(pd.DataFrame([{'tabla':k,'registros':v} for k,v in impact.items()]))
 phrase='ELIMINAR TODOS LOS DATOS' if mode=='Todo' else 'REINICIAR DATOS'
 accepted=st.checkbox('Entiendo que los datos seleccionados serán eliminados y que deberé usar una copia para recuperarlos.',key='reset_accept')
 typed=st.text_input(f'Escriba exactamente: {phrase}',key='reset_phrase')
 ready=accepted and typed==phrase and bool(selected)
 if st.button('Preparar reinicio',disabled=not ready,key='prepare_reset'):
  st.session_state.reset_armed=True
 if st.session_state.get('reset_armed'):
  st.error('Confirmación final: al continuar se creará una copia y después se vaciarán los datos seleccionados.')
  a,b=st.columns(2)
  if a.button('Sí, crear copia y reiniciar',type='primary',key='execute_reset'):
   try:
    result=reset_data(selected);st.session_state.reset_armed=False
    for key in list(st.session_state.keys()):
     if key not in ('reset_result',):
      if key.startswith(('form_','documents_','balance_','purchase_','simple_')):del st.session_state[key]
    st.session_state.reset_result=result;st.success('Copia creada y datos reiniciados correctamente.');st.rerun()
   except Exception as exc:st.error(f'No se realizó el reinicio: {exc}')
  if b.button('Cancelar',key='cancel_reset'):st.session_state.reset_armed=False;st.rerun()
 if 'reset_result' in st.session_state:
  result=st.session_state.reset_result;st.success('Último reinicio completado.');st.json(result)
 backups=list_backups()
 st.divider();st.subheader('Copias de seguridad')
 if not backups:st.info('Todavía no hay copias de seguridad.')
 else:
  chosen=st.selectbox('Copia disponible',[str(x) for x in backups],key='backup_choice')
  path=backups[[str(x) for x in backups].index(chosen)]
  st.download_button('Descargar copia',path.read_bytes(),file_name=path.name,mime='application/octet-stream')
  restore_accept=st.checkbox('Entiendo que restaurar reemplazará los datos actuales.',key='restore_accept')
  restore_phrase=st.text_input('Escriba RESTAURAR COPIA',key='restore_phrase')
  if st.button('Restaurar copia seleccionada',disabled=not (restore_accept and restore_phrase=='RESTAURAR COPIA'),key='restore_backup'):
   try:st.success(str(restore_backup(path)));st.rerun()
   except Exception as exc:st.error(f'No fue posible restaurar: {exc}')
