from light import packet
import serial,time,secrets
levels=[round(1+99*(i/30)**1.55) for i in range(30,-1,-1)]
steps=[('off',0,420,3000),('on',0,420,150)]+[('dim',n,145 if n<100 else 320,0) for n in levels]+[('off',0,650,0)]
seq=secrets.randbelow(256)
with serial.Serial('/dev/cu.usbmodem14101',115200,timeout=7,write_timeout=2,exclusive=True) as usb:
    time.sleep(.25)
    usb.reset_input_buffer()
    usb.write(b'\r\x03\x03\r\x01')
    if not usb.read_until(b'raw REPL; CTRL-B to exit\r\n>').endswith(b'\r\n>'): raise RuntimeError('No REPL')
    def run(code):
        for i in range(0,len(code),96):
            usb.write(code[i:i+96].encode())
            time.sleep(.012)
        usb.write(b'\x04')
        result=usb.read_until(b'\x04>')
        if not result.endswith(b'\x04\x04>'): raise RuntimeError(result)
    try:
        run('''import bluetooth,time
ble=bluetooth.BLE()
ble.active(True)
def send(frames,ms):
 for f in frames:
  ble.gap_advertise(30000,adv_data=f,connectable=False)
  time.sleep_ms(ms)
  ble.gap_advertise(None)
  time.sleep_ms(15)
''')
        for cmd,n,ms,pause in steps:
            seq=(seq+1)%256
            frames=[packet(v,cmd,n,seq) for v in (2,1,0)]
            run(f'send({frames!r},{ms})')
            print(cmd,n,flush=True)
            time.sleep(pause/1000)
    finally:
        try: run('ble.gap_advertise(None);ble.active(False)')
        finally: usb.write(b'\x02')
