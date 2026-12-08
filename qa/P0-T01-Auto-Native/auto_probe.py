import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);w=int(sys.argv[3]);out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':w,'height':round(w*2.2)},is_mobile=True,has_touch=True)
 errors=[]
 def boot():
  t=c.new_page();t.on('pageerror',lambda e:errors.append(str(e)));t.goto(src.resolve().as_uri(),wait_until='domcontentloaded')
  t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(260)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'&&!km328Writing");return t
 def panel(t):
  t.evaluate("()=>{state.paused=true;$('modal').classList.remove('hidden');km333Screen($('modalBody'));}")
 def read(t):
  return t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));return {native:n.skillAuto,cache:lc.skillAuto,ram:state.skillAuto,visible:[...document.querySelectorAll('#km333Auto [data-auto]')].map(b=>b.dataset.auto),button:document.querySelector('[data-km3141-toggle=s1]').getAttribute('aria-pressed'),abort:window.autoAborts||0};}""")
 t=boot()
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:5,xp:0,skillAuto:['s3','s1','s2']});baseStats();if(!await km390Checkpoint())throw Error('fixture');}""")
 panel(t);a=read(t)
 assert a['native']==a['cache']==a['ram']==['s3','s1','s2'] and a['button']=='true',a
 t.screenshot(path=str(out/'before.png'))
 t.evaluate("""()=>{window.autoAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreAutoPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
  if(k===SAVE_V32&&typeof v==='string'&&!JSON.parse(v).skillAuto.includes('s1')){window.autoAborts++;this.transaction.abort();}return r;};}""")
 t.locator('[data-km3141-toggle=s1]').tap()
 t.wait_for_function("window.autoAborts>0&&!km328Writing&&!km390Entering")
 z=read(t);t.screenshot(path=str(out/'abort.png'))
 ok=z['native']==z['cache']==z['ram']==a['native'] and z['button']=='true' and not errors
 d=dict(width=w,passed=ok,before=a,abort=z,errors=errors)
 if ok:
  t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreAutoPut;}")
  t.locator('[data-km3141-toggle=s1]').tap()
  t.wait_for_function("!km390Entering&&!km328Writing&&document.querySelector('[data-km3141-toggle=s1]').getAttribute('aria-pressed')==='false'")
  g=read(t);assert g['native']==g['cache']==g['ram']==['s3','s2'],g
  t.locator('#km333Auto [data-auto=s2]').tap()
  t.wait_for_function("!km390Entering&&!km328Writing&&state.skillAuto[0]==='s2'")
  q=read(t);assert q['native']==q['cache']==q['ram']==['s2','s3'] and not t.evaluate("km333Open('s3')"),q
  t.screenshot(path=str(out/'accepted.png'))
  pending=t.evaluate("""async()=>{const db=km328Db,tr=db.transaction;let release;
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{document.querySelector('[data-km3141-toggle=s1]').click();db.transaction=tr;
      for(let i=0;i<120&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native completion');
      const x={order:state.skillAuto.slice(),dupe:await km333AutoToggle('s2'),busy:$('app').inert};release();return x;
    }finally{db.transaction=tr;}}""")
  assert pending==dict(order=['s2','s3'],dupe=False,busy=True),pending
  t.wait_for_function("!km390Entering&&document.querySelector('[data-km3141-toggle=s1]').getAttribute('aria-pressed')==='true'")
  slot=t.locator('#km333Auto [data-auto=s1]')
  slot.scroll_into_view_if_needed();r=slot.bounding_box()
  t.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);t.mouse.down()
  try:t.wait_for_function("!km390Entering&&!state.skillAuto.includes('s1')")
  finally:t.mouse.up()
  t.wait_for_function("document.querySelector('[data-km3141-toggle=s1]').getAttribute('aria-pressed')==='false'")
  lp=read(t)
  assert lp['native']==lp['cache']==lp['ram']==['s2','s3'],lp
  d.update(pending=pending,long_press=lp)
  t.close();t=boot();panel(t);re=read(t)
  assert re['native']==re['cache']==re['ram']==['s2','s3'] and re['button']=='false' and not errors,re
  t.locator('#closeModal').tap();assert t.locator('#modal').evaluate("e=>e.classList.contains('hidden')")
  d.update(confirmed=g,priority=q,reopened=re,back=True)
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close();sys.exit(not ok)
