"""Günlük Av Emri real-UI tests: native failure, held completion, XP and reopen."""
import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);w=int(sys.argv[3]);green=sys.argv[4]=='green';mode=sys.argv[5]
out.mkdir(exist_ok=True);d=dict(width=w,green=green,mode=mode,errors=[])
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
  t.evaluate("km3124Category('event',0)")
  q=t.locator('[data-km122claim="0"]');q.wait_for();return q
 def read():
  return t.evaluate("""async()=>{const r=await km328ReadIdb();const pick=x=>({coins:x.coins,dust:x.materials,xp:x.xp,level:x.level,receipt:x.hunt122.list[0].c,bank:x.cap106.bank,hp:x.player?.hp??x.hp,mp:x.player?.mp??x.mp});
  return {native:pick(JSON.parse(r.raw)),local:pick(JSON.parse(localStorage.getItem(SAVE_V32))),memory:pick(state),toast:$('toast').textContent,aborts:window.huntAborts||0};}""")
 try:
  boot()
  r=t.evaluate("""async mode=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:4,coins:1000,materials:10,missionIndex:3,questRewards:['mission-0','mission-1','mission-2'],hunt122:null});
    state.xp=mode==='level'?km29Need(4)-1:0;state.cap106=km1106San(null,state);baseStats();state.player.hp=50;state.player.mp=10;
    const l=km122Ledger(state);if(!l.list[0])throw Error('hunt locked');l.list[0].n=l.list[0].need;state.hunt122=l;
    const r=km122Reward(l.list[0],0),want={level:state.level,xp:state.xp+r.xp};while(want.xp>=km29Need(want.level)){want.xp-=km29Need(want.level);want.level++;}
    if(!await km390Checkpoint())throw Error('fixture');return {...r,...want};}""",mode)
  base=read();assert base['native']==base['memory']==base['local'] and not base['native']['receipt'];d['before']=base;d['reward']=r
  want=base['native']|dict(coins=1000+r['gold'],dust=10+r['dust'],xp=r['xp'],level=r['level'],receipt=True)
  btn=panel()
  t.evaluate("""()=>{window.huntAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreHuntPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
    if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).hunt122?.list[0]?.c){window.huntAborts++;this.transaction.abort();}return r;};}""")
  btn.tap();t.wait_for_function('window.huntAborts>0&&!km328Writing&&!km390Entering')
  a=read();d['abort']=a;assert a['native']==base['native'] and a['aborts']>0,a
  def compare(v):
   if r['level']>4:assert v['hp']>50 and v['mp']>10,v
   else:assert v['hp']==50 and v['mp']==10,v
   for k,x in want.items():
    if k not in ['hp','mp']:assert v[k]==x,(k,v,x)
  if not green:
   assert a['local']==a['memory'] and 'Av emri ödülü' in a['toast'];compare(a['memory'])
   t.screenshot(path=str(out/'old-abort.png'))
  else:
   assert a['local']==a['memory']==base['native'] and 'geri alındı' in a['toast'],a
   t.screenshot(path=str(out/'new-abort.png'));t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreHuntPut;}")
   panel()
   pending=t.evaluate("""async()=>{const db=km328Db,tr=db.transaction;let release;
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{document.querySelector('[data-km122claim="0"]').click();db.transaction=tr;for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('no commit callback');
     const r={busy:km390Entering,dup:await km122Claim(0),coins:state.coins,receipt:state.hunt122.list[0].c,level:state.level};release();return r;
    }finally{db.transaction=tr;}}""")
   d['pending']=pending;assert pending==dict(busy=True,dup=dict(ok=False,why='busy'),coins=1000,receipt=False,level=4)
   t.wait_for_function("!km390Entering&&!km328Writing&&state.hunt122.list[0].c");a=read();d['confirmed']=a
   assert a['native']==a['local']==a['memory'],a;compare(a['memory'])
   t.screenshot(path=str(out/'accepted.png'))
   # Level 5 automatically grants an existing one-time reward after re-entry.
   if r['level']>=5:
    t.evaluate("async()=>{state.questRewards=[...state.questRewards,'lv335-5'];if(!await km390Checkpoint())throw Error('existing reward receipt fixture');}")
   t.close();t=c.new_page();boot();a=read();d['reload']=a
   saved_fields=('coins','dust','xp','level','receipt','bank'); stable=lambda v:tuple(v[k] for k in saved_fields)
   assert stable(a['native'])==stable(a['local'])==stable(a['memory'])==stable(want),a
   assert all(a[k]['hp']==d['confirmed'][k]['hp'] and a[k]['mp']>=d['confirmed'][k]['mp'] for k in ('native','local','memory')),a
   assert t.evaluate("async()=>await km122Claim(0)")==dict(ok=False,why='locked')
   assert t.evaluate("async()=>await km122Claim(0,Date.now()-10000)")==dict(ok=False,why='clock')
  assert not d['errors'];d['passed']=True
 except Exception as e:d.update(passed=False,exception=str(e))
 finally:
  (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));c.close();b.close()
sys.exit(not d['passed'])
