import asyncio as aio
from types import SimpleNamespace as NS
from unittest.mock import patch
import indicator

async def check():
    out=[]
    s=NS(faults={},wdt=True,storage=NS(warnings={}),wifi=['saved'],trial=None,
         sta=NS(isconnected=lambda:True,status=lambda key:-66),valid=lambda:True,
         ntp_error=False,error='',led=NS(value=out.append),signalling=False)
    assert indicator.code(s)==0
    s.error='BLE'
    assert indicator.code(s)==7
    s.ntp_error=True
    assert indicator.code(s)==5
    s.sta.status=lambda key:-82
    assert indicator.code(s)==3
    s.sta.isconnected=lambda:False
    assert indicator.code(s)==2
    s.faults['web']=True
    assert indicator.code(s)==4
    s.storage.warnings['schedule']='backup'
    assert indicator.code(s)==6
    async def immediate(ms):pass
    with patch.object(aio,'sleep_ms',immediate,create=True):
        for n in range(2,8):
            out.clear()
            await indicator.burst(s,n)
            assert out==[1]+[0,1]*n+[1] and not s.signalling
    print('indicator OK')
if __name__=='__main__':aio.run(check())
