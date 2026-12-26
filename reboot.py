from board import board_check
check = board_check()
import serial,time,glob
ports=glob.glob('/dev/cu.usbmodem*')
assert len(ports)==1
with serial.Serial(ports[0],115200,timeout=.4,write_timeout=1) as usb:
    time.sleep(.25)
    usb.reset_input_buffer()
    usb.write(b'\r\x03\x03\r\x02\r')
    time.sleep(.4)
    usb.reset_input_buffer()
    usb.write(f"import machine; {check}; machine.reset()\r".encode())
    time.sleep(2)
    result=usb.read(3000)
    print(result)
