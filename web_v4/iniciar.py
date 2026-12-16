"""Launch local read-only V4 web preview without changing the active repository."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import webbrowser
ROOT=Path(__file__).resolve().parent

def main():
    candidates=[p for p in ROOT.parent.iterdir() if p.is_dir() and (p/'.git').exists() and (p/'app.py').is_file()]
    if len(candidates)!=1:
        print('[ERROR] Coloque FHL_V4_Web junto a una sola carpeta Finanzas_Familiares.');return 1
    repo=candidates[0];db=repo/'database'/'finanzas.db'
    if not db.is_file():print('[ERROR] No se encontro la base.');return 1
    python=repo/'.venv/Scripts/python.exe'
    pointer=repo/'.runtime_env_path.txt'
    if pointer.exists():
        configured=Path(pointer.read_text(encoding='utf-8-sig').strip().strip('"'))
        if configured.is_file():python=configured
    if not python.is_file():
        python=Path(os.environ.get('LOCALAPPDATA',''))/'FinanzasFamiliares/venv/Scripts/python.exe'
    if not python.is_file():print('[ERROR] No se encontro el Python existente.');return 1
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    from backend.demo import create
    demo=ROOT/'demo_temporal.db'
    create(demo)
    env=os.environ.copy();env['FHL_V4_DB']=str(demo);env['FHL_V4_DEMO']='1'
    print('[INFO] V4 DEMO: base ficticia independiente y editable. La base financiera real no se modifica.')
    p=subprocess.Popen([str(python),str(ROOT/'backend'/'servidor_local.py'),str(port)],cwd=ROOT,env=env)
    try:
        time.sleep(3)
        if p.poll() is not None:
            print('[ERROR] El servidor local no pudo iniciar. No se instalaron dependencias.');return 1
        url='http://127.0.0.1:'+str(port)
        webbrowser.open(url)
        print('V4 abierta:',url)
        print('Pulse Enter para detener el servidor de prueba.')
        input();return 0
    finally:
        if p.poll() is None:p.terminate()
        try:p.wait(timeout=8)
        except subprocess.TimeoutExpired:p.kill()
if __name__=='__main__':sys.exit(main())
