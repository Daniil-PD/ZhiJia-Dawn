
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

def packet(v,cmd,pct,n,tone=None,remote=0xdf49fc,group=127):
    a,b,c=remote.to_bytes(3,"big")
    g=group
    op={'on':165,'off':166,'dim':173,'temp':174,'white':168,'pair':162,'unpair':163}[cmd]
    x=(pct*250+50)//100
    y=0
    if cmd=='white':
        if v==0 or not 1<=pct<=100 or not 0<=tone<=100:raise ValueError('white')
        # Keep the sum constant even at the bottom of the dimming range.
        y=(x*tone+50)//100
        x-=y
    if v==0:
        h,l=divmod(pct*10,256)
        m=n^l
        code={'on':179,'off':178,'dim':181,'temp':183,'pair':180,'unpair':176}[cmd]
        raw=bytes([8,128,152,m^a,m,m^g,m^h,m^code,m^b,l^a,n])
        data=b'\xf9\x08\x49'+whiten(whiten(checksum(raw),127),55)
    elif v==1:
        m=b^c^16
        if not m&1:m^=255
        row=[x,x^y^a^b^c^n^g^op^8,a,y,n,0,g,25,0,op,1,0,a^b,n^16,25,c^op,0]
        raw=bytes([85,8,128,152]+[z^m for z in row])
        data=b'\xf9\x08\x49'+whiten(checksum(raw),55)
    else:
        s=a^b^c^n
        m=s^9^op^y
        if not m&1:m^=255
        row=[x,s^8^g^x^y,a,y,n,0,g,25,a^n^25^y,op,1,0,a^b,16^n,a^n^op^y,c^op]
        raw=bytes([z^m for z in row]+[m]+[0]*5)
        data=b'\x22\x9d'+whiten(whiten(raw,211)+bytes(2),111)
    return bytes([2,1,26,len(data)+1,255])+data
