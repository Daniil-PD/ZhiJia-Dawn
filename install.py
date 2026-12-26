from board import execute, board_check
from pathlib import Path
import time,sys
def push(files):
    parts=["import machine,os,gc,time",board_check()]
    for file in files:
        b=Path('alarm',file).read_bytes()
        parts.append("f=open('stage','wb')")
        for i in range(0,len(b),512):parts.append('_=f.write(%r)'%b[i:i+512])
        parts.extend(["f.close()","os.rename('stage',%r)"%file,"print(%r,os.stat(%r)[6])"%(file,file)])
    parts.append("os.sync()")
    execute('\n'.join(parts))
if __name__=='__main__':
    for name in sys.argv[1:]: push([name])
