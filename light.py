"""Mac USB remote for Zhi Jia. Requires an ESP32 with MicroPython."""
import argparse, secrets

def whiten(data,r):
    out=bytearray(data)
    for i in range(len(out)):
        for j in range(8):
            r=(r*2)&255
            if r>127:
                r^=145
                out[i]^=1<<j
    return bytes(out)

def checksum(data):
    crc=65535
    for x in data:
        crc^=x
        for _ in range(8):
            crc=(crc>>1)^(0x8408 if crc&1 else 0)
    return data+(crc^65535).to_bytes(2,'little')

def packet(v,cmd,pct,n):
    a,b,c,g=0xdf,0x49,0xfc,127
    op={'on':165,'off':166,'dim':173,'temp':174}[cmd]
    x=(pct*250+50)//100
    if v==0:
        h,l=divmod(pct*10,256)
        m=n^l
        code={'on':179,'off':178,'dim':181,'temp':183}[cmd]
        raw=bytes([8,128,152,m^a,m,m^255,m^h,m^code,m^b,l^a,n])
        data=b'\xf9\x08\x49'+whiten(whiten(checksum(raw),127),55)
    elif v==1:
        m=b^c^16
        if not m&1:m^=255
        row=[x,x^a^b^c^n^g^op^8,a,0,n,0,g,25,0,op,1,0,a^b,n^16,25,c^op,0]
        raw=bytes([85,8,128,152]+[z^m for z in row])
        data=b'\xf9\x08\x49'+whiten(checksum(raw),55)
    else:
        s=a^b^c^n
        m=s^9^op
        if not m&1:m^=255
        row=[x,s^8^g^x,a,0,n,0,g,25,a^n^25,op,1,0,a^b,16^n,a^n^op,c^op]
        raw=bytes([z^m for z in row]+[m]+[0]*5)
        data=b'\x22\x9d'+whiten(whiten(raw,211)+bytes(2),111)
    return bytes([2,1,26,len(data)+1,255])+data

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('command',choices=['on','off','dim','temp'])
    p.add_argument('value',nargs='?',type=int)
    p.add_argument('--version',type=int,choices=[0,1,2])
    p.add_argument('--port',default='/dev/cu.usbmodem14101')
    args=p.parse_args()
    if args.command in ('dim','temp'):
        if args.value is None or not 0<=args.value<=100:p.error('0–100')
    elif args.value is not None:p.error('on/off take no value')
    versions=[2,1,0] if args.version is None else [args.version]
    frames=[packet(v,args.command,args.value or 0,secrets.randbelow(256)) for v in versions]
    code=f"""import bluetooth,time
ble=bluetooth.BLE()
ble.active(True)
try:
 for data in {frames!r}:
  ble.gap_advertise(100000,adv_data=data,connectable=False)
  time.sleep_ms(650)
  ble.gap_advertise(None)
  print('TX',len(data))
  time.sleep_ms(80)
finally:
 ble.gap_advertise(None)
 ble.active(False)
"""
    import serial,time
    with serial.Serial(args.port,115200,timeout=6,write_timeout=2,exclusive=True) as usb:
        time.sleep(.25)
        usb.reset_input_buffer()
        usb.write(b'\r\x03\x03\r\x01')
        if not usb.read_until(b'raw REPL; CTRL-B to exit\r\n>').endswith(b'\r\n>'):
            raise RuntimeError('MicroPython not ready')
        try:
            for i in range(0,len(code),96):
                usb.write(code[i:i+96].encode())
                time.sleep(.02)
            usb.write(b'\x04')
            output=usb.read_until(b'\x04>')
            print(output.decode(errors='replace').replace('\x04','').strip())
            if output.count(b'TX ')!=len(frames) or not output.endswith(b'\x04\x04>'):
                raise RuntimeError('Incomplete transmission')
        finally:
            usb.write(b'\x02')
