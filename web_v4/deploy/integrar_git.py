"""Safe Git candidate creation from external V4 package.
Never merges main or copies SQLite. Publishes a clearly marked WIP branch only after automated tests.
"""
from pathlib import Path
import os,subprocess,tempfile,shutil,sys,hashlib
HERE=Path(__file__).resolve().parent
PACKAGE=HERE.parent
REPORT=HERE/'INFORME_GIT_V4.txt'
BASE='feature/MEJ-002-recepcion-unica-correccion-tupla'
BRANCH='feature/HU-017-V4-web-validacion'
EXCLUDE={'__pycache__','demo_temporal.db','documentos_demo','.git','*.pyc'}
def run(root,*args,check=True):
 p=subprocess.run(['git',*args],cwd=root,text=True,capture_output=True,errors='replace')
 if check and p.returncode:raise RuntimeError('Git '+' '.join(args)+': '+p.stderr)
 return p

def main():
 REPORT.write_text('HU-017 V4 | Integracion controlada\n',encoding='utf-8')
 repos=[p for p in PACKAGE.parent.iterdir() if p.is_dir() and (p/'.git').exists() and (p/'app.py').is_file()]
 if len(repos)!=1:raise RuntimeError('Debe existir una sola carpeta Finanzas_Familiares junto a FHL_V4_Web.')
 repo=repos[0]
 remote=run(repo,'remote','get-url','origin').stdout.strip().lower().removesuffix('.git')
 if not remote.endswith('github.com/cepernett/finanzas-hogar'):raise RuntimeError('Remoto no autorizado')
 run(repo,'fetch','origin')
 if run(repo,'show-ref','--verify','--quiet','refs/heads/'+BRANCH,check=False).returncode==0:
  raise RuntimeError('La rama HU-017 ya existe; no se sobrescribe')
 run(repo,'rev-parse','--verify','origin/'+BASE)
 target=Path(tempfile.mkdtemp(prefix='FHL_HU017_GIT_'))
 run(repo,'worktree','add','-b',BRANCH,str(target),'origin/'+BASE)
 destination=target/'web_v4'
 shutil.copytree(PACKAGE,destination,ignore=shutil.ignore_patterns('__pycache__','*.pyc','demo_temporal.db','documentos_demo','INFORME_GIT_V4.txt'))
 # Test the delivered V4 in its own isolated directory; no production DB.
 env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
 result=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=destination,text=True,capture_output=True,env=env,errors='replace')
 with REPORT.open('a',encoding='utf-8') as f:f.write(result.stdout+'\n'+result.stderr+'\n')
 if result.returncode:raise RuntimeError('Pruebas V4 fallidas; no se registra commit')
 run(target,'add','--','web_v4')
 run(target,'commit','-m','HU-017 WIP: V4 web candidato no aprobado')
 run(target,'push','-u','origin',BRANCH)
 with REPORT.open('a',encoding='utf-8') as f:
  f.write('[OK] Rama local creada: '+BRANCH+'\n')
  f.write('[OK] Commit y push de rama WIP realizados. main no se ha fusionado.\n')
  f.write('[PENDIENTE] Validacion funcional y financiera integral antes de integrar en main.\n')
 print(REPORT.read_text(encoding='utf-8')[-1100:])
 print('Worktree:',target)
if __name__=='__main__':
 try:main()
 except Exception as e:
  with REPORT.open('a',encoding='utf-8') as f:f.write('[ERROR] '+str(e)+'\n')
  print('[ERROR]',e);sys.exit(1)
