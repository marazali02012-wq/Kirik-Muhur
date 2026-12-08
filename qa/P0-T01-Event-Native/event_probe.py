"""Daily login reward and claim-all, via actual event UI and native IDB outcomes."""
import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);w=int(sys.argv[3]);green=sys.argv[4]=='green';mode=sys.argv[5];bulk=mode!='single';cap=mode=='full'
out.mkdir(exist_ok=True);d=dict(width=w,green=green,mode=mode,errors=[])
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':w,'height':round(w*2.2)},has_touch=True,is_mobile=True)
 t=c.new_page()
 def boot():
  t.on('pageerror',lambda e:d['errors'].append(str(e)));t.goto(src.resolve().as_uri(),wait_until='domcontentloaded');t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(260)
   if t.locator('#km329Next').is_visible(): t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'&&!km328Writing")
 selector='#km204All' if bulk else '[data-km3131claim=login]'
 def panel():
  t.evaluate("km3124Category('event',2)")
  q=t.locator(selector);q.wait_for();return q
 def read():
  return t.evaluate("""async()=>{const r=await km328ReadIdb();const get=x=>[x.coins,x.materials,x.fly1010,[...x.event131.claimed].sort(),x.event131.loginDays.length,[...x.event131.weekClaimed].sort()];return {native:get(JSON.parse(r.raw)),local:get(JSON.parse(localStorage.getItem(SAVE_V32))),memory:get(state),toast:$('toast').textContent,aborts:window.eventAborts||0};}""")
 try:
  boot()
  t.evaluate("""([bulk,cap])=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:4,coins:1000,materials:10,fly1010:cap?99:0,event131:null});const d=km3131Ledger(state);if(bulk)Object.assign(d.counts,{hunt:12,quest:2,boss:1});state.event131=d;}""",[bulk,cap])
  assert t.evaluate('async()=>await km390Checkpoint()')
  base=[1000,10,99 if cap else 0,[],0,[]]
  want=([1370,47,99,['boss','d100','d40','d80','hunt','quest'],0,[]] if cap else [1400,50,1,['boss','d100','d40','d80','hunt','login','quest'],1,[]]) if bulk else [1030,13,1,['login'],1,[]]
  a=read();assert a['native']==a['local']==a['memory']==base;d['before']=a
  if cap:
   panel().tap();t.wait_for_function('!km390Entering&&state.event131.claimed.length===6')
   a=read();assert a['native']==a['local']==a['memory']==want,a
   assert t.locator('[data-km3131claim=login]').is_disabled()
   assert t.evaluate("async()=>await km204ClaimAll()")==dict(ok=False,why='fly')
   d['capacity']=a
  else:
   btn=panel()
   t.evaluate("""n=>{window.eventAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.eventPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
    if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).event131?.claimed?.length===n){window.eventAborts++;this.transaction.abort();}return r;};}""",len(want[3]))
   btn.tap();t.wait_for_function("window.eventAborts>0&&!km328Writing&&!km390Entering")
   a=read();d['abort']=a;assert a['native']==base and a['aborts']>0
   if not green:
    assert a['memory']==a['local']==want and 'alındı' in a['toast'],a
    t.screenshot(path=str(out/'old-abort.png'))
   else:
    assert a['local']==a['memory']==base and 'iptal' in a['toast'],a
    t.screenshot(path=str(out/'new-abort.png'));t.evaluate("()=>{IDBObjectStore.prototype.put=window.eventPut;}")
    panel()
    pending=t.evaluate("""sel=>{const db=km328Db,tr=db.transaction;let release;
     return (async()=>{db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
      try{document.querySelector(sel).click();db.transaction=tr;for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));
       if(!release)throw Error('no callback');const dup=sel==='#km204All'?await km204ClaimAll():await km3131Claim('login');const r={busy:km390Entering,dup,coins:state.coins,claimed:state.event131.claimed.length,shoes:state.fly1010};release();return r;}finally{db.transaction=tr;}})();}""",selector)
    assert pending==dict(busy=True,dup=dict(ok=False,why='state') if bulk else False,coins=1000,claimed=0,shoes=0),pending;d['pending']=pending
    t.wait_for_function("n=>!km390Entering&&!km328Writing&&state.event131.claimed.length===n",arg=len(want[3]))
    a=read();d['confirmed']=a;assert a['native']==a['local']==a['memory']==want,a
    t.screenshot(path=str(out/'accepted.png'));t.close();t=c.new_page();boot();a=read();d['reload']=a;assert a['native']==a['local']==a['memory']==want,a
    assert t.evaluate("async()=>await km3131Claim('login')") is False
    assert t.evaluate("async()=>await km204ClaimAll()")==dict(ok=False,why='none')
    assert t.evaluate("async()=>await km204ClaimAll(Date.now()-10000)")==dict(ok=False,why='clock')
  assert not d['errors'];d['passed']=True
 except Exception as e:d.update(passed=False,exception=str(e))
 finally:
  (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));c.close();b.close()
sys.exit(not d['passed'])
