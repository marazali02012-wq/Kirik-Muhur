import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
src,w,out=Path(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3])
out.mkdir(parents=True,exist_ok=True)
q={'width':w,'errors':[]}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':w,'height':{320:568,360:800,393:852,412:915}[w]},has_touch=True,is_mobile=True)
 t=c.new_page();t.on('pageerror',lambda e:q['errors'].append(str(e)))
 t.goto(src.resolve().as_uri());t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted")
 t.locator('#km3114Start').tap()
 for _ in range(6):
  t.wait_for_timeout(250)
  if t.locator('#km329Next').is_visible(): t.locator('#km329Next').tap()
 t.wait_for_function("state.mode==='game'")
 t.evaluate("()=>{state.missionIndex=1;state.introRouting=false;state.manual156=true;stopMissionMovement();syncUI()}")
 t.wait_for_function("!$('km3106Rail').hidden",timeout=3000)
 t.evaluate("""()=>{km330Bubble={npc:'elder',text:'[Kırık Tapınak] Mühür Kolosu bölgeyi tehdit ediyor. Yolu takip et ve köye dön.',until:performance.now()+4200};km330DrawBubble();}""")
 t.locator('#km3118Dialogue').wait_for(state='visible')
 q.update(t.evaluate("""()=>{const d=$('km3118Dialogue'),g=d.getBoundingClientRect(),rr=$('km3106Rail').getBoundingClientRect();
 const controls=[...$('km3106Rail').querySelectorAll('button')].filter(x=>x.clientWidth).map(btn=>{
  const r=btn.getBoundingClientRect();return {id:btn.id,x:r.left,area:Math.max(0,Math.min(g.right,r.right)-Math.max(g.left,r.left))*Math.max(0,Math.min(g.bottom,r.bottom)-Math.max(g.top,r.top)),
    tapped:!!document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)?.closest('#'+btn.id)};
 });
 return {dialogue:{left:g.left,right:g.right,top:g.top,bottom:g.bottom,text:d.textContent,scrollWidth:d.scrollWidth,clientWidth:d.clientWidth,scrollHeight:d.scrollHeight,clientHeight:d.clientHeight},rail:{left:rr.left,right:rr.right},controls};
 }"""))
 t.screenshot(path=out/'screen.jpg',quality=82)
 q['passed']=q['dialogue']['text'].endswith('Yolu takip et ve köye dön.') and not q['errors'] and len(q['controls'])==4 and all(x['area']==0 and x['tapped'] for x in q['controls']) and q['dialogue']['scrollWidth']<=q['dialogue']['clientWidth'] and q['dialogue']['scrollHeight']<=q['dialogue']['clientHeight']
 b.close()
(out/'result.json').write_text(json.dumps(q,ensure_ascii=False,indent=2))
print(json.dumps(q,ensure_ascii=False));sys.exit(not q['passed'])
