"""GPIO8 is active low. Diagnostic bursts take priority over radio flashes."""
import asyncio as aio

def code(s):
    f=s.faults
    if not s.wdt or s.storage.warnings or 'scheduler' in f or 'memory' in f:return 6
    if 'web' in f:return 4
    if 'wifi' in f:return 2
    if s.wifi or s.trial:
        try:
            if not s.sta or not s.sta.isconnected():return 2
            if s.sta.status('rssi')<=-78:return 3
        except Exception:return 2
    if not s.valid() or s.ntp_error:return 5
    if s.error or 'power' in f:return 7
    return 0

async def burst(s,n):
    s.signalling=True
    try:
        s.led.value(1)
        await aio.sleep_ms(350)
        for _ in range(n):
            s.led.value(0)
            await aio.sleep_ms(160)
            s.led.value(1)
            await aio.sleep_ms(200)
    finally:
        s.led.value(1)
        s.signalling=False

async def run(s):
    await aio.sleep(10)
    while True:
        try:
            n=code(s)
            if n:await burst(s,n)
        except Exception as exc:
            print('indicator',exc)
        await aio.sleep(8)
