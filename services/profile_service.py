import json,re
from config.app_config import PROFILES
def list_profiles():
 out=[]
 for p in sorted(PROFILES.glob('*.json')):
  try:x=json.loads(p.read_text(encoding='utf-8'));out.append({'archivo':p.name,'nombre':x['nombre'],'version_perfil':x.get('version_perfil',1),'paginas':len(x['pages'])})
  except:pass
 return out
def load(name):return json.loads((PROFILES/name).read_text(encoding='utf-8'))
def identify(text):
 best=None
 for p in list_profiles():
  x=load(p['archivo']);score=sum(k.upper() in text.upper() for k in x.get('identificacion',{}).get('textos',[]))
  if best is None or score>best[0]:best=(score,p)
 return best[1] if best and best[0] else None
def validate(x):
 req={'nombre','doc_type','version_perfil','base_referencia','configuracion_fecha','pages'};return [f'Falta {k}' for k in req-set(x)]
def install(x):
 e=validate(x)
 if e:return None,e
 n=re.sub(r'\W+','_',x['nombre'].lower()).strip('_')+'.json';(PROFILES/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8');return n,[]
