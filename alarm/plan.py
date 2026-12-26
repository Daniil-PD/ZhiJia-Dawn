# Each window belongs to the weekday on which it starts.
DEFAULT={'rise':False,'start':390,'wake':420,'peak':90,'hold':30,'amdays':127,
         'fall':False,'dusk':1320,'end':1380,'top':65,'pmdays':127,'zone':240}
OPTIONS={'autoOff':True,'floor':5,'first':1,'amColor':False,'pmColor':False,
         'amFrom':0,'amTo':50,'pmFrom':50,'pmTo':0,'reverse':False,'blink':True}
OPTIONS.update({'eco':True,'away':False,'awayStart':1110,'awayEnd':1380})
DEFAULT.update(OPTIONS)
def upgrade(saved):
    c=OPTIONS.copy()
    c.update(saved)
    return validate(c)
def validate(c):
    if set(c)!=set(DEFAULT): raise ValueError('fields')
    for k in DEFAULT:
        if type(c[k]) is not type(DEFAULT[k]): raise ValueError(k)
    for k in ('start','wake','dusk','end','awayStart','awayEnd'):
        if not 0<=c[k]<1440: raise ValueError(k)
    if not 60<=(c['awayEnd']-c['awayStart'])%1440<=720:raise ValueError('window')
    if not -720<=c['zone']<=840: raise ValueError('zone')
    for k in ('peak','top','first','floor'):
        if not 1<=c[k]<=100: raise ValueError(k)
    for k in ('amFrom','amTo','pmFrom','pmTo'):
        if not 0<=c[k]<=100:raise ValueError(k)
    if c['first']>c['peak'] or (not c['autoOff'] and c['floor']>c['top']):raise ValueError('brightness')
    for k in ('amdays','pmdays'):
        if not 1<=c[k]<=127: raise ValueError(k)
    if not 0<=c['hold']<=360: raise ValueError('hold')
    a=(c['wake']-c['start'])%1440
    b=(c['end']-c['dusk'])%1440
    if not 1<=a<=720 or not 1<=b<=720: raise ValueError('duration')
    if c['rise'] and c['fall']:
        for i in range(7):
            if c['amdays']&(1<<i):
                for j in range(7):
                    if c['pmdays']&(1<<j):
                        gap=((j-i)*1440+c['dusk']-c['start'])%10080
                        if gap<=a+c['hold'] or 10080-gap<=b: raise ValueError('overlap')
    return c

def phase(c,day,weekday,sec):
    for up in (True,False):
        if not c['rise' if up else 'fall']: continue
        start=c['start' if up else 'dusk']*60
        elapsed=(sec-start)%86400
        prev=int(sec<start)
        if not c['amdays' if up else 'pmdays'] & (1<<((weekday-prev)%7)):continue
        duration=(c['wake' if up else 'end']*60-start)%86400
        hold=c['hold']*60 if up else 0
        key=(day-prev,up)
        prefix='am' if up else 'pm'
        tone=None
        if c[prefix+'Color']:
            a,b=c[prefix+'From'],c[prefix+'To']
            tone=round(a+(b-a)*min(1,elapsed/duration))
        if elapsed<duration:
            p=elapsed/duration
            if not up:p=1-p
            high=c['peak' if up else 'top']
            low=c['first'] if up else (1 if c['autoOff'] else c['floor'])
            return key,low+round((high-low)*p*p),'rise' if up else 'fall',tone
        if elapsed<duration+hold:return key,c['peak'],'hold',tone
        if elapsed<duration+hold+60:
            if up and not hold:return key,c['peak'],'keep',tone
            if not up and not c['autoOff']:return key,c['floor'],'night',tone
            return key,0,'off',None
    return None

def off_time(c,s):
    # Absolute local deadline for a transition we actually started.
    key,level,kind,_=s
    if not level:return 0
    if kind=='away':
        from modes import visits
        for a,b,n in visits(c,key[1]):
            if a==key[2]:return key[1]*86400+(c['awayStart']+b)*60
    day,up=key
    if up and not c['hold'] or not up and not c['autoOff']:return 0
    start=c['start' if up else 'dusk']
    end=c['wake' if up else 'end']
    return day*86400+(start+(end-start)%1440+(c['hold'] if up else 0))*60
