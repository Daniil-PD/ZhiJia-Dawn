import asyncio as aio,json,gc,os
import service as svc
async def reply(w,status,data):
    payload=json.dumps(data).encode()
    w.write(('HTTP/1.0 %s\r\nContent-Type: application/json\r\nContent-Length: %d\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n'%(status,len(payload))).encode())
    w.write(payload)
    await w.drain()
async def handle(r,w):
    buf=b''
    while b'\r\n\r\n' not in buf:
        part=await r.read(384)
        if not part or len(buf)+len(part)>4096:return
        buf+=part
    head,body=buf.split(b'\r\n\r\n',1)
    if head.count(b'\r\n')>48:return
    lines=head.split(b'\r\n')
    method,path,_=lines[0].decode().split()
    if method=='GET' and path in ('/','/en','/ru'):
        english=path=='/en'
        path=svc.ui_path
        if english:path=path[:-10]+'en.html'
        encoding=''
        for line in lines[1:]:
            if line.lower().startswith(b'accept-encoding:'):
                # Only serve a precompressed file on explicit acceptance.
                accepted=line.split(b':',1)[1].lower().split(b',')
                if any(item.strip()==b'gzip' for item in accepted):
                    try:
                        os.stat(path+'.gz')
                        path+='.gz'
                        encoding='Content-Encoding: gzip\r\n'
                    except OSError:pass
                break
        size=os.stat(path)[6]
        w.write(('HTTP/1.0 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: %d\r\n%sVary: Accept-Encoding\r\nCache-Control: no-store\r\nX-Frame-Options: DENY\r\nConnection: close\r\n\r\n'%(size,encoding)).encode())
        with open(path,'rb') as f:
            while True:
                block=f.read(1024)
                if not block:break
                w.write(block)
                await w.drain()
        return
    if method!='POST':return await reply(w,'404 Not Found',{})
    headers={}
    for line in lines[1:]:
        k,v=line.split(b':',1)
        k=k.lower()
        if k in (b'x-key',b'content-length'):headers[k]=v.strip()
    if headers.get(b'x-key')!=svc.KEY.encode():return await reply(w,'403 Forbidden',{})
    size=int(headers.get(b'content-length',b'0'))
    if not 0<size<=1024:raise ValueError('size')
    if len(body)<size:body+=await r.readexactly(size-len(body))
    if len(body)!=size:return
    del buf,head,headers,lines
    try:out=svc.action(path,json.loads(body))
    except (ValueError,TypeError,KeyError) as e:
        return await reply(w,'400 Bad Request',{'err':str(e)})
    await reply(w,'200 OK',out)
clients=0
async def client(r,w):
    global clients
    clients+=1
    try:
        if clients>2:return
        if gc.mem_free()<16384:
            gc.collect()
            if gc.mem_free()<16384:return
        await aio.wait_for(handle(r,w),8)
    except Exception as e:print('http',e)
    finally:
        clients-=1
        try:
            w.close()
            await w.wait_closed()
        except Exception:pass
        gc.collect()

async def run():
    server=await aio.start_server(client,'0.0.0.0',80,backlog=3)
    svc.faults.pop('web',None)
    try:await server.wait_closed()
    finally:server.close()
