"""Controlled XP terminal settlement with a forced native transaction abort.
No natural combat or physical process death is asserted."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
proof={};errors=[];candidate=len(sys.argv)>4 and sys.argv[4]=='candidate'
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
   const summary=v=>v?{xp:v.xp,level:v.level,bossLife:v.bossLife,questRewards:v.questRewards,interrupted:v.dungeonInterrupted,entry:v.entry1104}:null;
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
  # Controlled kill handler and terminal time; real XP prize formula is retained.
  t.evaluate("""()=>{state.paused=false;state.autoBattle=false;const e=state.enemies.find(x=>!x.dead);if(!e)throw Error('no enemy');km388Kill(e);state.player.hp=state.player.maxHp;}""")
  t.wait_for_function("!km328Writing",timeout=15000)
  proof['before']=read()
  assert proof['before']['disk']['interrupted']
  t.evaluate("""()=>{window.__xpAborts=0;const put=IDBObjectStore.prototype.put;window.__xpOriginalPut=put;IDBObjectStore.prototype.put=function(v,k){const z=put.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'&&!JSON.parse(v).dungeonInterrupted){window.__xpAborts++;this.transaction.abort()}return z;};state.autoBattle=false;state.paused=false;km388Run.left=Math.min(km388Run.left,1.2);}""")
  t.wait_for_function("km388Run&&km388Run.status!=='active'",timeout=30000)
  t.wait_for_timeout(1200)
  proof['after']=read()
  t.screenshot(path=str(out/'xp-terminal.png'))
  a=proof['after']
  assert a['run']['status']=='won',a
  assert a['run']['reward']['xp']>0,a
  assert a['aborts']>0,'Abort was not exercised'
  # An aborted final write must not expose an unconfirmed victory or clear the resume marker.
  assert a['disk']['interrupted'],a
  proof['safe']=bool(a['blocked'] and not t.locator('#km388Exit,#km3132Exit').first.is_visible())
  if candidate:
   assert proof['safe'],a
   assert a['run']['commit']=='failed',a
   assert a['local']['interrupted'] and a['local']['xp']==a['disk']['xp']
   assert a['local']['bossLife']['xp_dungeon']['wins']==a['disk']['bossLife']['xp_dungeon']['wins']
   assert not t.evaluate("km388Exit(true)")
   staged=t.evaluate("km388Run.kmP0BossRaw")
   assert isinstance(staged,str) and staged
   target=json.loads(staged)
   xp=a['run']['reward']['xp']
   assert a['run']['reward']['levels']==0
   assert target['xp']==a['disk']['xp']+xp
   assert target['bossLife']['xp_dungeon']['wins']==a['disk']['bossLife']['xp_dungeon']['wins']+1
   assert target['bossLife']['xp_dungeon']['used']==a['disk']['bossLife']['xp_dungeon']['used']
   t.evaluate("()=>{IDBObjectStore.prototype.put=window.__xpOriginalPut;return true;}")
   t.locator('#kmP0BossSaveRetry').tap()
   t.wait_for_function("km388Run?.kmP0BossCommit==='confirmed'",timeout=15000)
   assert t.evaluate("async()=>{const d=await km328ReadIdb();return d.ok&&d.raw===km388Run.kmP0BossRaw}")
   assert t.evaluate("km388Run.kmP0BossRaw")==staged
   assert not t.evaluate("km388Finish('won')")
   proof['confirmed']=read()
   t.screenshot(path=str(out/'xp-confirmed.png'))
   assert t.evaluate("km388Exit(true)")
   t.wait_for_function("!km328Writing",timeout=15000)
   for i in range(2):
    t.reload(wait_until='domcontentloaded');boot()
    t.wait_for_function("!km328Writing",timeout=15000)
    q=read();proof['reload'+str(i)]=q
    for k in ['disk','local','memory']:
     assert q[k]['xp']==target['xp'] and q[k]['level']==target['level'],q
     assert q[k]['bossLife']['xp_dungeon']['wins']==target['bossLife']['xp_dungeon']['wins'],q
     assert q[k]['bossLife']['xp_dungeon']['used']==target['bossLife']['xp_dungeon']['used'],q
    assert not q['disk']['interrupted'] and not q['disk']['entry'],q
   proof['retry_passed']=True
  proof['passed']=proof['safe'] and (not candidate or proof.get('retry_passed')) and not errors
 except Exception as e:proof['exception']=str(e);proof['passed']=False
 finally:
  proof['errors']=errors
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
  print(json.dumps(proof,ensure_ascii=False),flush=True)
  c.close();b.close()
sys.exit(0 if proof.get('passed') else 1)
