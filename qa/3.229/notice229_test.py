from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
source=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
s=source.read_text();assert s.count("const KM220_PREVIEW=location.hash==='#onizleme';")==1
s=s.replace("const KM220_PREVIEW=location.hash==='#onizleme';","const KM220_PREVIEW=true;")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':360,'height':800},device_scale_factor=1,is_mobile=True,has_touch=True)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate("Object.defineProperty(window,'indexedDB',{get(){throw new Error('storage blocked')}});Object.defineProperty(window,'localStorage',{get(){throw new Error('storage blocked')}});")
 page.set_content(s,wait_until='domcontentloaded',timeout=30000)
 page.locator('#km3114Start').click(timeout=5000)
 for i in range(3):page.locator('#km329Next').click(timeout=10000)
 assert page.locator('#app').get_attribute('data-km-screen')=='world'
 page.evaluate('state.paused=true;syncUI()')
 results=[]
 for w,h in [(320,568),(360,800),(393,852),(412,915)]:
  page.set_viewport_size({'width':w,'height':h});page.evaluate("syncUI();notify('Ganimet kaydedilemedi. Ganimet yerde kaldı.')");page.wait_for_timeout(200)
  d=page.evaluate('''()=>{const e=document.querySelector('#app'),r=e.getBoundingClientRect(),p=getComputedStyle(e,'::after'),t=document.querySelector('#toast'),a=t.getBoundingClientRect(),n=x=>parseFloat(x)||0;const pw=n(p.width)+(p.boxSizing==='border-box'?0:n(p.paddingLeft)+n(p.paddingRight)+n(p.borderLeftWidth)+n(p.borderRightWidth)),ph=n(p.height)+(p.boxSizing==='border-box'?0:n(p.paddingTop)+n(p.paddingBottom)+n(p.borderTopWidth)+n(p.borderBottomWidth)),right=r.right-n(p.right),left=right-pw,top=r.top+n(p.top),bottom=top+ph;return {badgeVisible:p.display!=='none'&&p.content.includes('KAYITSIZ'),badgeLeft:left,badgeRight:right,toastRight:a.right,toastTop:a.top,toastHeight:a.height,overlap:Math.max(0,Math.min(right,a.right)-Math.max(left,a.left))*Math.max(0,Math.min(bottom,a.bottom)-Math.max(top,a.top)),gap:left-a.right,inside:a.left>=0&&a.right<=innerWidth&&a.top>=0&&a.bottom<=innerHeight,visible:Number(getComputedStyle(t).opacity)>.9,clipped:t.scrollWidth>t.clientWidth+1||t.scrollHeight>t.clientHeight+1,text:t.textContent}}''')
  d.update(w=w,h=h);results.append(d);print(d,flush=True);page.screenshot(path=out/f'notice-{w}.png')
 page.evaluate("delete document.documentElement.dataset.km220Preview;notify('Ganimet kaydedilemedi. Ganimet yerde kaldı.')")
 normal=page.evaluate("()=>({maxWidth:getComputedStyle(document.querySelector('#toast')).maxWidth,badge:getComputedStyle(document.querySelector('#app'),'::after').content})")
 b.close();(out/'results.json').write_text(json.dumps({'cases':results,'errors':errors,'normalCss':normal},indent=2,ensure_ascii=False));assert not errors,errors
 assert all(r['badgeVisible'] and r['inside'] and r['visible'] and not r['clipped'] and r['gap']>=4 and r['overlap']==0 for r in results),'Toast overlaps preview label or spacing is inadequate'
