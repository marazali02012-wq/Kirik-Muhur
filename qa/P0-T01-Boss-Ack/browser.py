"""Actual admission and boss kill handler; controlled eligible fixture and native abort.
No mocked loot, no natural combat or hardware-crash claim."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
errors=[];proof={}
with sync_playwright() as w:
 b=w.chromium.launch(args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
 page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 # Observe native writes without changing their ordering, return value or completion.
 page.add_init_script("""(()=>{
  window.__bossWriteTrace=[];
  const put=IDBObjectStore.prototype.put;
  IDBObjectStore.prototype.put=function(v,k){
   const result=put.apply(this,arguments);
   try{if(typeof v==='string'){const x=JSON.parse(v);
    if(Array.isArray(x.questRewards)&&Array.isArray(x.inv)){
     const trace={coins:x.coins,materials:x.materials,inv:x.inv,questRewards:x.questRewards,level:x.level,stack:new Error().stack};
     this.transaction.addEventListener('complete',()=>{if(window.__bossWriteTrace.length<100)window.__bossWriteTrace.push(trace)},{once:true});
    }
   }}catch(e){}
   return result;
  };
 })()""")
 def checkpoint(name):
  proof[name]=page.evaluate("""async()=>{
   const r=await km328ReadIdb();
   const summary=x=>x?{coins:x.coins,materials:x.materials,inv:x.inv,level:x.level,questRewards:x.questRewards,wins:x.bossLife?.seal_trial?.wins||0,interrupted:x.dungeonInterrupted}:null;
   let local=null;try{local=JSON.parse(localStorage.getItem(SAVE_V32))}catch(e){}
   return {disk:summary(r.ok&&r.raw?JSON.parse(r.raw):null),local:summary(local),memory:summary(state),mode:state.mode,writing:km328Writing,trace:window.__bossWriteTrace.slice()};
  }""")
 def boot():
  page.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  page.locator('#km3114Start').tap()
  for _ in range(4):
   page.wait_for_timeout(300)
   if page.locator('#km329Next').is_visible():page.locator('#km329Next').tap()
  page.wait_for_function("state.mode==='game'",timeout=30000)
 def read_disk():
  return page.evaluate("""async()=>{const r=await km328ReadIdb();if(!r.ok||!r.raw)throw Error('native read failed');const v=JSON.parse(r.raw);return {coins:v.coins,materials:v.materials,inv:v.inv,mail:v.mail200,wins:v.bossLife.seal_trial?.wins||0,interrupted:v.dungeonInterrupted};}""")
 try:
  page.goto(html.resolve().as_uri());boot()
  page.evaluate("""()=>{closeModal();stopMissionMovement();state.level=30;state.xp=0;state.coins=2500;state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=false;baseStats();state.player.hp=state.player.maxHp;const x=km3103Wallet(state);x.tickets=6;state.bossWallet=x;if(!save(false,null,true))throw Error('fixture save');}""")
  page.wait_for_function("!km328Writing&&km3180Idb",timeout=15000)
  assert page.evaluate("km388Start(KM388_DUNGEON)")
  page.wait_for_function("km388Run?.status==='active'&&state.enemies.length>0")
  proof['before']=read_disk();assert proof['before']['interrupted']
  proof['abort']=page.evaluate("""()=>{const put=IDBObjectStore.prototype.put;let aborts=0;IDBObjectStore.prototype.put=function(v,k){const z=put.call(this,v,k);if(k===SAVE_V32&&typeof v==='string'&&!JSON.parse(v).dungeonInterrupted){aborts++;this.transaction.abort()}return z;};try{for(const e of state.enemies.slice())if(!e.dead)km388Kill(e);}finally{IDBObjectStore.prototype.put=put;}return aborts;}""")
  page.wait_for_function("km388Run?.kmP0BossCommit==='failed'",timeout=15000)
  page.locator('#kmP0BossSaveRetry').wait_for(state='visible',timeout=15000)
  proof['failed']=read_disk();assert proof['failed']==proof['before']
  proof['staged']=page.evaluate("""()=>{const r=km388Run;return {coins:r.snapshot.coins,materials:r.snapshot.materials,wins:r.snapshot.bossLife.seal_trial.wins,item:r.reward.item,gold:r.reward.gold,dust:r.reward.dust,exit:km388Exit(true),again:km388Finish('won')};}""")
  assert proof['abort']==1 and not proof['staged']['exit'] and not proof['staged']['again']
  page.screenshot(path=str(out/'failed.png'))
  page.locator('#kmP0BossSaveRetry').tap()
  page.wait_for_function("km388Run?.kmP0BossCommit==='confirmed'",timeout=15000)
  page.locator('#km388Exit').wait_for(state='visible',timeout=15000)
  proof['saved']=read_disk();x=proof['staged'];y=proof['saved'];prior=proof['before']
  assert y['coins']==x['coins']==prior['coins']+x['gold']
  assert y['materials']==x['materials']==prior['materials']+x['dust']
  assert y['wins']==x['wins']==prior['wins']+1 and not y['interrupted']
  if x['item']:assert (y['inv']+y['mail']).count(x['item'])==1
  page.screenshot(path=str(out/'confirmed.png'))
  checkpoint('before_exit')
  page.locator('#km388Exit').tap()
  checkpoint('after_exit')
  # The controlled level jump from 1 to 30 intentionally leaves three eligible receipts.
  page.wait_for_function("['lv335-5','lv335-10','lv335-15'].every(id=>state.questRewards.includes(id))&&!km328Writing",timeout=15000)
  checkpoint('before_reload')
  page.reload(wait_until='domcontentloaded')
  page.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  checkpoint('reload_before_start')
  boot()
  checkpoint('reload_after_start')
  proof['reopened']=page.evaluate("""()=>({coins:state.coins,materials:state.materials,inv:state.inv,mail:km200Mail(),wins:state.bossLife.seal_trial?.wins||0})""")
  # Separate exact observed level rewards from the boss reward; reject any extra changes.
  baseline=proof['before_exit']['disk'];settled=proof['before_reload']['disk']
  ids=['lv335-5','lv335-10','lv335-15']
  assert baseline['questRewards']==[],baseline
  assert settled['questRewards']==ids,settled
  assert settled['coins']==y['coins']+950 and settled['materials']==y['materials']+24
  assert settled['inv']==y['inv']+['g2','g3'] and settled['wins']==y['wins']
  assert settled['interrupted']==False
  assert proof['reopened']=={'coins':settled['coins'],'materials':settled['materials'],'inv':settled['inv'],'mail':y['mail'],'wins':settled['wins']}
  for stage in ['reload_before_start','reload_after_start']:
   assert proof[stage]['disk']==settled,stage
  # A second reload must not award the same levels or boss twice.
  page.reload(wait_until='domcontentloaded')
  page.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  boot()
  page.wait_for_function("!km328Writing",timeout=15000)
  checkpoint('second_reload')
  assert proof['second_reload']['disk']==settled
  assert proof['second_reload']['memory']['questRewards']==ids
  assert proof['second_reload']['memory']['coins']==settled['coins']
  assert proof['second_reload']['memory']['materials']==settled['materials']
  assert proof['second_reload']['memory']['inv']==settled['inv']
  assert not errors,errors
  proof['passed']=True
 except Exception as e:proof['exception']=str(e);proof['passed']=False
 finally:
  proof['errors']=errors;(out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));print(json.dumps(proof,ensure_ascii=False),flush=True)
  c.close();b.close()
sys.exit(0 if proof.get('passed') else 1)
