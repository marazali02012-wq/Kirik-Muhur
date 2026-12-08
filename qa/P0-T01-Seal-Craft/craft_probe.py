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
  t.evaluate("km1103UI('xpd')");t.locator('#km1103Make').wait_for(state='visible',timeout=6000)
 def message():
  return t.locator('.km1103done').text_content(timeout=6000)
 def arm(target):
  t.evaluate("""target=>{window.__craftAbort=0;window.__craftPut=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){const z=window.__craftPut.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).jade110?.tick===target){window.__craftAbort++;this.transaction.abort()}return z;};}""",target)
 def disarm():
  t.evaluate('()=>{IDBObjectStore.prototype.put=window.__craftPut;}')
 def read():
  return t.evaluate("""async()=>{const d=await km328ReadIdb();if(!d.ok||!d.raw)throw Error('missing native');
  const pick=x=>({coins:x.coins,dust:x.materials,tick:x.jade110.tick,buy:x.jade110.buy,frag:x.jade110.frag,used:x.jade110.used});
  const raw=localStorage.getItem(SAVE_V32);if(!raw)throw Error('missing local');
  return {native:pick(JSON.parse(d.raw)),local:pick(JSON.parse(raw)),memory:pick(state),aborts:window.__craftAbort||0,toast:document.getElementById('toast').textContent};}""")
 try:
  t.goto(html.resolve().as_uri(),wait_until='domcontentloaded');boot()
  t.evaluate("""async()=>{closeModal();stopMissionMovement();state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=true;state.level=4;state.coins=2000;state.missionIndex=3;state.questRewards=['mission-0','mission-1','mission-2'];state.jade110=km1103San(null);state.jade110.frag=35;if(!km1103Open()||!await km390Checkpoint())throw Error('fixture');}""")
  t.wait_for_function('!km328Writing');before=read();pout['before']=before;assert before['native']==before['local']==before['memory']
  price,parts=t.evaluate('[KM1103.gold,KM1103.need]');assert (price,parts)==(200,10)
  panel();arm(1);t.locator('#km1103Make').tap()
  t.wait_for_function('window.__craftAbort>0&&!km390Entering&&!km328Writing',timeout=12000)
  after=read();after['msg']=message();pout['afterAbort']=after
  assert after['aborts']>0 and after['native']==before['native']
  safe=after['memory']==after['local']==before['memory'] and 'üretildi' not in after['msg']
  if not green:
   assert not safe and after['memory']['coins']==1800 and after['memory']['frag']==25 and after['memory']['tick']==1 and 'üretildi' in after['msg']
   t.screenshot(path=str(out/'false-success.png'))
  else:
   assert safe; t.screenshot(path=str(out/'abort.png'));disarm()
   pending=t.evaluate("""async()=>{const db=km328Db,orig=db.transaction;let release=null;
    db.transaction=function(...args){const tx=orig.apply(this,args);if(args[1]==='readwrite'){
    let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});
    tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{window.__craftPromise=km1103Craft(1);db.transaction=orig;for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));
     if(!release)throw Error('no completion');
     const r={guard:km390Entering,repeat:await km1103Craft(1),tick:state.jade110.tick,frag:state.jade110.frag,coins:state.coins};release();return r;
    }finally{db.transaction=orig;}}""")
   assert pending==dict(guard=True,repeat=dict(ok=False,why='busy'),tick=0,frag=35,coins=2000),pending
   pout['pending']=pending;assert t.evaluate('async()=>await window.__craftPromise')==dict(ok=True,n=1)
   q=read();pout['confirmed']=q;expected=before['memory']|dict(coins=1800,tick=1,frag=25)
   assert q['memory']==q['native']==q['local']==expected,(q,expected)
   panel();arm(3);t.locator('#km1103MakeAll').tap();t.wait_for_function('window.__craftAbort>0&&!km390Entering&&!km328Writing',timeout=12000)
   q=read();q['msg']=message();pout['bulkAbort']=q;assert q['memory']==q['native']==q['local']==expected and 'üretildi' not in q['msg']
   disarm(); t.locator('#km1103MakeAll').tap();t.wait_for_function("!km390Entering&&state.jade110.tick===3&&document.querySelector('.km1103done')?.textContent.includes('üretildi')",timeout=12000)
   expected=expected|dict(coins=1400,tick=3,frag=5)
   q=read();q['msg']=message();pout['bulkConfirmed']=q;assert q['memory']==q['native']==q['local']==expected and '+2 Sınav Mührü' in q['msg']
   t.screenshot(path=str(out/'success.png'))
   t.close();t=c.new_page();t.on('pageerror',lambda e:pout['errors'].append(str(e)));t.goto(html.resolve().as_uri(),wait_until='domcontentloaded');boot();t.wait_for_function('!km328Writing')
   q=read();pout['reopened']=q;assert q['memory']==q['native']==q['local']==expected,(q,expected)
   assert t.evaluate('async()=>await km1103Craft(1)')==dict(ok=False,why='frag')
  pout['passed']=not pout['errors']
 except Exception as e:pout['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(pout,ensure_ascii=False,indent=2));print(json.dumps(pout,ensure_ascii=False),flush=True);c.close();b.close()
sys.exit(0 if pout['passed'] else 1)
