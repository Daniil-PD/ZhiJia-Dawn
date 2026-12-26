# Numeric addresses avoid blocking getaddrinfo in the event loop.
import socket,os,time,asyncio as aio,machine
servers=('216.239.35.0','216.239.35.4','216.239.35.8','216.239.35.12')
epoch=946684800 if time.gmtime(0)[0]==2000 else 0

def set_clock(t):
    y,m,d,h,mi,s,wd,_=time.gmtime(t)
    if not 2025<=y<=2099:raise ValueError('clock')
    machine.RTC().datetime((y,m,d,wd,h,mi,s,0))

def decode(data,token):
    if (len(data)<48 or data[0]>>6==3 or data[0]&7!=4 or
        not 1<=data[1]<=15 or data[24:32]!=token):raise ValueError('ntp')
    seconds=int.from_bytes(data[40:44],'big')
    if seconds<3913056000:seconds+=1<<32  # NTP era rollover, February 2036
    t=seconds-2208988800-epoch
    if not 2025<=time.gmtime(t)[0]<=2099:raise ValueError('ntp date')
    return t

async def query(host):
    token=os.urandom(8)
    sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    try:
        sock.setblocking(False)
        sock.sendto(b'\x23'+bytes(39)+token,(host,123))
        for _ in range(30):
            await aio.sleep_ms(100)
            try:data,addr=sock.recvfrom(128)
            except OSError as e:
                if e.args[0] in (11,35,10035):continue
                raise
            if addr==(host,123):return decode(data,token)
        raise OSError('ntp timeout')
    finally:sock.close()
