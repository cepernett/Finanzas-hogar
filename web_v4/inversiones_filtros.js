(()=>{const view=document.querySelector('#view');let timer;
function mount(){if(window.__v4PageIndex!==6||view.querySelector('#v4-inv-filter'))return;const table=[...view.querySelectorAll('table')][0];if(!table)return;
const label=document.createElement('label');label.id='v4-inv-filter';label.textContent='Filtrar productos de inversión: ';
const input=document.createElement('input');input.placeholder='Nombre, titular o moneda';input.setAttribute('aria-label','Filtrar inversiones');input.style.cssText='padding:8px;border-radius:8px;background:#142a45;color:white;border:1px solid #6b86a2';label.append(input);table.parentElement.parentElement.insertBefore(label,table.parentElement);
input.addEventListener('input',()=>{const q=input.value.toLowerCase();[...table.querySelectorAll('tr')].slice(1).forEach(row=>{row.hidden=!row.textContent.toLowerCase().includes(q)})});}
new MutationObserver(()=>{clearTimeout(timer);timer=setTimeout(mount,70)}).observe(view,{childList:true,subtree:false});mount();})();
