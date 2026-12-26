import asyncio as aio,gc,time,machine,sys
gc.collect()
boot_led=None
try:
    try:wdt=machine.WDT(timeout=30000)
    except Exception as exc:
        sys.print_exception(exc)
        wdt=None
    boot_led=machine.Pin(8,machine.Pin.OUT,value=0)
    time.sleep_ms(400)
    boot_led.value(1)
    import service
    service.start_watchdog(wdt)
    gc.collect()
    print('ZhiJia ready',service.reset_reason(),time.gmtime(),gc.mem_free(),'wdt',wdt is not None,'cfg',service.cfg['rise'],service.cfg['fall'],service.cfg['away'])
    aio.run(service.start())
except Exception as exc:
    sys.print_exception(exc)
    for _ in range(8):
        if boot_led:boot_led.value(0)
        time.sleep_ms(500)
        if boot_led:boot_led.value(1)
        time.sleep_ms(500)
    machine.reset()
