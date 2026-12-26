from modes import *
from plan import *
c=validate(dict(DEFAULT,away=True,awayStart=1320,awayEnd=120,pmColor=True))
for span in [60,61,240,720]:
    c['awayEnd']=(1320+span)%1440
    for day in range(365):
        x,y=visits(c,day)
        assert 0<=x[0]<x[1]<y[0]<y[1]<=span
        for a,b,brightness in (x,y):
            for m,expected in [(a,brightness),(b-1,brightness),(b,0)]:
                t=1320+m
                assert vacation(c,day+t//1440,(t%1440)*60)[1]==expected
assert bedtime(c,0,60,1)[1:]==(65,'sleep',50)
assert bedtime(c,60,60,1)[1:]==(0,'off',None)
c['autoOff']=False
assert bedtime(c,61,60,1)[1:]==(5,'night',0)
print('modes OK')
