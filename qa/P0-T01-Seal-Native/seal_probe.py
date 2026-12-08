"""Browser RED/GREEN for the existing in-game gold purchase of the Exam Seal."""
import sys,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);green=sys.argv[4]=='green';out.mkdir(parents=True,exist_ok=True)
pout={'width':width,'mode':sys.argv[4],'errors':[],'passed':False}
with sync_playwright() as p:
 kw={'args':['--no-sandbox']}; exe=os.environ.get('CHROMIUM')
 if exe:kw['executable_path']=exe
 b=p.chromium.launch(**kw)
 c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
 t=c.new_page();t.on('pageerror',lambda e:pout['errors'].append(str(e)))
 def boot():
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(280)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'",timeout=30000)
 def panel():
  t.evaluate("km3132Detail(KM3132_XPD)");t.locator('details:not([open])').filter(has=t.locator('#km1106Buy')).locator('summary').tap(timeout=3500) if not t.locator('#km1106Buy').is_visible() else None;t.locator('#km1106Buy').wait_for(state='visible',timeout=5000)
 def read():
  return t.evaluate("""async()=>{const d=await km328ReadIdb();if(!d.ok||!d.raw)throw Error('missing native');
  const pick=x=>({coins:x.coins,dust:x.materials,tick:x.jade110.tick,buy:x.jade110.buy,frag:x.jade110.frag,used:x.jade110.used});
  const raw=localStorage.getItem(SAVE_V32);if(!raw)throw Error('missing local');
  return {native:pick(JSON.parse(d.raw)),local:pick(JSON.parse(raw)),memory:pick(state),aborts:window.__sealAbort||0,toast:document.getElementById('toast').textContent};}""")
 try:
  t.goto(html.resolve().as_uri(),wait_until='domcontentloaded');boot()
  t.evaluate("""async()=>{closeModal();stopMissionMovement();state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=true;state.level=4;state.coins=2000;state.missionIndex=3;state.questRewards=['mission-0','mission-1','mission-2'];state.jade110=km1103San(null);state.jade110.frag=4;if(!km1103Open()||!await km390Checkpoint())throw Error('fixture');}""")
  t.wait_for_function('!km328Writing');before=read();pout['before']=before;assert before['native']==before['local']==before['memory']
  price=t.evaluate('km1106Price()');assert price>0
  panel()
  t.evaluate("""()=>{window.__sealAbort=0;window.__sealPut=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){const z=window.__sealPut.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).jade110?.buy===1){window.__sealAbort++;this.transaction.abort()}return z;};}""")
  t.locator('#km1106Buy').tap()
  t.wait_for_function('window.__sealAbort>0&&!km390Entering&&!km328Writing',timeout=12000)
  after=read();pout['afterAbort']=after;assert after['aborts']>0 and after['native']==before['native']
  safe=after['memory']==after['local']==before['memory'] and '+1 Sınav Mührü' not in after['toast']
  if not green:
   assert not safe,'RED did not reproduce'
   assert after['memory']['coins']==before['memory']['coins']-price and after['memory']['buy']==1
   t.screenshot(path=str(out/'false-success.png'))
  else:
   assert safe,'wrong success before native record'
   t.screenshot(path=str(out/'abort.png'))
   t.evaluate('()=>{IDBObjectStore.prototype.put=window.__sealPut;}')
   # Native commit is complete but its acknowledgement is held. Second request must not be admitted.
   pending=t.evaluate("""async()=>{const db=km328Db,orig=db.transaction;let release=null;
    db.transaction=function(...args){const tx=orig.apply(this,args);if(args[1]==='readwrite'){
    let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});
    tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{window.__sealPromise=km1106Buy();db.transaction=orig;for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));
     if(!release)throw Error('no completion');
     const r={guard:km390Entering,repeat:await km1106Buy(),tick:state.jade110.tick,buy:state.jade110.buy,coins:state.coins};release();return r;
    }finally{db.transaction=orig;}}""")
   pout['pending']=pending
   assert pending==dict(guard=True,repeat=dict(ok=False,why='busy'),tick=before['memory']['tick'],buy=0,coins=before['memory']['coins']),pending
   assert t.evaluate('async()=>await window.__sealPromise')==dict(ok=True,price=price)
   q=read();pout['confirmed']=q;expected=before['memory']|dict(coins=before['memory']['coins']-price,tick=1,buy=1)
   assert q['memory']==q['native']==q['local']==expected,(q,expected)
   panel();t.screenshot(path=str(out/'confirmed.png'))
   # A second actual tab instance (close original) reads the same record exactly once.
   t.close();t=c.new_page();t.on('pageerror',lambda e:pout['errors'].append(str(e)));t.goto(html.resolve().as_uri(),wait_until='domcontentloaded');boot();t.wait_for_function('!km328Writing')
   q=read();pout['reopened']=q;assert q['memory']==q['native']==q['local']==expected,(q,expected)
   # One valid second purchase and then the original daily limit.
   expected2=expected|dict(coins=expected['coins']-t.evaluate('km1106Price()'),tick=2,buy=2)
   panel();t.locator('#km1106Buy').tap(); t.wait_for_function("!km390Entering&&state.jade110.buy===2&&document.getElementById('toast').textContent.includes('+1 Sınav Mührü')");t.screenshot(path=str(out/'success.png'))
   assert t.evaluate('async()=>await km1106Buy()')==dict(ok=False,why='limit')
   q=read();pout['limit']=q;assert q['memory']==q['native']==q['local']==expected2
  pout['passed']=not pout['errors']
 except Exception as e:pout['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(pout,ensure_ascii=False,indent=2));print(json.dumps(pout,ensure_ascii=False),flush=True);c.close();b.close()
sys.exit(0 if pout['passed'] else 1)
