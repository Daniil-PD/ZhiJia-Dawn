from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json,threading,functools
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
sys.path.insert(0,'alarm')
from plan import DEFAULT
root=Path.cwd()
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'outputs/site')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 page=b.new_page(viewport={'width':1050,'height':930},locale='en-US')
 errors=[]
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.goto(url)
 page.wait_for_function("document.querySelector('#status').textContent===''")
 page.check('#erase')
 page.fill('#password','small')
 assert page.is_disabled('#flash')
 page.fill('#password','ExampleOnly1')
 assert page.is_enabled('#flash')
 assert page.evaluate("""async()=>{let m=await (await fetch(document.querySelector('#install').manifest)).json(),meta=await(await fetch('image.json')).json(),bin=await(await fetch(m.builds[0].parts[0].path)).arrayBuffer();return m.builds[0].chipFamily==='ESP32-C3'&&bin.byteLength===4194304&&new TextDecoder().decode(bin.slice(meta.offset,meta.offset+32)).trim()==='ExampleOnly1'}""")
 page.uncheck('#erase')
 page.fill('#password','')
 if '--screenshots' in sys.argv: page.screenshot(path='docs/images/installer.png',full_page=True)
 page.click('#lang')
 assert 'Установить' in page.inner_text('#flash')
 state=dict(profile=[2,127],remote='123456',pairState='',cfg=dict(DEFAULT,rise=True,fall=True),clock='06:48:12',mode='rise',level=28,color=20,metrics=dict(temp=39,rssi=-56,free=92400,up=12800,wdt=True,bt=True,mhz=80),faults={},storage={},ip='192.168.1.50',ssid='Home',src='ntp',ledCode=0)
 def route(r):
  path=r.request.url[len(url):]
  if path in ['/','/en','/ru']:
   return r.fulfill(path=root/'outputs/firmware'/('en.html' if path=='/en' else 'index.html'))
  if path=='/pair':state['pairState']='sent'
  if path=='/profile':state['profile']=list(r.request.post_data_json.values())
  r.fulfill(json=state)
 page.route(url+'/**',route)
 page.goto(url+'/en')
 page.fill('#key','demo')
 page.click('#login button')
 page.wait_for_selector('#app')
 for lang in ['en','ru']:
  page.goto(url+'/'+lang)
  page.wait_for_selector('#app')
  if '--screenshots' in sys.argv: page.screenshot(path='docs/images/panel-'+lang+'.png')
  state['pairState']=''
  page.click('#lamp summary')
  page.select_option('#version','1')
  page.fill('#group','8')
  page.click('#profile button')
  page.wait_for_function("document.querySelector('#msg').hidden===false")
  page.click('#pair')
  page.wait_for_function("document.querySelector('#pairState').textContent.length>0")
  assert state['profile']==[1,8]
  page.set_viewport_size({'width':375,'height':812})
  assert page.evaluate('document.documentElement.scrollWidth<=375')
  page.set_viewport_size({'width':1050,'height':930})
 assert not errors,errors
 b.close()
 print('Browser checks passed')
