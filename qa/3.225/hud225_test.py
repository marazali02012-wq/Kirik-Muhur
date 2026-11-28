from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
s=Path(__file__).with_name('index.html').read_text().replace("const KM220_PREVIEW=location.hash==='#onizleme';","const KM220_PREVIEW=true;")
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True);results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':320,'height':568},device_scale_factor=1,is_mobile=True,has_touch=True)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate("Object.defineProperty(window,'indexedDB',{get(){throw new Error('storage blocked')}});Object.defineProperty(window,'localStorage',{get(){throw new Error('storage blocked')}});")
 page.set_content(s,wait_until='domcontentloaded',timeout=30000)
 page.locator('#km3114Start').click(timeout=5000)
 for i in range(3):page.locator('#km329Next').click(timeout=10000)
 assert page.locator('#app').get_attribute('data-km-screen')=='world'
 page.evaluate('state.paused=true;syncUI()')
 for w,h in [(320,568),(360,800),(393,852),(412,915)]:
  page.set_viewport_size({'width':w,'height':h});page.evaluate('syncUI()');page.wait_for_timeout(120)
  d=page.evaluate('''()=>{let a=document.querySelector('#questPanel'),r=a.getBoundingClientRect(),v=id=>{let e=document.getElementById(id);return getComputedStyle(e).display!=='none'&&!e.hidden};return {height:Math.round(r.height),width:Math.round(r.width),top:Math.round(r.top),areaPct:+(100*r.width*r.height/(innerWidth*innerHeight)).toFixed(2),more:v('km188More'),skip:v('km185Skip'),side:v('km329Side'),track:v('trackBtn'),trackHeight:document.querySelector('#trackBtn').getBoundingClientRect().height,moreHeight:document.querySelector('#km188More').getBoundingClientRect().height,overflow:a.scrollWidth>a.clientWidth+2}}''')
  page.screenshot(path=out/f'world-{w}.png');d.update(w=w,h=h);results.append(d);print(d,flush=True)
 page.set_viewport_size({'width':320,'height':568});page.evaluate('syncUI()')
 if page.locator('#km188More').is_visible():
  page.locator('#km188More').click(timeout=3000);page.wait_for_timeout(100)
  assert page.locator('#km185Skip').is_visible() and page.locator('#km329Side').is_visible()
  page.screenshot(path=out/'expanded-320.png')
  page.locator('#km188More').click(timeout=3000)
  assert not page.locator('#km185Skip').is_visible() and not page.locator('#km329Side').is_visible()
  results[0]['expandCollapse']=True
  page.locator('#km3118QuestFold').click(timeout=3000);assert not page.locator('#km3118QuestContent').is_visible()
  page.locator('#km3118QuestFold').click(timeout=3000);assert page.locator('#km3118QuestContent').is_visible()
  results[0]['fold']=True
 b.close()
 (out/'results.json').write_text(json.dumps({'cases':results,'errors':errors},indent=2))
 assert not errors,errors
 assert results[0]['more'] and not results[0]['side'] and not results[0]['skip'], 'Short screen does not group secondary tutorial actions'
 assert results[0]['moreHeight']>=44,results[0]
 assert results[0]['height']<=200 and results[0]['expandCollapse'] and results[0]['fold'],results[0]
 assert all(r['track'] and r['trackHeight']>=44 and not r['overflow'] for r in results),results
