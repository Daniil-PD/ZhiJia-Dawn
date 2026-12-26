"""Build locally by default. Only --upload touches the original controller."""
from pathlib import Path
import argparse,gzip,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'alarm'
DEST=ROOT/'outputs'/'firmware'
MODULES='connect indicator modes plan radio service storage timesync web'.split()

def build():
    DEST.mkdir(parents=True,exist_ok=True)
    compiler=[sys.executable,'-m','mpy_cross']
    version=subprocess.check_output(compiler+['--version'],stderr=subprocess.STDOUT)
    if b'v1.25.0 ' not in version:raise RuntimeError(version)
    files={}
    for name in MODULES:
        target=DEST/(name+'.mpy')
        subprocess.run(compiler+['-s',name+'.py','-o',str(target),str(SRC/(name+'.py'))],check=True)
        files[target.name]=target.read_bytes()
    files['index.html']=(SRC/'index.html').read_bytes()
    from translate_panel import english
    files['en.html']=english(files['index.html'].decode()).encode()
    for name in ('index.html','en.html'):
        files[name+'.gz']=gzip.compress(files[name],compresslevel=9,mtime=0)
    folder='fw_'+hashlib.sha256(b''.join(files.values())).hexdigest()[:12]
    main=(SRC/'main.py').read_text().replace('    import service\n',
        "    sys.path.insert(0,'/"+folder+"')\n    import service\n    service.ui_path='/"+folder+"/index.html'\n")
    files['main.py']=main.encode()
    for name,data in files.items():(DEST/name).write_bytes(data)
    subprocess.run(compiler+['-o',str(DEST/'main.check.mpy'),str(DEST/'main.py')],check=True)
    (DEST/'main.check.mpy').unlink()
    print(folder,sum(map(len,files.values())),'bytes')
    return folder,files

def upload(folder,files):
    from board import execute, board_check
    def run(code):
        execute(f"""import machine,os,gc,sys
{board_check()}
assert sys.implementation.version[:2]==(1,25)
if globals().get('wdt'):wdt.feed()
gc.collect()
"""+code)
    run("assert 'key.py' in os.listdir() or 'setup.dat' in os.listdir()\nif %r not in os.listdir():os.mkdir(%r)"%(folder,folder))
    for name,data in files.items():
        path='main.py' if name=='main.py' else folder+'/'+name
        for offset in range(0,len(data),1800):
            part=data[offset:offset+1800]
            run("with open('update.tmp',%r) as f:assert f.write(%r)==%d"%('ab' if offset else 'wb',part,len(part)))
        run("""import hashlib
h=hashlib.sha256()
with open('update.tmp','rb') as f:
 while True:
  b=f.read(512)
  if not b:break
  h.update(b)
assert h.digest()==%r
os.rename('update.tmp',%r)
os.sync()
"""%(hashlib.sha256(data).digest(),path))
    print('Загрузка завершена. Выполните reboot.py.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--upload',action='store_true')
    args=parser.parse_args()
    folder,files=build()
    if args.upload:upload(folder,files)
