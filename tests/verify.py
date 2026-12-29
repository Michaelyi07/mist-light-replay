"""Optional acceptance harness. Run from the package root, use a fresh output directory."""
import sys, subprocess, json, csv, math, platform, hashlib, time, datetime, importlib.metadata
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
sys.stdout.reconfigure(encoding='utf-8',line_buffering=True)
out=Path(sys.argv[1]); out.mkdir()
def stamp():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def csvdata(file):
 with open('inputs/'+file,encoding='utf8') as src:return list(csv.DictReader(src))
def save(name,obj):
 (out/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf8')
def screenshot(name):p.screenshot(path=str(out/(name+'.png')),full_page=True)
def negative(check):
 try:check()
 except AssertionError:
  print('NEGATIVE rejected (assertion failure)');return
 raise AssertionError('negative control failed to detect incorrect result')
def run():
 global p,ctx,b
 print(stamp(),platform.system(),platform.version(),'Python',platform.python_version(),'Playwright',importlib.metadata.version('playwright'),'Pillow',importlib.metadata.version('Pillow'))
 print('node -v',subprocess.check_output(['node','-v'],text=True).strip())
 print('node serve.mjs')
 s=subprocess.Popen(['node','serve.mjs'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.PIPE)
 try:
  url=s.stdout.readline().decode().strip()
  assert url.startswith('http://127.0.0.1:') and url.endswith('/reference/index.html'),url
  print('listening /reference/index.html')
  with sync_playwright() as pw:
   b=pw.chromium.launch(executable_path=sys.argv[2] if len(sys.argv)>2 else None,args=['--disable-gpu','--renderer-process-limit=1','--disable-background-networking','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
   print('Chromium',b.version)
   ctx=b.new_context(viewport={'width':960,'height':820},device_scale_factor=1,service_workers='block')
   errors=[];assets=[];external=[]
   def route(r):
    if r.request.url.startswith(url.split('/reference/')[0]+'/'):r.continue_()
    else:external.append(r.request.url);r.abort()
   ctx.route('**/*',route)
   p=ctx.new_page()
   p.on('pageerror',lambda e:errors.append(str(e)))
   p.on('console',lambda m:errors.append(m.type+' '+m.text))
   p.on('response',lambda r:assets.append([r.url.split('/reference/')[-1],r.status,r.headers.get('content-type')]))
   assert p.goto(url).status==200
   assert len(assets)==3 and all(x[1]==200 for x in assets)
   print('resources',assets)
   ctx.set_offline(True)
   print('offline',p.evaluate('!navigator.onLine'))
   assert p.evaluate('!navigator.onLine')
   test()
   p.set_viewport_size({'width':390,'height':844})
   p.wait_for_timeout(150)
   assert p.evaluate('document.documentElement.scrollWidth<=390')
   p.click('[data-t="100"]')
   assert p.inner_text('#angle')=='90°'
   p.click('[data-t="200"]')
   assert p.inner_text('#angle')=='180°'
   print('mobile controls PASS')
   screenshot('mobile')
   ctx.close()
   page=b.new_page()
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(Path('reference/index.html').resolve().as_uri())
   assert page.locator('svg').count() and page.locator('button').first.is_enabled()
   page.close();b.close()
   print('console & exceptions',errors,'nonlocal requests',external)
   assert not errors and not external
 finally:
  rest=s.communicate(b'stop\n',timeout=12)[0]
  print('server exit',s.returncode,rest.decode())
  assert s.returncode==0 and not rest
 print(stamp(),'PASS')


def test():
 import xml.etree.ElementTree as ET
 spec=json.loads(Path('inputs/sweep.json').read_text())
 dots=csvdata('polar.csv');curve=spec['curve']
 frames=list(csv.DictReader(Path('reference/frames.csv').read_text().splitlines()))
 tree=ET.parse('reference/scene.svg')
 paths=json.loads(Path('reference/paths.json').read_text())
 assert paths==[e.attrib for e in tree.iter() if e.tag.endswith('}path')]
 assert p.eval_on_selector_all('#scene path','els=>els.map(e=>Object.fromEntries([...e.attributes].filter(a=>e.id!=="beam"||a.name!=="transform").map(a=>[a.name,a.value])))')==paths
 assert len(frames)==15 and len(dots)==345
 def check(k,expected=None):
  # Independent absolute event times for three revolutions, no app functions.
  time_s=k/100
  state=p.evaluate("""()=>({
    angle:document.querySelector('#angle').textContent,
    rot:document.querySelector('#beam').getAttribute('transform'),
    t:document.querySelector('#time').textContent, count:Number(document.querySelector('#lit').textContent),
    dots:[...document.querySelectorAll('#mist circle')].map(d=>[+d.getAttribute('cx'),+d.getAttribute('cy'),+d.getAttribute('r'),+getComputedStyle(d).opacity])
    })""")
  assert state['t']==f'{time_s:.2f} s'
  deg=float(state['angle'][:-1])
  assert abs(deg-(time_s*spec['speed'])%360)<1e-7 and state['rot']==f'rotate({deg:g} 500 219)'
  if expected is not None:assert deg==expected
  count=0;worst=0;worst_xy=0
  assert len(state['dots'])==len(dots)
  for row,(x,y,r,v) in zip(dots,state['dots']):
   az=float(row['azimuth_deg']);theta=math.radians(az);radius=float(row['radius_px'])
   assert r==float(row['dot_px'])
   worst_xy=max(worst_xy,math.hypot(x-500-radius*math.cos(theta),y-219-radius*math.sin(theta)))
   events=[az/spec['speed']+turn*spec['period'] for turn in [-1,0,1]]
   age=time_s-max(t for t in events if t<=time_s+1e-10)
   value=0
   for (x1,y1),(x2,y2) in zip(curve,curve[1:]):
    if x1-1e-9<=age<=x2+1e-9:
     value=((x2-age)*y1+(age-x1)*y2)/(x2-x1);break
   count+=value>1e-9
   worst=max(worst,abs(v-value))
  assert worst<=1e-5 and worst_xy<.001 and state['count']==count,(k,worst,worst_xy,count,state['count'])
  return [k,deg,count,worst,worst_xy]
 def mark(k):
  p.locator(f'[data-t="{k}"]').click()
 def at(k):
  base=round(k/100)*100;mark(base)
  p.focus('#seek')
  for _ in range(abs(k-base)):p.keyboard.press('ArrowRight' if k>=base else 'ArrowLeft')
 def still(k):
  read="()=>[...document.querySelectorAll('#mist circle')].map(e=>getComputedStyle(e).opacity)"
  start=p.evaluate(read);a=check(k)
  p.wait_for_timeout(650)
  assert start==p.evaluate(read) and check(k)==a
  print('frozen 650ms',a[:3])
 def mask():
  return p.evaluate("""()=>{const g=document.querySelector('#mist'),s=document.querySelector('#scene'),t=document.querySelector('#tower');
    return g.parentNode===s&&t.parentNode===s&&!!(g.compareDocumentPosition(t)&Node.DOCUMENT_POSITION_FOLLOWING)&&getComputedStyle(document.querySelector('#masonry')).fillOpacity==='1'}""")
 assert mask()
 print('paths',len(paths),'initial',check(0)[:3])
 screenshot('dawn')
 # The browser's native range element handles actual dragging and pause.
 p.click('#play');p.wait_for_timeout(250)
 assert p.inner_text('#play')=='暂停' and p.input_value('#seek')!='0'
 b= p.locator('#seek').bounding_box()
 x=b['x'];y=b['y']+b['height']/2
 p.mouse.move(x+10,y);p.mouse.down();p.mouse.move(x+b['width']/2,y,steps=6);p.mouse.up()
 assert abs(int(p.input_value('#seek'))-200)<=1
 if int(p.input_value('#seek'))!=200:mark(200)
 assert p.inner_text('#play')=='播放'
 still(200);screenshot('half')
 print('wrong target 181°');negative(lambda:check(200,181))
 p.mouse.move(x+b['width']/2,y);p.mouse.down();p.mouse.move(x+8+(b['width']-16)/4,y,steps=6);p.mouse.up()
 assert abs(int(p.input_value('#seek'))-100)<=1
 if int(p.input_value('#seek'))!=100:mark(100)
 print('reverse',check(100,90)[:3]);screenshot('quarter')
 assert float(p.locator('#drop0').get_attribute('opacity'))==1
 # 0 is behind opaque masonry. Compare the rendered pixel to another time.
 def pixel():
  el=p.locator('#scene');w=el.bounding_box()
  from io import BytesIO
  img=Image.open(BytesIO(el.screenshot())).convert('RGB')
  return img.getpixel((round(w['width']*.5),round(w['height']*307/520)))
 covered=pixel()
 mark(0);assert float(p.locator('#drop0').get_attribute('opacity'))==0
 assert pixel()==covered and covered!=(255,241,169)
 print('drop0 covered',covered)
 results=[]
 for row in frames:
  k=round(float(row['seconds'])*100);at(k);r=check(k,float(row['angle_deg']))
  assert int(row['lit'])==r[2] and mask()
  results.append(r)
 save('frames.json',results)
 print('frames / dots',len(results),len(dots),'maxOpacityError',max(r[3] for r in results),'maxPositionError',max(r[4] for r in results))
 mark(0);p.click('#back');check(399);p.click('#next');check(400);p.click('#next');check(1)
 mark(400);p.click('#back');p.click('#play')
 p.wait_for_function("()=>+document.querySelector('#seek').value<200",timeout=5000)
 assert p.inner_text('#play')=='暂停'
 p.uncheck('#loop')
 before=int(p.input_value('#seek'))
 p.wait_for_timeout(220)
 after=int(p.input_value('#seek'))
 print('loop off during second lap',before,after,p.inner_text('#play'))
 assert before<after<400 and p.inner_text('#play')=='暂停'
 p.wait_for_function("()=>document.querySelector('#play').textContent==='播放'",timeout=6000)
 check(400)
 mark(100);check(100)
 p.uncheck('#loop');mark(400);p.click('#back');p.click('#play')
 p.wait_for_function("()=>document.querySelector('#play').textContent==='播放'")
 check(400);p.click('#next');check(400)
 p.click('#play');p.wait_for_timeout(100);assert int(p.input_value('#seek'))<400
 p.click('#reset');check(0);p.click('#back');check(0)
 p.emulate_media(reduced_motion='reduce')
 p.wait_for_function("()=>document.querySelector('#play').disabled")
 assert p.is_checked('#single')
 p.click('#next');still(1);screenshot('reduced')
 p.uncheck('#single');assert p.is_enabled('#play')
 p.check('#loop');mark(200)
 print('wrap, stop, replay, reset, single-step, resume control PASS')
run()
