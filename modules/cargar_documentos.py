from uuid import uuid4
import hashlib,datetime,pandas as pd,streamlit as st
from st_aggrid import AgGrid,GridOptionsBuilder,GridUpdateMode,JsCode
from services.document_service import open_document,render as render_document,words,mark,page_size
from services.profile_service import list_profiles,load,identify
from services.ocr_service import extract,scaled
from services.date_service import normalize
from services.database import append,options
from services.income_classification_service import suggest_income
from services.number_service import parse_money
# FUNCIONES DEL MÓDULO
def init_state():
 for k,v in {'doc':None,'rows':[],'profile':None,'active_row':'','active_field':'','upload_key':0}.items():
  if 'documents_'+k not in st.session_state:st.session_state['documents_'+k]=v
def sync_rows(data):
 rowmap={r['_row_id']:r for r in st.session_state.documents_rows}
 for _,r in data.iterrows():
  rid=r['_row_id']
  if rid in rowmap:
   for col in [x for x in data.columns if not x.startswith('_')]:rowmap[rid][col]=r.get(col,'')
   if str(r.get('_active_field','')):st.session_state.documents_active_row=rid;st.session_state.documents_active_field=str(r['_active_field'])
 st.session_state.documents_rows=list(rowmap.values())
def render():
 init_state()
 # BLOQUE VISUAL
 up=st.file_uploader('PDF o imagen',type=['pdf','png','jpg','jpeg'],key='docup'+str(st.session_state.documents_upload_key));password=st.text_input('Contraseña',type='password');a,b,c,d=st.columns(4);accounts=options('cuentas','nombre');owners=options('cuentas','propietario');entities=options('cuentas','entidad');owner_mode=a.selectbox('Propietario',['Seleccionar existente','Escribir otro']);owner=a.selectbox('Propietario registrado',owners) if owner_mode=='Seleccionar existente' and owners else a.text_input('Propietario manual');entity_mode=b.selectbox('Entidad',['Seleccionar existente','Escribir otra']);entity=b.selectbox('Entidad registrada',entities) if entity_mode=='Seleccionar existente' and entities else b.text_input('Entidad u origen manual',help='Para una colilla de pago use la empresa o empleador como entidad de origen.');account_mode=c.selectbox('Cuenta destino',['Seleccionar existente','Escribir otra']);account=c.selectbox('Cuenta registrada',accounts) if account_mode=='Seleccionar existente' and accounts else c.text_input('Cuenta destino manual',help='Para una colilla use la cuenta bancaria donde se recibe la nómina.');year=d.number_input('Año para fechas sin año',1900,2100,datetime.date.today().year)
 if st.button('Nuevo documento'):st.session_state.documents_doc=None;st.session_state.documents_rows=[];st.session_state.documents_upload_key+=1;st.rerun()
 if up and st.button('Abrir documento',type='primary'):
  try:
   doc=open_document(up.getvalue(),up.name,password);st.session_state.documents_doc=doc;s=identify(' '.join(x['text'] for x in words(doc,0)));st.session_state.documents_profile=s['archivo'] if s else None;st.success('Documento abierto.')
  except Exception as e:st.error(str(e))
 doc=st.session_state.documents_doc
 if not doc:return
 profiles=list_profiles();names=[p['archivo'] for p in profiles];sel=st.selectbox('Perfil',names,index=names.index(st.session_state.documents_profile) if st.session_state.documents_profile in names else 0)
 if st.button('Extraer'):
  p=load(sel);rows=[]
  for key,model in p['pages'].items():
   if int(key)<doc['pages']:
    extracted_rows=extract(doc,int(key),p,model)
    if not isinstance(extracted_rows,list) or any(not isinstance(item,dict) for item in extracted_rows):
     raise TypeError('La extracción debe devolver una lista de registros.')
    rows.extend(extracted_rows)
  for r in rows:r['Procesar']=True;r['_active_field']='';r['fecha_original']=str(r.get(p['configuracion_fecha'].get('campo_origen','fecha'),''));r['fecha_normalizada']=normalize(r['fecha_original'],year,mode=p['configuracion_fecha'].get('modo','por_fila'))
  st.session_state.documents_rows=rows;st.session_state.documents_profile=sel;st.session_state.documents_active_row=rows[0]['_row_id'] if rows else ''
 rows=st.session_state.documents_rows
 if not rows:st.image(render_document(doc,0),use_container_width=True);return
 p=load(st.session_state.documents_profile);raw=pd.DataFrame([{k:v for k,v in r.items() if k!='_boxes'} for r in rows]);user=[x for x in raw if not x.startswith('_')];display=user+['_page','_row_id','_active_field'];gb=GridOptionsBuilder.from_dataframe(raw[display]);gb.configure_default_column(editable=True,resizable=True,filter=True);[gb.configure_column(x,hide=True) for x in ['_page','_row_id','_active_field']];gb.configure_selection('multiple',use_checkbox=True);gb.configure_grid_options(singleClickEdit=True,onCellClicked=JsCode("function(p){if(p.colDef.field&&!p.colDef.field.startsWith('_'))p.node.setDataValue('_active_field',p.colDef.field);}"));g=AgGrid(raw[display],gridOptions=gb.build(),update_mode=GridUpdateMode.MODEL_CHANGED|GridUpdateMode.SELECTION_CHANGED,allow_unsafe_jscode=True,height=430,use_container_width=True,key='document_grid');data=pd.DataFrame(g['data']);sync_rows(data);rows=st.session_state.documents_rows;rowmap={r['_row_id']:r for r in rows};rec=rowmap.get(st.session_state.documents_active_row,rows[0]);valid=[x for x in user if x not in ('Procesar','fecha_original','fecha_normalizada')];field=st.session_state.documents_active_field if st.session_state.documents_active_field in valid else valid[0];page=int(rec['_page']);model=p['pages'].get(str(page),{'table_rects':[],'columns':{}});m=scaled(p,model,page_size(doc,page));st.image(mark(doc,page,m['table_rects'][0] if m['table_rects'] else None,m['columns'].get(field,[None])[0],rec['_boxes'].get(field)),use_container_width=True,caption=f'Página {page+1} · {field}')
 selected=pd.DataFrame(g.get('selected_rows',[]));ids=set(selected['_row_id']) if not selected.empty else set();stats=st.columns(4);stats[0].metric('Detectadas',len(rows));stats[1].metric('Procesar',sum(bool(r.get('Procesar')) for r in rows));stats[2].metric('Omitidas',sum(not bool(r.get('Procesar')) for r in rows));stats[3].metric('Seleccionadas',len(ids));a,b=st.columns(2)
 if a.button('Eliminar filas seleccionadas'):
  if not ids:st.warning('No hay filas seleccionadas.')
  else:st.session_state.documents_rows=[r for r in rows if r['_row_id'] not in ids];st.rerun()
 if b.button('Agregar fila manual'):
  rid='manual-'+uuid4().hex[:8];q={x:'' for x in user};q.update({'Procesar':True,'_page':0,'_row_id':rid,'_active_field':'','_boxes':{}});st.session_state.documents_rows.append(q);st.rerun()
 if st.button('Aprobar y enviar a revisión'):
  out=[];errors=[];did='DOC-'+uuid4().hex[:8]
  description_fields=['descripcion','concepto','producto','concepto_devengo','concepto_deduccion']
  value_fields=['valor_firmado','valor_transaccion','valor_total','valor_devengo','valor_deduccion']
  for position,r in enumerate(rows,1):
   if not r.get('Procesar'):continue
   desc=next((str(r.get(field,'')).strip() for field in description_fields if str(r.get(field,'')).strip()),'')
   value_field=next((field for field in value_fields if str(r.get(field,'')).strip()),None)
   raw_value=r.get(value_field,'') if value_field else ''
   if not desc:
    errors.append({'fila':position,'campo':'descripción','valor':'','motivo':'No se encontró descripción o concepto.'});continue
   if not value_field:
    errors.append({'fila':position,'campo':'valor','valor':'','motivo':'No se encontró un campo monetario compatible.'});continue
   try:val=parse_money(raw_value)
   except ValueError as exc:
    errors.append({'fila':position,'campo':value_field,'valor':raw_value,'motivo':str(exc)});continue
   out.append({'id':'MOV-'+uuid4().hex[:8],'documento_id':did,'hash_registro':hashlib.sha1((did+r['_row_id']).encode()).hexdigest(),'fecha_original':r.get('fecha_original'),'fecha_normalizada':r.get('fecha_normalizada'),'descripcion':desc,'cuenta':account,'cuenta_destino':'','propietario':owner,'entidad':entity,'valor':val,'saldo':0,'tipo':'gasto' if val<0 else 'ingreso','categoria':(suggest_income(desc)[0] if val>0 else 'Por clasificar'),'subcategoria':(suggest_income(desc)[1] if val>0 else ''),'estado':'pendiente_clasificacion','observaciones':f'Campo de valor: {value_field}; original: {raw_value}','origen':'Documento'})
  created=append('movimientos',pd.DataFrame(out)) if out else 0
  if created:st.success(f'{created} movimientos enviados al Centro de revisión. Aún no afectan el resumen confirmado hasta que se confirmen.')
  if errors:
   st.warning(f'{len(errors)} filas no se guardaron. Revise el detalle antes de cerrar o cargar otro documento.');st.dataframe(pd.DataFrame(errors),use_container_width=True)
  if not out:st.error('No se guardó ningún movimiento. La extracción permanece temporalmente en pantalla para que pueda corregir los campos y volver a aprobar.')
