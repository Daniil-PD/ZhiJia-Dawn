from pathlib import Path
import re
import serial,time,sys,glob

def board_check():
    path = Path(__file__).with_name('board-id.txt')
    if not path.exists():
        raise RuntimeError('Создайте board-id.txt по инструкции в README.md')
    uid = path.read_text().strip().lower()
    if not re.fullmatch('[0-9a-f]{12}', uid):
        raise ValueError('Некорректный идентификатор в board-id.txt')
    return "assert machine.unique_id().hex()==%r" % uid

def execute(code,timeout=12):
    ports=glob.glob('/dev/cu.usbmodem*')
    if len(ports)!=1: raise RuntimeError(ports)
    with serial.Serial(ports[0],115200,timeout=timeout,write_timeout=3,exclusive=True) as usb:
        time.sleep(.25)
        usb.reset_input_buffer()
        usb.write(b'\r\x03\x03\r\x01')
        if not usb.read_until(b'raw REPL; CTRL-B to exit\r\n>').endswith(b'\r\n>'):raise RuntimeError('No REPL')
        try:
            for i in range(0,len(code),96):
                usb.write(code[i:i+96].encode())
                time.sleep(.012)
            usb.write(b'\x04')
            out=usb.read_until(b'\x04>')
            print(out.decode(errors='replace').replace('\x04','').strip())
            if not out.endswith(b'\x04\x04>'):raise RuntimeError('USB error')
        finally:usb.write(b'\x02')
if __name__=='__main__':execute(sys.argv[1])
