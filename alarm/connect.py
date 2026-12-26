import asyncio as aio
import service as s
from storage import save
import timesync

async def run():
    import network
    network.hostname('zhijia')
    s.ap=network.WLAN(network.AP_IF)
    s.sta=network.WLAN(network.STA_IF)
    sta,ap=s.sta,s.ap
    retry=sync=index=0
    connected=None
    attempts=0
    s.change=True
    while True:
        now=s.uptime()
        if s.trial and now>=s.trial[1]:
            s.trial=None
            s.wifi_error='rollback'
            s.change=True
        if s.change:
            if not s.wifi or s.trial or ap.active() or now>=12:s.access(True)
            if s.wifi or s.trial:
                sta.active(True)
                sta.disconnect()
                sta.config(reconnects=3)
                try:sta.config(txpower=19.5)
                except Exception:pass
                s.power_dirty=True
            elif sta.active():sta.active(False)
            connected=None
            attempts=retry=sync=0
            s.change=False
        pair=s.trial[0] if s.trial else s.wifi
        if pair and sta.isconnected() and sta.config('essid')==pair[0] and retry:
            if connected is None:
                connected=now
                attempts=0
                print('WiFi connected',sta.ifconfig()[0])
            if s.trial and now-connected>=5:
                save('wifi',pair)
                s.wifi=pair
                s.trial=None
                s.wifi_error=''
            if now-connected>=120:
                if ap.active():ap.active(False)
            elif now>=12 and not ap.active():s.access()
            if now>=sync:
                sync=now+90
                generation=s.clock_version
                try:
                    t=await timesync.query(timesync.servers[index])
                    if generation==s.clock_version:
                        s.set_clock(t,'ntp')
                        sync=now+21600
                        s.ntp_error=False
                except Exception:
                    s.ntp_error=True
                    index=(index+1)%len(timesync.servers)
        else:
            connected=None
            if now>=12 or not pair or s.trial:s.access()
            if pair and now>=retry:
                if attempts:
                    print('WiFi retry',sta.status())
                    sta.disconnect()
                sta.connect(*pair)
                attempts+=1
                retry=now+(15 if attempts<4 else 45)
        s.faults.pop('wifi',None)
        await aio.sleep(1)
