(()=>{const root=document.querySelector('#view');let timer;
async function mount(){if(window.__v4PageIndex!==4||root.querySelector('#v4-recurrent-suggestions'))return;
const panel=document.createElement('section');panel.id='v4-recurrent-suggestions';panel.className='card';
const heading=document.createElement('h3');heading.textContent='Sugerencias de recurrentes · umbral 5 %';panel.append(heading);
const caption=document.createElement('p');caption.textContent='Las sugerencias no modifican presupuestos. Requieren aprobación antes de aplicar cualquier cambio.';panel.append(caption);
const response=await fetch('/api/recurrentes/sugerencias');const result=await response.json();
if(!response.ok)throw Error('No se pudieron consultar las sugerencias');
if(!result.sugerencias.length){panel.append(document.createTextNode('Sin desviaciones superiores al 5 %.'));root.append(panel);return}
const t=document.createElement('table');const h=document.createElement('tr');['Concepto','Esperado','Observado','Desviación','Estado'].forEach(k=>{const th=document.createElement('th');th.textContent=k;h.append(th)});t.append(h);
result.sugerencias.forEach(r=>{const tr=document.createElement('tr');[r.concepto,r.esperado,r.observado,r.desviacion_pct+' %','Pendiente de aprobación'].forEach(v=>{const td=document.createElement('td');td.textContent=v;tr.append(td)});t.append(tr)});panel.append(t);root.append(panel)
}
new MutationObserver(()=>{clearTimeout(timer);timer=setTimeout(()=>mount().catch(console.error),80)}).observe(root,{childList:true,subtree:false});mount()})();
