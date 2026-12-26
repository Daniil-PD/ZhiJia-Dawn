from plan import *
c=validate(dict(DEFAULT,rise=True,fall=True))
def check(d,t,v):
    result=phase(c,d,d%7,t*60)
    assert (result[1] if result else None)==v,(d,t,result)
check(0,389,None);check(0,390,1);check(0,420,90);check(0,449,90);check(0,450,0)
check(0,1320,65);check(0,1380,0)
c.update(dusk=1430,end=10,pmdays=64,hold=0)
validate(c);check(0,0,17);check(0,10,0);check(1,0,None);check(0,420,90)
for x in [dict(start=420),dict(end=400),dict(peak=0),dict(amdays=0),dict(zone=900),dict(hold=-1)]:
    try:validate(dict(c,**x))
    except ValueError:continue
    raise AssertionError(x)
for a,b in [(390,420),(1430,1450)]:
    levels=[phase(c,6+t//1440,(6+t//1440)%7,t%1440*60)[1] for t in range(a,b+1)]
    assert levels==sorted(levels,reverse=a==1430)
print('schedule OK')
old={k:v for k,v in c.items() if k not in OPTIONS}
assert upgrade(old)==c
c.update(autoOff=False,floor=7,first=3,amColor=True,pmColor=True)
validate(c)
for day,minute,n,tone in [(0,390,3,0),(0,405,25,25),(0,420,90,50),(6,1430,65,50),(0,0,21,25),(0,10,7,0)]:
    result=phase(c,day,day,minute*60)
    assert (result[1],result[3])==(n,tone),result
assert phase(c,0,0,11*60) is None
for bad in [dict(first=99),dict(floor=99),dict(amTo=101),dict(blink=1)]:
    try:validate(dict(c,**bad))
    except ValueError:continue
    raise AssertionError(bad)
print('color & night OK')
