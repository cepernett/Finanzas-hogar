(()=>{
 const view=document.querySelector('#view');let scheduled;
 function make(tag,text){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e}
 async function api(path,body){const r=await fetch(path,{method:body===undefined?'GET':'POST',headers:body===undefined?{}:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body)});const data=await r.json();if(!r.ok)throw Error(data.error||'Error de servidor');return data}
 function button(text,fn){const b=make('button',text);b.type='button';b.className='chip';b.addEventListener('click',fn);return b}
 function status(area,text){let s=area.querySelector('.centro-status');if(!s){s=make('p');s.className='centro-status';s.setAttribute('role','status');area.append(s)}s.textContent=text}
 function input(label,type='text'){const l=make('label',label+' '),i=make('input');i.type=type;i.className='centro-input';l.append(i);return [l,i]}
 async function build(){
  const doc=document.querySelector('#doc');if(!doc||!doc.textContent.includes('Recepción unificada'))return;
  if(doc.querySelector('#centro-v4'))return;
  const root=make('section');root.id='centro-v4';root.className='card';root.append(make('h3','Recepción de documentos y WhatsApp'));
  const tabs=make('div');tabs.className='centro-tabs';root.append(tabs);
  const pane=make('div');root.append(pane);
  const modes=['Recepción','Prompt WhatsApp','Perfiles'];
  async function select(mode){pane.replaceChildren();[...tabs.children].forEach((b,i)=>b.classList.toggle('selected',modes[i]===mode));
   if(mode==='Recepción'){
    pane.append(make('p','Pegue un mensaje financiero o cargue un PDF, TXT o CSV. Los resultados quedan pendientes de revisión; no se consolidan movimientos.'));
    const text=make('textarea');text.placeholder='#GASTO 2026-12-15 | Cuenta | 25000 | Alimentación | Mercado | Descripción | Persona | Comercio';text.rows=5;text.className='centro-text';pane.append(text);
    pane.append(button('Interpretar WhatsApp',async()=>{try{const d=await api('/api/centro/whatsapp',{texto:text.value});status(pane,`${d.interpretados.length} interpretados; ${d.errores.length} errores; 0 consolidados`);const pre=make('pre',JSON.stringify(d,null,2));pre.className='centro-preview';pane.append(pre)}catch(e){status(pane,e.message)}}));
    const row=make('div');row.className='centro-row';const [fl,file]=input('Documento PDF, TXT o CSV','file');file.accept='.pdf,.txt,.csv,.png,.jpg,.jpeg,.webp';const [pl,password]=input('Contraseña si es necesaria','password');row.append(fl,pl);pane.append(row);
    const preview=make('div');preview.className='centro-preview';pane.append(button('Extraer y previsualizar',async()=>{
     const f=file.files[0];if(!f){status(pane,'Seleccione un documento');return}if(f.size>8000000){status(pane,'Máximo 8 MB');return}
     try{const headers={'X-Filename':f.name};if(password.value)headers['X-Document-Password']=password.value;
      const response=await fetch('/api/centro/documento',{method:'POST',headers,body:f});const data=await response.json();password.value='';
      if(data.estado==='requiere_contrasena'){status(pane,'El documento está protegido. Escriba la contraseña y vuelva a extraer.');return}
      if(data.estado==='contrasena_incorrecta'){status(pane,'Contraseña incorrecta. Inténtelo nuevamente.');return}
      if(data.estado!=='pendiente_revision'){status(pane,data.mensaje||data.estado);return}
      status(pane,'Documento interpretado. Perfil sugerido: '+(data.perfil_sugerido||'sin coincidencia única; seleccione manualmente')+'. Pendiente de revisión.');preview.replaceChildren();
        if(data.preview_b64){const bytes=Uint8Array.from(atob(data.preview_b64),c=>c.charCodeAt(0));const url=URL.createObjectURL(new Blob([bytes],{type:data.preview_mime}));const visual=make(data.preview_mime==='application/pdf'?'iframe':'img');visual.src=url;visual.style.width='100%';visual.style.height='520px';visual.title='Documento original';preview.append(visual);visual.addEventListener('load',()=>setTimeout(()=>URL.revokeObjectURL(url),30000),{once:true})}
        else preview.textContent=data.texto||'(Documento sin texto extraíble; requiere OCR)';
     }catch(e){status(pane,'Error de conexión: '+e.message)}
    }));pane.append(preview);
   }else if(mode==='Prompt WhatsApp'){
    pane.append(make('p','Prompt único construido con cuentas, titulares, categorías, subcategorías y monedas de la base abierta.'));
    const area=make('textarea');area.rows=17;area.className='centro-text';pane.append(area);
    try{area.value=(await api('/api/centro/prompt')).prompt}catch(e){status(pane,e.message)}
    pane.append(button('Copiar prompt',async()=>{try{await navigator.clipboard.writeText(area.value);status(pane,'Copiado')}catch(e){area.select();status(pane,'Texto seleccionado para copiar')}}));
   }else{
    pane.append(make('p','Perfiles de demostración. Cree, edite, active/desactive y previsualice el texto de ejemplo. La identificación utiliza una coincidencia literal de patrón, no reglas OCR completas.'));
    const selectProfile=make('select');pane.append(selectProfile);
    const fields={};for(const [name,label] of [['nombre','Nombre'],['entidad','Entidad'],['patron','Texto identificador'],['ejemplo','Documento de ejemplo (texto)']]){
     const l=make('label',label);const el=name==='ejemplo'?make('textarea'):make('input');if(name==='ejemplo')el.rows=6;el.className='centro-input';l.append(el);pane.append(l);fields[name]=el}
    const active=input('Activo','checkbox');active[1].checked=true;pane.append(active[0]);const pre=make('pre');pre.className='centro-preview';pane.append(make('h4','Previsualización de ejemplo'),pre);
    let profiles=[];async function refresh(){profiles=(await api('/api/centro/perfiles')).perfiles;selectProfile.replaceChildren(new Option('Nuevo perfil',''));profiles.forEach(p=>selectProfile.add(new Option(p.nombre,String(p.id))))}
    selectProfile.addEventListener('change',()=>{const p=profiles.find(p=>String(p.id)===selectProfile.value);for(const k in fields)fields[k].value=p?.[k]||'';active[1].checked=!!(p?.activo??1);pre.textContent=p?.ejemplo||'Sin ejemplo'});
    fields.ejemplo.addEventListener('input',()=>pre.textContent=fields.ejemplo.value);
    pane.append(button('Guardar perfil',async()=>{try{const payload={id:selectProfile.value?Number(selectProfile.value):null,activo:active[1].checked};for(const k in fields)payload[k]=fields[k].value;await api('/api/centro/perfil',payload);await refresh();status(pane,'Perfil guardado en DEMO')}catch(e){status(pane,e.message)}}));
    try{await refresh()}catch(e){status(pane,e.message)}
   }
  }
  modes.forEach(mode=>tabs.append(button(mode,()=>select(mode))));
  doc.replaceChildren(root);await select('Recepción');
 }
 new MutationObserver(()=>{clearTimeout(scheduled);scheduled=setTimeout(()=>build().catch(console.error),80)}).observe(view,{childList:true,subtree:false});build().catch(console.error);
})();
