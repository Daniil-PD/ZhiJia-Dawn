from board import execute, board_check
from pathlib import Path
b=Path('alarm/index.html').read_bytes()
for i in range(0,len(b),3200):
    chunk=b[i:i+3200]
    execute(f"import machine,gc,os;{board_check()};gc.collect();f=open('ui.tmp',%r);print(f.write(%r));f.close()" % ('ab' if i else 'wb',chunk))
execute("assert os.stat('ui.tmp')[6]==%d;os.rename('ui.tmp','index.html');os.sync()"%len(b))
