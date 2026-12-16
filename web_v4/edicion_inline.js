(()=>{
const view=document.querySelector('#view');
const pages={0:'cuentas',1:'presupuestos',2:'eventos_flujo',3:'eventos_flujo',4:'reglas_flujo',6:'inversiones',7:'precios'};
const numbers=new Set(['saldo_inicial','monto','presupuesto_mensual','presupuesto_anual','capital_aportado','valor_actual','precio_total','precio_comparable','valor_esperado','valor_proyectado']);
let timer=0,sequence=0;
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function mount(){
 const page=window.__v4PageIndex,table=pages[page],seq=++sequence;
 if(!table||view.querySelector('.v4-edit-ready'))return;
 const cards=[...view.querySelectorAll('.card')];
 let target=cards.find(c=>c.querySelector('table')&& (page===1?c.textContent.includes('Conceptos'):page===7?c.textContent.includes('Precios'):true));
 if(!target)return;
 const [data,meta]=await Promise.all([fetch('/api/tabla/'+table).then(r=>r.json()),fetch('/api/demo/esquema/'+table).then(r=>r.json())]);
 if(seq!==sequence||!target.isConnected)return;
 const records=data.registros||[],cols=Object.keys(meta.columnas||{}).filter(k=>records.some(r=>k in r));
 if(!records.length||!cols.length)return;
 const existing=target.querySelector('table');if(existing)existing.closest('.scroll')?.remove();else return;
 target.classList.add('v4-edit-ready');
 const help=document.createElement('p');help.className='muted';help.textContent='Edite directamente las celdas. Puede cambiar varios campos y guardar una sola vez. Datos de demostración.';
 const controls=document.createElement('div');controls.className='v4-edit-actions';
 const save=document.createElement('button');save.type='button';save.className='chip primary';save.textContent='Guardar cambios';
 const cancel=document.createElement('button');cancel.type='button';cancel.className='chip';cancel.textContent='Descartar';
 const status=document.createElement('span');status.setAttribute('role','status');controls.append(save,cancel,status);
 target.append(help,controls);
 const wrapper=document.createElement('div');wrapper.className='scroll';target.append(wrapper);
 let changes=new Map();let shown=records;
 const filter=document.createElement('input');filter.placeholder='Filtrar registros por cualquier campo';filter.setAttribute('aria-label','Filtrar registros');
 if(page===7){target.insertBefore(filter,wrapper);filter.addEventListener('input',()=>{shown=records.filter(r=>Object.values(r).some(v=>String(v??'').toLowerCase().includes(filter.value.toLowerCase())));draw()})}
 function draw(){
  wrapper.replaceChildren();const t=document.createElement('table'),h=document.createElement('tr');
  cols.forEach(k=>{let th=document.createElement('th');th.textContent=k.replaceAll('_',' ');h.append(th)});
  if(page===7){let th=document.createElement('th');th.textContent='Comparación';h.append(th)}t.append(h);
  const best=new Map();if(page===7)for(const r of records){let key=String(r.producto_normalizado||'').toLowerCase();let price=Number(r.precio_comparable);if(key&&Number.isFinite(price)&&(!best.has(key)||price<best.get(key)))best.set(key,price)}
  shown.forEach(r=>{let tr=document.createElement('tr');cols.forEach(k=>{let td=document.createElement('td'),input=document.createElement('input');input.className='v4-inline-cell';input.value=r[k]??'';input.setAttribute('aria-label',k+' registro '+r.id);if(numbers.has(k)){input.type='number';input.step='any';input.min='0'}
   input.addEventListener('input',()=>{let entry=changes.get(r.id)||{id:r.id,changes:{},previous:{}};let old=r[k]??'';if(input.value===String(old)){delete entry.changes[k];delete entry.previous[k]}else{entry.changes[k]=input.value;entry.previous[k]=old}if(Object.keys(entry.changes).length)changes.set(r.id,entry);else changes.delete(r.id);input.classList.toggle('changed',input.value!==String(old));status.textContent=changes.size+' registros pendientes'});td.append(input);tr.append(td)});
   if(page===7){let td=document.createElement('td');let value=Number(r.precio_comparable);td.textContent=Number.isFinite(value)&&value===best.get(String(r.producto_normalizado||'').toLowerCase())?'✓ Mejor precio unitario':'';tr.append(td)}t.append(tr)});
  wrapper.append(t)
 }
 save.addEventListener('click',async()=>{if(!changes.size){status.textContent='Sin cambios';return}save.disabled=true;try{const res=await fetch('/api/demo/editar-lote',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({tabla:table,cambios:[...changes.values()]})});const body=await res.json();if(!res.ok)throw Error(body.error||'No se pudo guardar');status.textContent='Guardado en base de demostración';changes.clear();const latest=await fetch('/api/tabla/'+table).then(r=>r.json());records.splice(0,records.length,...latest.registros);shown=records;draw()}catch(e){status.textContent=e.message}finally{save.disabled=false}});
 cancel.addEventListener('click',()=>{changes.clear();status.textContent='Cambios descartados';draw()});draw();
}
new MutationObserver(()=>{clearTimeout(timer);timer=setTimeout(()=>mount().catch(console.error),80)}).observe(view,{childList:true,subtree:false});
})();
