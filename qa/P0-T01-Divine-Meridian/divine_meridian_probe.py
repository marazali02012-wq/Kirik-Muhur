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
 case=sys.argv[4]
 is_div=case=='divine'
 key='divine148' if is_div else 'meridian149'
 selector='#km3148Up' if is_div else '#km3149Activate'
 t=boot()
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:60,missionIndex:30,questRewards:Array.from({length:30},(_,i)=>'mission-'+i),coins:3000,materials:200,divine148:{lv:4},meridian149:{n:5}});
 const row=wins=>({day:km3101Day(Date.now()),used:0,readyAt:0,lastAt:0,wins});
 state.bossLife={ash_elite:row(6),world_colossus:row(6)};
 baseStats();state.player.hp=333;state.player.mp=75;if(!await km390Checkpoint())throw Error('fixture');}""")
 def panel(t):
  t.evaluate("d=>d?km3148UI():km3149UI()",is_div)
 def read(t):
  return t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));const snap=w=>({lv:km3148San(w).lv,node:km3149San(w).n,essence:km3149Balance(w),gold:w.coins,dust:w.materials});const p=state.player;return {native:snap(n),cache:snap(lc),ram:snap(state),atk:p.attack,def:p.def,maxHp:p.maxHp,hp:p.hp,mp:p.mp,abort:window.batchAborts||0};}""")
 panel(t);a=read(t);assert a['native']==a['cache']==a['ram']==dict(lv=4,node=5,essence=3,gold=3000,dust=200),a
 assert t.locator(selector).is_enabled()
 t.screenshot(path=str(out/'before.png'))
 t.evaluate("""d=>{window.batchAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreBatchPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
  if(k===SAVE_V32&&typeof v==='string'){const x=JSON.parse(v);if(d?x.divine148?.lv===5:x.meridian149?.n===6){window.batchAborts++;this.transaction.abort();}}return r;};}""",is_div)
 t.locator(selector).tap()
 t.wait_for_function("window.batchAborts>0&&!km328Writing&&!km390Entering")
 z=read(t);t.screenshot(path=str(out/'abort.png'))
 ok=all(z[k]==a[k] for k in a if k!='abort') and t.locator(selector).is_enabled() and not errors
 d=dict(case=case,width=w,passed=ok,before=a,abort=z,errors=errors)
 if ok:
  t.evaluate("""()=>{window.oldReceipts=state.questRewards;state.questRewards=state.questRewards.filter(x=>x!=='mission-27');}""")
  panel(t);assert t.locator(selector).is_disabled()
  t.evaluate("""d=>{state.questRewards=window.oldReceipts;if(d){window.oldGold=state.coins;state.coins=719;}else{window.oldWins=state.bossLife.ash_elite.wins;state.bossLife.ash_elite.wins=window.oldWins-1;}}""",is_div)
  panel(t);assert t.locator(selector).is_disabled()
  t.evaluate("""d=>{if(d)state.coins=window.oldGold;else state.bossLife.ash_elite.wins=window.oldWins;}""",is_div)
  panel(t);assert t.locator(selector).is_enabled()
  d['gates']=True
  t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreBatchPut;}")
  pending=t.evaluate("""async({s,d})=>{const db=km328Db,tr=db.transaction;let release;
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{document.querySelector(s).click();db.transaction=tr;for(let i=0;i<120&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native completion');
      const x={lv:km3148San().lv,node:km3149San().n,dupe:d?await km3149Activate():await km3148Upgrade(),busy:$('app').inert};release();return x;
    }finally{db.transaction=tr;}}""",dict(s=selector,d=is_div))
  assert pending==dict(lv=4,node=5,dupe=False,busy=True),pending
  t.wait_for_function("!km390Entering&&document.querySelector('"+selector+"')?.textContent==='TAMAMLANDI'")
  g=read(t);x=dict(lv=5,node=5,essence=3,gold=2280,dust=152) if is_div else dict(lv=4,node=6,essence=0,gold=3000,dust=200)
  assert g['native']==g['cache']==g['ram']==x,g
  assert (g['atk']-a['atk'],g['def']-a['def'],g['maxHp']-a['maxHp'])==((3,2,15) if is_div else (10,0,0))
  assert g['hp']==a['hp'] and g['mp']==a['mp']
  assert t.locator(selector).is_disabled()
  assert t.evaluate("async d=>d?await km3148Upgrade():await km3149Activate()",is_div) is False
  t.screenshot(path=str(out/'accepted.png'))
  t.locator('#km3148Back' if is_div else '#km3149Back').tap();assert not t.locator(selector).count()
  t.close();t=boot();panel(t);re=read(t)
  assert re['native']==re['cache']==re['ram'] and all(re['ram'][k]==x[k] for k in ['lv','node','essence']) and t.locator(selector).is_disabled() and not errors,re
  d.update(pending=pending,confirmed=g,reopened=re,back=True)
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close();sys.exit(not ok)
