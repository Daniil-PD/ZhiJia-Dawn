"""Sample a running controller without stopping the scheduler or writing flash."""
import argparse,ipaddress,json,time,http.client,statistics
from alarm.key import KEY

def sample(host):
    conn=http.client.HTTPConnection(host,timeout=10)
    try:
        conn.request('POST','/status',b'{}',{'X-Key':KEY,'Content-Type':'application/json'})
        response=conn.getresponse()
        if response.status!=200:raise RuntimeError(response.status)
        return json.loads(response.read())['metrics']
    finally:conn.close()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('address',type=ipaddress.IPv4Address)
    parser.add_argument('--samples',type=int,default=360)
    parser.add_argument('--interval',type=float,default=10)
    args=parser.parse_args()
    if not args.address.is_private or args.samples<2 or args.interval<1:parser.error('Use a private address, at least two samples, interval >= 1 s')
    readings=[]
    previous=None
    for i in range(args.samples):
        if i:time.sleep(args.interval)
        try:m=sample(str(args.address))
        except (OSError,http.client.HTTPException,ValueError) as exc:
            print('Связь потеряна',exc,flush=True)
            continue
        if previous is not None and m['up']<previous:raise SystemExit('Перезапуск платы — '+str(m['reset']))
        previous=m['up']
        readings.append(m['free'])
        print(i+1,'uptime',previous,'free',m['free'],'min after GC',m['minimum'],'BLE',m['bt'],'restarts',m['restarts'],flush=True)
    if len(readings)<2:raise SystemExit('Недостаточно данных')
    n=max(1,len(readings)//5)
    print('Медиана свободной памяти в начале и конце, байт',statistics.median(readings[:n]),statistics.median(readings[-n:]))
if __name__=='__main__':main()
