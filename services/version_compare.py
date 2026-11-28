from pathlib import Path
import hashlib,ast
def manifest(root):
 out={};root=Path(root)
 for p in root.rglob('*'):
  if p.is_file() and '.venv' not in p.parts and '__pycache__' not in p.parts:
   rel=p.relative_to(root).as_posix();b=p.read_bytes();item={'sha256':hashlib.sha256(b).hexdigest()}
   if p.suffix=='.py':
    try:item['functions']=[x.name for x in ast.walk(ast.parse(b.decode())) if isinstance(x,ast.FunctionDef)]
    except:item['functions']=[]
   out[rel]=item
 return out
def compare(old,new):
 a,b=manifest(old),manifest(new);removed=sorted(set(a)-set(b));added=sorted(set(b)-set(a));modified=sorted(x for x in set(a)&set(b) if a[x]['sha256']!=b[x]['sha256']);lost={x:sorted(set(a[x].get('functions',[]))-set(b[x].get('functions',[]))) for x in modified};lost={k:v for k,v in lost.items() if v};return {'archivos_eliminados':removed,'archivos_agregados':added,'archivos_modificados':modified,'funciones_eliminadas':lost,'regresion_critica':bool(removed or lost)}
