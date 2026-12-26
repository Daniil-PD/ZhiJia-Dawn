"""Host tests. No USB, Wi-Fi, flash or real lamp required."""
import asyncio as aio,sys,time,tempfile,os,gc,json,tracemalloc
from pathlib import Path
from unittest.mock import MagicMock,patch
from contextlib import chdir

async def check():
    import service as s,storage,timesync,connect,web
    from plan import DEFAULT
    from modes import visits
    storage.save('schedule',DEFAULT)
    storage.save('schedule',dict(DEFAULT,peak=80))
    Path('schedule').write_text('{"peak":101}')
    assert storage.load('schedule',None)==DEFAULT
    storage.save('schedule',dict(DEFAULT,peak=75))
    raw=json.loads(Path('schedule').read_text())
    raw['payload']=raw['payload'].replace('75','65')
    Path('schedule').write_text(json.dumps(raw))
    assert storage.load('schedule',None)==DEFAULT
    Path('schedule').unlink()
    assert storage.load('schedule',None)==DEFAULT
    token=b'12345678'
    for utc in (1767225600,2085978496,2208988800):
        packet=bytearray(48)
        packet[0:2]=bytes([36,2])
        packet[24:32]=token
        packet[40:44]=((utc+2208988800)%2**32).to_bytes(4,'big')
        assert timesync.decode(packet,token)==utc
        try:timesync.decode(packet,b'invalid!')
        except ValueError:pass
        else:raise AssertionError
    s.valid=lambda:True
    s.clock=s.uptime=lambda:now
    s.cfg=dict(DEFAULT,rise=True)
    s.status=lambda:{}
    events=[]
    async def tx(*args):events.append(args[1])
    s.transmit=tx
    now=450*60-1
    await s.step()
    assert storage.load('until',None)==450*60
    s.last=None
    now+=61
    await s.step()
    now+=2
    await s.step()
    now+=4
    await s.step()
    assert events==[90,0,0,0] and s.until==0
    now=385*60
    s.action('/sleep',dict(minutes=10))
    await s.step()
    try:s.action('/light',dict(level=101))
    except ValueError:pass
    assert s.nap
    now=390*60
    await s.step()
    assert not s.nap and events[-1]==1
    now=420*60
    await s.step()
    assert events[-1]==90
    async def fail(*args):raise OSError('simulated')
    async def fast(*args):pass
    s.transmit=fail
    s.action('/light',dict(level=0))
    with patch.object(aio,'sleep',fast):await s.step()
    assert s.pending and s.skip is None and s.error=='BLE'
    s.transmit=tx
    await s.step()
    assert not s.pending and s.skip and events[-1]==0
    s.action('/save',s.cfg)
    await s.step()
    s.action('/save',dict(s.cfg,rise=False))
    await s.step()
    assert events[-2:]==[90,0]
    s.cfg=dict(DEFAULT,away=True,awayStart=1320,awayEnd=120)
    a,b,n=visits(s.cfg,1)[1]
    now=(1440+1320+a)*60
    await s.step()
    assert events[-1]==n and s.until==(1440+1320+b)*60
    now=s.until+61
    await s.step()
    assert events[-1]==0
    s.wifi=['old','12345678']
    s.action('/wifi',dict(ssid='new',pw='abcdefgh'))
    assert not Path('wifi').exists()
    net=MagicMock()
    sta=net.WLAN.return_value
    sta.isconnected.return_value=False
    class Stop(Exception):pass
    async def advance(_):
        nonlocal now
        now+=1
        if now>limit:raise Stop()
    async def offline(_):raise OSError()
    with patch.dict(sys.modules,network=net),patch.object(aio,'sleep',advance),patch.object(timesync,'query',offline):
        limit=now+61
        try:await connect.run()
        except Stop:pass
        assert s.wifi[0]=='old' and s.trial is None and s.wifi_error
        s.action('/wifi',dict(ssid='new',pw='abcdefgh'))
        sta.isconnected.return_value=True
        sta.config.return_value='new'
        limit=now+8
        try:await connect.run()
        except Stop:pass
        assert storage.load('wifi',None)==['new','abcdefgh']
    s.cfg=dict(DEFAULT,rise=True,fall=True)
    s.save=lambda *args:None
    s.transmit=fast
    tracemalloc.start()
    def sample():
        gc.collect()
        return tracemalloc.get_traced_memory()[0]
    for i in range(101000):
        now=86400+i
        await s.step()
        if i==999:base=sample()
    delta=sample()-base
    print('100000 steps, CPython retained bytes delta',delta)
    assert delta<8192
    print('reliability OK')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp,chdir(tmp),patch.dict(sys.modules,{k:MagicMock() for k in ('machine','esp32','key')}),patch.object(time,'ticks_ms',lambda:0,create=True),patch.object(os,'sync',lambda:None,create=True):
        aio.run(check())
