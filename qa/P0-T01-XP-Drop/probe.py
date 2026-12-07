"""Controlled XP defeat/arena timeout handler with native abort; no natural combat claim."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
outcome="drop"
proof={'outcome':outcome};errors=[];candidate=len(sys.argv)>5 and sys.argv[5]=='candidate'
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
 t=c.new_page();t.on('pageerror',lambda e:errors.append(str(e)))
 def boot():
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(300)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'",timeout=30000)
 def read():
  return t.evaluate("""async()=>{const r=await km328ReadIdb();
   const summary=v=>v?{xp:v.xp,level:v.level,bossLife:v.bossLife,questRewards:v.questRewards,interrupted:v.dungeonInterrupted,entry:v.entry1104,resume:v.resume1105}:null;
   let l=null;try{l=JSON.parse(localStorage.getItem(SAVE_V32))}catch(e){}
   return {disk:summary(r.ok&&r.raw?JSON.parse(r.raw):null),local:summary(l),memory:summary(state),run:km388Run?{status:km388Run.status,reward:km388Run.reward,commit:km388Run.kmP0BossCommit}:null,aborts:window.__xpAborts||0,blocked:!!(km388Run&&kmP0BossBlocked(km388Run)),text:$('modalBody')?.innerText?.slice(0,600)};
  }""")
 try:
  t.goto(html.resolve().as_uri());boot()
  # Preserve actual functions for auditing; never replace XP or wallet logic.
  proof['source']=t.evaluate("""()=>Object.fromEntries(['km3132Settle','km3132Panel','km388Finish','km388Exit','km1106PerKill'].map(k=>[k,typeof window[k]==='function'?String(window[k]):null]))""")
  t.evaluate("""()=>{closeModal();stopMissionMovement();state.level=70;state.xp=0;state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=false;state.missionIndex=Math.max(state.missionIndex,46);for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();state.player.hp=state.player.maxHp;save(false,null,true)}""")
  for _ in range(40):
   t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}")
   t.wait_for_timeout(120)
   if t.evaluate("km325RewardOpen"):t.locator('#km325RewardOk').tap();continue
   if not t.evaluate("km325RewardQueue.length"):break
  t.evaluate("()=>{closeModal();state.autoBattle=false;state.autoPath=false;stopMissionMovement()}")
  t.wait_for_function("!km328Writing&&km3180Idb",timeout=15000)
  assert t.evaluate("async()=>!!(await km388Start(KM3132_XPD))")
  t.wait_for_function("km388Run?.status==='active'&&state.enemies.length>0")
  t.evaluate("()=>{state.autoBattle=false;state.paused=false;km1104Mark()}")
  t.wait_for_function("km388Run?.km1104===true",timeout=15000)
  t.evaluate("km1105Write()")
  t.wait_for_function("!km328Writing",timeout=15000)
  t.reload(wait_until='domcontentloaded');boot()
  t.wait_for_function("!!state.resume1105",timeout=15000)
  t.wait_for_function("!km328Writing",timeout=15000)
  proof['before']=read()
  prior=proof['before']['disk']
  assert prior['resume'] or (prior['interrupted'] and prior['entry']),prior
  t.evaluate("""()=>{window.__xpAborts=0;const put=IDBObjectStore.prototype.put;window.__xpOriginalPut=put;IDBObjectStore.prototype.put=function(v,k){const z=put.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'&&!JSON.parse(v).dungeonInterrupted&&!JSON.parse(v).resume1105){window.__xpAborts++;this.transaction.abort()}return z;};}""")
  proof['returned']=t.evaluate("async()=>await km1105Drop()")
  t.wait_for_timeout(1000)
  proof['after']=read()
  proof['resume']=t.evaluate("!!state.resume1105")
  a=proof['after'];assert a['aborts']>0 and (a['disk']['resume'] or (a['disk']['interrupted'] and a['disk']['entry'])),a
  proof['safe']=bool(proof['returned'] is False and proof['resume'] and (a['local']['resume'] or (a['local']['interrupted'] and a['local']['entry'])))
  if candidate:
   assert proof['safe'],proof
   assert a['local']['xp']==prior['xp'] and a['disk']['xp']==prior['xp']
   assert a['local']['bossLife']==prior['bossLife']==a['disk']['bossLife']
   t.evaluate("()=>{IDBObjectStore.prototype.put=window.__xpOriginalPut;return true;}")
   # Hold a real native completion callback to verify duplicate input and ordinary save are blocked.
   pending=t.evaluate("""async()=>{const db=km328Db,orig=db.transaction;let release=null;
    db.transaction=function(...args){const tx=orig.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{window.__dropPromise=km1105Drop();db.transaction=orig;
     for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));
     if(!release)throw Error('no completion');
     const blocked={drop:await km1105Drop(),go:await km1105Go(),save:!!save(),resume:!!state.resume1105,guard:km390Entering};
     release();return blocked;
    }finally{db.transaction=orig;}
   }""")
   assert pending=={'drop':False,'go':False,'save':False,'resume':True,'guard':True},pending
   assert t.evaluate("async()=>await window.__dropPromise")
   proof['confirmed']=read()
   for i in range(2):
    t.reload(wait_until='domcontentloaded');boot()
    t.wait_for_function("!km328Writing",timeout=15000)
    q=read();proof['reload'+str(i)]=q
    assert not t.evaluate("!!state.resume1105||!!km388Run")
    for k in ['disk','local','memory']:
     assert q[k]['xp']==prior['xp'] and q[k]['level']==prior['level']
     assert q[k]['bossLife']==prior['bossLife']
     assert not q[k]['resume'] and not q[k]['interrupted'] and not q[k]['entry']
   proof['retry_passed']=True
  proof['passed']=proof['safe'] and (not candidate or proof.get('retry_passed')) and not errors
  t.screenshot(path=str(out/'drop.png'))
 except Exception as e:proof['exception']=str(e);proof['passed']=False
 finally:
  proof['errors']=errors
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
  print(json.dumps(proof,ensure_ascii=False),flush=True)
  c.close();b.close()
sys.exit(0 if proof.get('passed') else 1)
