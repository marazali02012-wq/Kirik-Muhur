"""Test actual skill-level UI against native storage failure and retry."""
import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);w=int(sys.argv[3]);green=sys.argv[4]=='green';key=sys.argv[5];out.mkdir(exist_ok=True)
d=dict(width=w,green=green,skill=key,errors=[])
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':w,'height':round(w*2.2)},has_touch=True,is_mobile=True)
 t=c.new_page()
 def boot():
  t.on('pageerror',lambda e:d['errors'].append(str(e)));t.goto(src.resolve().as_uri(),wait_until='domcontentloaded');t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(260)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'&&!km328Writing")
 def panel():
  t.evaluate("k=>{km333Sel=k;openModal('skills');}",key)
  q=t.locator(f'button[data-up="{key}"]');q.wait_for();return q
 def read():
  return t.evaluate("""async k=>{const r=await km328ReadIdb();const get=x=>[x.coins,x.materials,x.skillLv.s1,x.skillLv.s2,x.skillLv.heal,x.skillLv.s3];
   return {native:get(JSON.parse(r.raw)),local:get(JSON.parse(localStorage.getItem(SAVE_V32))),memory:get(state),mult:km333Mul(k),toast:$('toast').textContent,aborts:window.skillAborts||0};}""",key)
 try:
  boot()
  t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:4,coins:1500,materials:100,skillLv:{s1:1,s2:1,heal:1,s3:1}});baseStats();if(!await km390Checkpoint())throw Error('fixture');}""")
  base=[1500,100,1,1,1,1];expected=[1470,99,2,1,1,1] if key=='s1' else [1470,99,1,1,2,1];power=1.1 if key=='s1' else 1.08
  before=read();assert before['native']==before['local']==before['memory']==base and before['mult']==1;d['before']=before
  btn=panel();t.evaluate("""k=>{window.skillAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreSkillPut=put;
    p.put=function(v,key){const r=put.apply(this,arguments);if(key===SAVE_V32&&typeof v==='string'&&JSON.parse(v).skillLv[k]===2){window.skillAborts++;this.transaction.abort();}return r;};}""",key)
  btn.tap();t.wait_for_function("window.skillAborts>0&&!km328Writing&&!km390Entering")
  a=read();d['abort']=a;assert a['native']==base and a['aborts']>0
  if not green:
   assert a['memory']==a['local']==expected and a['mult']==power and 'Sv2' in a['toast'],a
   t.screenshot(path=str(out/'old-abort.png'))
  else:
   assert a['memory']==a['local']==base and a['mult']==1 and 'iptal' in a['toast'],a
   t.screenshot(path=str(out/'new-abort.png'))
   t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreSkillPut;}")
   assert t.evaluate("async()=>await km333Up('s3')") is False
   panel()
   pending=t.evaluate("""async k=>{const db=km328Db,tr=db.transaction;let release;
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{document.querySelector('[data-up='+k+']').click();db.transaction=tr;for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));
      if(!release)throw Error('no commit callback');const r={busy:km390Entering,dup:await km333Up(k),lv:state.skillLv[k],mult:km333Mul(k),gold:state.coins};release();return r;
    }finally{db.transaction=tr;}}""",key)
   assert pending==dict(busy=True,dup=False,lv=1,mult=1,gold=1500),pending;d['pending']=pending
   t.wait_for_function("k=>!km390Entering&&!km328Writing&&state.skillLv[k]===2",arg=key)
   a=read();d['accepted']=a;assert a['native']==a['local']==a['memory']==expected and a['mult']==power,a
   t.screenshot(path=str(out/'accepted.png'));t.close();t=c.new_page();boot();a=read();d['reload']=a
   assert a['native']==a['local']==a['memory']==expected and a['mult']==power,a
  assert not d['errors'];d['passed']=True
 except Exception as e:d.update(passed=False,exception=str(e))
 finally:
  (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));c.close();b.close()
sys.exit(not d['passed'])
