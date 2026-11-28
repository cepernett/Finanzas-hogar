import pandas as pd,streamlit as st
from st_aggrid import AgGrid,GridOptionsBuilder,GridUpdateMode
from services.database import read,bulk
def render():
 tabs=st.tabs(['Movimientos pendientes','Compras pendientes'])
 with tabs[0]:
  m=read('movimientos');view=m[~m.estado.isin(['confirmado','conciliado'])] if not m.empty else m
  if view.empty:st.info('Sin movimientos pendientes.')
  else:
   all_rows=st.checkbox('Seleccionar todos los registros mostrados');gb=GridOptionsBuilder.from_dataframe(view);gb.configure_selection('multiple',use_checkbox=True);g=AgGrid(view,gridOptions=gb.build(),update_mode=GridUpdateMode.SELECTION_CHANGED,height=420,use_container_width=True);sel=pd.DataFrame(g.get('selected_rows',[]));ids=view.id.tolist() if all_rows else (sel.id.tolist() if not sel.empty else []);typ=st.selectbox('Tipo',['Conservar tipo actual','gasto','ingreso','transferencia','reembolso']);cat=st.text_input('Categoría sugerida o manual','Otros');sub=st.text_input('Subcategoría sugerida o manual','Pendiente de detalle')
   if st.button('Confirmar movimientos'):
    changes={'estado':'confirmado','categoria':cat or 'Otros','subcategoria':sub or 'Pendiente de detalle'}
    if typ!='Conservar tipo actual':changes['tipo']=typ
    bulk(ids,changes);st.success(f'{len(ids)} movimientos confirmados.')
 with tabs[1]:
  c=read('compras');p=c[c.estado!='conciliada'] if not c.empty else c
  if p.empty:st.info('Sin compras pendientes.')
  else:st.dataframe(p,use_container_width=True);st.info('Las compras detalladas se concilian con el movimiento real en Conciliar compra y pago. No se duplican como gasto.')
