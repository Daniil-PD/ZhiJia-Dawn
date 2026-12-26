from board import execute, board_check
from pathlib import Path
import hashlib
names=['modes.py','plan.py','service.py','web.py','index.html']
for name in names:
    data=Path('alarm',name).read_bytes()
    for i in range(0,len(data),3000):
        part=data[i:i+3000]
        execute(f"import machine,gc,os;{board_check()};gc.collect();f=open(%r,%r);print(f.write(%r));f.close()"%(name+'.tmp','ab' if i else 'wb',part))
    execute("""import hashlib,gc
gc.collect()
h=hashlib.sha256()
with open(%r,'rb') as f:
 while True:
  b=f.read(1024)
  if not b:break
  h.update(b)
assert h.digest()==%r
print('verified',%r)"""%(name+'.tmp',hashlib.sha256(data).digest(),name))
execute("import os\nfor n in %r:os.rename(n+'.tmp',n)\nos.sync()"%names)
