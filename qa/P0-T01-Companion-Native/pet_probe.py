"""Native storage failure on the actual pet and mount upgrade buttons."""
import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);green=sys.argv[4]=='green';kind=sys.argv[5]
out.mkdir(exist_ok=True);d=dict(width=width,green=green,kind=kind,errors=[])
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 c=b.new_context(viewport=dict(width=width,height=round(width*2.2)),has_touch=True,is_mobile=True)
 t=c.new_page()
 def boot():
  t.on('pageerror',lambda e:d['errors'].append(str(e)));t.goto(src.resolve().as_uri(),wait_until='domcontentloaded');t.wait_for_function("km328Booted",timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(260)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'&&!km328Writing")
 def panel():
  t.evaluate('kind=>km3129Comp(kind)',kind)
  q=t.locator('#km3129Up');q.wait_for();return q
 def read():return t.evaluate("""async()=>{const r=await km328ReadIdb(),x=localStorage.getItem(SAVE_V32);const pick=x=>[x.coins,x.materials,x.mat29.pet_evo,x.mat29.mount_evo,x.petLv,x.mountLv,x.petOpen,x.mountOpen];return {native:pick(JSON.parse(r.raw)),local:pick(JSON.parse(x)),memory:pick(state),stats:[state.player.attack,state.player.def,state.player.speed],toast:$('toast').textContent,aborts:window.petAborts||0};}""")
 try:
  boot()
  t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:4,coins:1500,materials:100,petOpen:true,mountOpen:true,petLv:1,mountLv:1,pet:false,mount:false,mat29:km29MatSan({pet_evo:1,mount_evo:0})});baseStats();if(!await km390Checkpoint())throw Error('fixture');}""")
  before=read();base=[1500,100,1,0,1,1,True,True];assert before['native']==before['memory']==before['local']==base
  want=[1460,100,0,0,2,1,True,True] if kind=='pet' else [1460,98,1,0,1,2,True,True]
  d['before']=before;btn=panel()
  t.evaluate("""kind=>{window.petAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.petPut=put;p.put=function(v,k){const r=put.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v)[kind+'Lv']===2){window.petAborts++;this.transaction.abort();}return r;};}""",kind)
  btn.tap();t.wait_for_function('window.petAborts>0&&!km328Writing&&!km390Entering')
  after=read();d['abort']=after;assert after['native']==base and after['aborts']>0
  if not green:
   assert after['memory']==after['local']==want and 'Sv2' in after['toast'],after
   t.screenshot(path=str(out/'old-abort.png'))
  else:
   assert after['memory']==after['local']==base and after['stats']==before['stats'] and 'iptal' in after['toast'],after
   t.screenshot(path=str(out/'new-abort.png'))
   t.evaluate("()=>{IDBObjectStore.prototype.put=window.petPut;}")
   panel()
   pending=t.evaluate("""async kind=>{const db=km328Db,tx0=db.transaction;let release;
     db.transaction=function(...args){const tx=tx0.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
     try{$('km3129Up').click();db.transaction=tx0;for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));
       if(!release)throw Error('no terminal event');$('petBtn').click();$('mountBtn').click();const x={pet:state.pet,mount:state.mount,busy:km390Entering,again:await km334PetUp(kind),level:state[kind+'Lv'],coins:state.coins};release();return x;
     }finally{db.transaction=tx0;}}""",kind)
   assert pending==dict(pet=False,mount=False,busy=True,again=False,level=1,coins=1500),pending;d['pending']=pending
   t.wait_for_function("k=>!km390Entering&&!km328Writing&&state[k+'Lv']===2",arg=kind)
   yes=read();d['confirmed']=yes;assert yes['native']==yes['memory']==yes['local']==want,yes
   idx=0 if kind=='pet' else 1;assert yes['stats'][idx]==before['stats'][idx]+1,yes
   t.screenshot(path=str(out/'accepted.png'));t.close();t=c.new_page();boot()
   q=read();d['reload']=q;assert q['native']==q['memory']==q['local']==want and q['stats']==yes['stats'],q
  assert not d['errors'];d['passed']=True
 except Exception as e:d.update(passed=False,exception=str(e))
 finally:
  (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));c.close();b.close()
sys.exit(not d['passed'])
