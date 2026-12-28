from playwright.sync_api import sync_playwright
from tools.seo import SITEMAP_PATHS, WATCH
from pathlib import Path
from urllib.parse import urlparse
import uuid, tempfile, shutil
from tools.secure_public import build
import re
work = tempfile.TemporaryDirectory()
root = Path(work.name)
for path in Path(".dockerignore").read_text().splitlines():
 if not path.startswith("!") or path.startswith(("!server","!tests","!tools","!trials")):continue
 dest=root/path[1:]
 dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(path[1:],dest)
build(root,root/"hashes.conf")
hashes=dict(re.findall(r'set \$(\w+)_hashes "([^"]+)"', (root/'hashes.conf').read_text()))
csp=re.search(r'Content-Security-Policy "([^"]+)"',Path("nginx.conf").read_text())[1]
for tag, values in hashes.items():
 csp=csp.replace('$'+tag+'_hashes',values)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 for i,path in enumerate(SITEMAP_PATHS):
  p=b.new_page(viewport={'width':390 if i%2 else 1440,'height':844})
  p.set_default_timeout(3000)
  errors=[];sent=[];google=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.on('console',lambda msg:errors.append(msg.text) if 'Content Security Policy' in msg.text else None)
  def route(r):
   u=urlparse(r.request.url)
   if 'googletagmanager' in u.netloc or 'google-analytics' in u.netloc:
    google.append(u.path);return r.fulfill(body='',content_type='application/javascript')
   if u.netloc!='crowdpixel.es':return r.abort()
   if u.path=='/api/lite/ticket':return r.fulfill(json={'ticket':'test','site':None})
   if u.path=='/api/lite/leads':
    sent.append(r.request.post_data_json);return r.fulfill(json={'accepted':True,'reference':sent[-1]['requestId']})
   f=root/Path(u.path.lstrip('/')+('index.html' if u.path.endswith('/') else ''))
   if f.suffix not in ['.html','.js','.css'] or not f.is_file():return r.abort()
   r.fulfill(path=f,headers={'Content-Security-Policy':csp} if f.suffix=='.html' else {})
  p.route('**/*',route)
  p.goto('https://crowdpixel.es/'+path+'?private=secret')
  assert not google and p.evaluate('!!window.cpMetrics'),(path,errors)
  panel=p.locator('section[aria-label="Cookies"]')
  link=p.locator('footer a').filter(has_text='ookie').first
  assert link.count(),path
  panel.locator('button').first.click()
  assert not google
  link.evaluate('el=>el.click()')
  panel.locator('button').last.click()
  p.wait_for_timeout(120)
  assert google==['/gtm.js'],(path,google)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),path
  if path.startswith('lite/') and path not in WATCH:
   p.locator('.hero [data-register]').first.evaluate('el=>el.click()')
   p.evaluate("""()=>{let f=document.querySelector('#tarifa-form'); for(let e of f.querySelectorAll('input[required]')){if(e.type=='checkbox')e.checked=true;else e.value=e.type=='email'?'test@example.com':'Prueba'}f.requestSubmit()}""")
   p.wait_for_timeout(2600)
   assert sent and sent[0]['kind']=='demo',(path,sent)
   p.evaluate("""ref=>{cpMetrics.lead('demo','DEMO',ref);cpMetrics.lead('tariff','SALA',crypto.randomUUID());cpMetrics.lead('contact','SALA',crypto.randomUUID());cpMetrics.lead('demo','DEMO',null);
   let o={state:'paid',sandbox:1,livemode:false,transaction_id:'order123',currency:'EUR',subtotal:11000,discount:1000,tax:2100,total:12100,plan:'SALA'};
   cpMetrics.purchase(o);o.sandbox=0;o.livemode=true;o.transaction_id='order456';cpMetrics.purchase(o);cpMetrics.purchase(o)}""",sent[0]['requestId'])
   data=p.evaluate('dataLayer.map(a=>Array.from(a))')
   assert [a[1] for a in data if a and a[0]=='event']==['demo_request','tariff_request','purchase'],path
   assert all(x not in str(data) for x in ('secret','order123','@',sent[0]['requestId'])) and data[-1][2]['value']==100
   p.keyboard.press('Escape')
  link.evaluate('el=>el.click()')
  panel.locator('button').first.evaluate('el=>el.click()')
  assert p.evaluate('window["ga-disable-G-WEG42FC7PD"]') and not errors,(path,errors)
  print(path,'OK',flush=True);p.close()
 b.close()
