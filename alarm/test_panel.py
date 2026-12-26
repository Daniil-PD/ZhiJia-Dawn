"""Check the same response bodies used by the deployed web server."""
import asyncio,gzip,sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

class Stream:
    def __init__(self,encoding):
        self.req=b'GET / HTTP/1.1\r\nAccept-Encoding: '+encoding+b'\r\n\r\n'
        self.data=bytearray()
    async def read(self,n):
        req,self.req=self.req[:n],self.req[n:]
        return req
    def write(self,data):self.data.extend(data)
    async def drain(self):pass

async def check():
    import web
    from tempfile import TemporaryDirectory
    html=Path(__file__).with_name('index.html').read_bytes()
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'index.html'
        path.write_bytes(html)
        web.svc.ui_path=str(path)
        for enc,compressed in [(b'gzip',False),(b'br, gzip, deflate',True),(b'gzip;q=0',False),(b'identity',False)]:
            stream=Stream(enc)
            await web.handle(stream,stream)
            header,body=bytes(stream.data).split(b'\r\n\r\n')
            assert (b'Content-Encoding: gzip' in header)==compressed
            assert b'Content-Length: %d'%len(body) in header
            assert (gzip.decompress(body) if compressed else body)==html
            Path(str(path)+'.gz').write_bytes(gzip.compress(html))
        english=Path(tmp)/'en.html'
        english.write_bytes(b'English panel')
        stream=Stream(b'identity')
        stream.req=stream.req.replace(b'GET / ',b'GET /en ')
        await web.handle(stream,stream)
        assert stream.data.endswith(b'English panel')
        stream=Stream(b'')
        await web.reply(stream,'200 OK',{'ok':True})
        header,body=bytes(stream.data).split(b'\r\n\r\n')
        assert b'Content-Length: %d'%len(body) in header
    print('panel OK')

if __name__=='__main__':
    with patch.dict(sys.modules,service=SimpleNamespace()):
        asyncio.run(check())
