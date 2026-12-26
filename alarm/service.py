import esp32,os,time,machine,asyncio as aio,gc
from plan import phase,validate,DEFAULT,off_time
from radio import packet
try:
    from key import KEY
    remote=0xdf49fc  # Preserve existing USB installations.
except ImportError:
    with open('setup.dat','rb') as f:
        KEY=f.read(32).decode().rstrip()
    if not 12<=len(KEY)<=32 or any(c not in '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in KEY):
        raise ValueError('Install using the web installer')
    remote=int.from_bytes(machine.unique_id()[-3:],'big')
suffix=machine.unique_id().hex()[-4:].upper()
pair_request=None
pair_state=''
from modes import vacation,bedtime
import storage,indicator,sys
signalling=False
from storage import load,save
profile=load('profile',[2,127])
cfg=load('schedule',DEFAULT)
wifi=load('wifi',[])
until=load('until',0)
trial=None
wifi_error=''
ntp_error=False
faults={}
ap=sta=ble=wdt=None
sync_at=ntp_at=None
clock_version=0
minimum=None
restarts=0
repeat=None
revision=0
seq=os.urandom(1)[0]
last=None
skip=None
pending=None
wake=aio.Event()
current=None
color=None
led=machine.Pin(8,machine.Pin.OUT,value=1)
mode='idle'
source='rtc'
error=''
change=True
nap=None
radio_at=None
power_dirty=True
def access(force=False):
    import network
    if force or not ap.active():
        ap.active(True)
        ap.config(essid='ZhiJia-'+suffix,authmode=network.AUTH_WPA2_PSK,password=KEY,channel=6,hidden=False)
        try:ap.config(txpower=19.5)
        except Exception:pass
ui_path='index.html'
def clock():
    return time.time()+cfg['zone']*60
def valid():return 2025<=time.gmtime()[0]<=2099
def set_clock(t,src):
    global source,sync_at,ntp_at,clock_version
    import timesync
    timesync.set_clock(t)
    source=src
    sync_at=uptime()
    if src=='ntp':ntp_at=sync_at
    clock_version+=1
    wake.set()
def state():
    if not valid():return None
    t=clock()
    if cfg["away"]:return vacation(cfg,t//86400,t%86400)
    return phase(cfg,t//86400,time.gmtime(t)[6],t%86400)
# Sample often enough for ticks_diff to handle a wrapping ticks_ms counter.
_tick=time.ticks_ms()
_elapsed=0
def uptime():
    global _tick,_elapsed
    now=time.ticks_ms()
    _elapsed+=time.ticks_diff(now,_tick)
    _tick=now
    return _elapsed//1000

def low_power():
    global power_dirty,radio_at
    if power_dirty:
        machine.freq(80000000 if cfg['eco'] else 160000000)
        if sta and sta.active():
            try:sta.config(pm=sta.PM_NONE)
            except Exception:pass
        power_dirty=False
    if cfg['eco']:
        if ble and ble.active() and (radio_at is None or uptime()-radio_at>=20):
            ble.active(False)
            radio_at=None
    else:enable_ble()

def reset_reason():
    code=machine.reset_cause()
    for name in ('WDT_RESET','PWRON_RESET','SOFT_RESET','HARD_RESET','DEEPSLEEP_RESET'):
        if getattr(machine,name,None)==code:return name
    return str(code)

def metrics():
    temp=rssi=None
    try:temp=esp32.mcu_temperature()
    except Exception:pass
    try:
        if sta.isconnected():rssi=sta.status('rssi')
    except Exception:pass
    now=uptime()
    try:bt=bool(ble and ble.active())
    except Exception:bt=False
    return dict(mhz=machine.freq()//1000000,bt=bt,temp=temp,rssi=rssi,free=gc.mem_free(),up=now,
        minimum=minimum,reset=reset_reason(),wdt=wdt is not None,restarts=restarts,
        syncAge=None if sync_at is None else now-sync_at,ntpAge=None if ntp_at is None else now-ntp_at)

def status():
    t=time.gmtime(clock())
    ip=''
    active=False
    try:
        if sta and sta.isconnected():ip=sta.ifconfig()[0]
        active=bool(ap and ap.active())
    except Exception:pass
    return dict(newSchedule=cfg is DEFAULT,profile=profile,pairState=pair_state,remote='%06X'%remote,left=max(1,nap[1]+nap[0]-uptime()) if nap else 0,metrics=metrics(),cfg=cfg,clock=('%02d:%02d:%02d'%t[3:6]) if valid() else '',src=source,
        mode=mode,color=color,level=current,ip=ip,ssid=wifi[0] if wifi else '',ap=active,error=error,
        ledCode=indicator.code(sys.modules[__name__]),faults=faults,storage=storage.warnings,testing=bool(trial),wifiError=wifi_error,ntpError=ntp_error)

def enable_ble():
    global ble
    if ble is None:
        import bluetooth
        ble=bluetooth.BLE()
    if not ble.active():ble.active(True)

def recover_ble():
    global ble
    try:ble.gap_advertise(None)
    except Exception:pass
    try:ble.active(False)
    except Exception:pass
    ble=None
    gc.collect()

async def transmit(cmd,n,ms,tone=None):
    global seq,radio_at
    enable_ble()
    radio_at=uptime()
    seq=(seq+1)&255
    data=packet(profile[0],cmd,n,seq,tone,remote,profile[1])
    ble.gap_advertise(30000,adv_data=data,connectable=False)
    try:
        if cfg['blink'] and not signalling:
            led.value(0)
            await aio.sleep_ms(55)
            if not signalling:led.value(1)
            await aio.sleep_ms(ms-55)
        else:await aio.sleep_ms(ms)
    finally:
        if not signalling:led.value(1)
        ble.gap_advertise(None)
    await aio.sleep_ms(20)
async def apply(n,tone):
    global current,color
    if n==0:
        await transmit('off',0,420)
    else:
        if tone is None:
            tone=color if color is not None else 50
        # The second A8 channel is warm. The UI runs from warm to cold.
        warm=tone if cfg['reverse'] else 100-tone
        if profile[0]==0:
            await transmit('dim',n,260)
            await transmit('temp',100-warm,260)
        else:
            await transmit('white',n,360,warm)
        color=tone
    current=n
def arm(value):
    global until
    if until==value and storage.warnings.get('until')!='write':return
    until=value
    try:save('until',value)
    except Exception:storage.warnings['until']='write'

async def send(n,tone):
    global error
    try:
        await apply(n,tone)
        error=''
        return True
    except Exception as exc:
        print('BLE',exc)
        error='BLE'
        recover_ble()
        await aio.sleep(1)
        return False

async def step():
    global pending,mode,last,skip,nap,repeat
    global pair_request,pair_state,error
    if pair_request:
        cmd=pair_request
        try:
            await transmit(cmd,0,1200)
            pair_state='sent'
            error=''
        except Exception:
            recover_ble()
            pair_state='failed'
            error='BLE'
        finally:
            pair_request=None
        return
    now=uptime()
    s=state()
    active=nap
    if active and s and s[2] in ('rise','hold','keep') and s[0]!=skip:
        nap=active=None
        last=repeat=None
    finished=False
    if active:
        elapsed=now-active[0]
        finished=elapsed>=active[1]
        s=bedtime(active[2],elapsed,active[1],active[0])
    generation=revision
    manual=pending is not None
    if manual:
        n,tone=pending
        key=None
        kind='manual'
    elif s and s[0]!=skip:
        key,n,kind,tone=s
    elif until and valid() and clock()>=until and not active:
        key,n,kind,tone=('due',until),0,'off',None
    else:
        if not s:
            last=skip=None
            mode='idle'
        key=None
        kind=None
    if kind:
        target=(key,n,tone)
        changed=manual or target!=last
        if changed:
            important=manual or not last or last[0]!=key or kind in ('off','hold','night','keep','away')
            repeat=None
            if not manual and not active and n:
                arm(off_time(cfg,s))
            if not await send(n,tone) or revision!=generation:return
            if manual:
                pending=None
                skip=s[0] if s else None
                arm(0)
            elif active:
                arm(0)
            if not n:arm(0)
            last=target
            # A newer target always supersedes outstanding retries.
            repeat=(uptime()+2,2,n,tone) if important else None
        mode=kind
        if finished and nap is active:
            nap=None
            regular=state()
            skip=regular[0] if regular else None
        if changed:return
    if repeat and now>=repeat[0]:
        _,left,n,tone=repeat
        ok=await send(n,tone)
        if generation==revision and ok:
            repeat=(uptime()+4,left-1,n,tone) if left>1 else None

def start_watchdog(device):
    global wdt
    wdt=device
    if wdt:wdt.feed()

async def scheduler():
    global minimum
    check=0
    while True:
        wake.clear()
        try:
            low_power()
            faults.pop('power',None)
        except Exception:
            faults['power']=True
            recover_ble()
        try:
            await step()
            faults.pop('scheduler',None)
            now=uptime()
            if now>=check:
                gc.collect()
                if storage.warnings.get('until')=='write':arm(until)
                free=gc.mem_free()
                minimum=free if minimum is None else min(minimum,free)
                if free<8192:faults['memory']=True
                else:faults.pop('memory',None)
                check=now+60
            if wdt:wdt.feed()
        except Exception as exc:
            faults['scheduler']=True
            print('scheduler',exc)
            gc.collect()
            await aio.sleep(1)
        try:await aio.wait_for_ms(wake.wait(),500 if cfg['eco'] else 300)
        except aio.TimeoutError:pass

async def supervise(name):
    global restarts
    while True:
        try:
            module=__import__('connect' if name=='wifi' else 'web')
            await module.run()
        except Exception as exc:print(name,exc)
        faults[name]=True
        restarts+=1
        gc.collect()
        await aio.sleep(5)

async def start():
    gc.collect()
    aio.create_task(supervise('wifi'))
    aio.create_task(supervise('web'))
    aio.create_task(indicator.run(sys.modules[__name__]))
    await scheduler()

def invalidate():
    global revision,repeat
    revision+=1
    repeat=None
    wake.set()

def action(path,obj):
    global cfg,pending,change,last,skip,nap,power_dirty,mode,trial,wifi_error
    global profile,pair_request,pair_state
    if path in ('/profile','/pair','/unpair'):
        if pair_request:raise ValueError('busy')
        selected=storage.profile([obj['version'],obj['group']])
        if path=='/profile':
            save('profile',selected)
            profile=selected
            pair_state=''
        else:
            if selected!=profile:raise ValueError('profile')
            pair_request=path[1:]
            pair_state='sending'
        invalidate()
        pending=last=None
    elif path=='/sleep':
        minutes=obj['minutes']
        if type(minutes)!=int or not 1<=minutes<=180:raise ValueError('minutes')
        invalidate()
        nap=(uptime(),minutes*60,cfg.copy())
        pending=last=skip=None
        mode='sleep'
    elif path=='/cancel':
        if nap:
            invalidate()
            nap=None
            regular=state()
            skip=regular[0] if regular else None
            mode='manual'
            arm(0)
    elif path=='/save':
        validate(obj)
        save('schedule',obj)
        invalidate()
        changed=cfg['away']!=obj['away'] or (cfg['away'] and (cfg['awayStart']!=obj['awayStart'] or cfg['awayEnd']!=obj['awayEnd']))
        was_active=mode in ('rise','hold','fall','away')
        cfg=obj
        power_dirty=True
        if changed:nap=None
        if not nap:
            last=skip=None
            if not state() and (was_active or until):pending=(0,None)
    elif path=='/wifi':
        pair=storage.credentials([obj['ssid'],obj['pw']])
        trial=(pair,uptime()+60)
        wifi_error=''
        change=True
    elif path=='/clock':
        import timesync
        set_clock(int(obj['utc'])-timesync.epoch,'phone')
    elif path in ('/light','/tone'):
        if path=='/light':
            n=obj['level']
            tone=obj.get('tone',pending[1] if pending and n else None)
        else:
            tone=obj['tone']
            n=obj.get('level',pending[0] if pending else current)
        if type(n)!=int or not (1 if path=='/tone' else 0)<=n<=100:raise ValueError('level')
        if (tone is not None or path=='/tone') and (type(tone)!=int or not 0<=tone<=100):raise ValueError('tone')
        invalidate()
        nap=None
        pending=(n,tone)
    elif path!='/status':raise ValueError('path')
    return status()
