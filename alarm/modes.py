# Two irregular visits in a user-selected window. Keep today's times on reboot.
def visits(c,day):
    start=c['awayStart']
    span=(c['awayEnd']-start)%1440
    seed=(day*7919+0xDF49FC)&0x7fffffff
    def pick(count):
        nonlocal seed
        seed=(seed*1103515245+12345)&0x7fffffff
        return (seed>>8)%count
    unit=max(1,span//10)
    a=pick(unit+1)
    b=span*3//10+pick(unit+1)
    d=span*5//10+pick(unit+1)
    e=span-pick(unit+1)
    return ((a,b,45+pick(41)),(d,e,25+pick(36)))

def vacation(c,day,sec):
    minute=sec//60
    day-=int(minute<c['awayStart'])
    pos=(minute-c['awayStart'])%1440
    for a,b,n in visits(c,day):
        if a<=pos<b:return ('away',day,a),n,'away',None
        if pos==b:return ('away',day,a),0,'off',None
    return None

def bedtime(c,elapsed,duration,token):
    key=('sleep',token)
    if elapsed>=duration and c['autoOff']:return key,0,'off',None
    progress=min(1,max(0,elapsed/duration))
    floor=1 if c['autoOff'] else c['floor']
    n=floor+round((c['top']-floor)*(1-progress)**2)
    tone=None
    if c['pmColor']:tone=round(c['pmFrom']+(c['pmTo']-c['pmFrom'])*progress)
    return key,n,'sleep' if elapsed<duration else 'night',tone
