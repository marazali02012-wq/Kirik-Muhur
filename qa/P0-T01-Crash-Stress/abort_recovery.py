"""Real XP checkpoint recovery after terminal native abort and renderer crash.
Controlled combat fixture; not Android process death or power-loss certification."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright, Error
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
proof={};errors=[]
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
  assert proof['safe'] and a['run']['commit']=='failed',a
  assert a['disk']['entry']['fought']==1 and a['disk']['entry']['live'],a
  prior=a['disk'];id='xp_dungeon'
  assert a['local']['xp']==prior['xp'] and a['local']['bossLife']==prior['bossLife']
  # Crash before retry: do not restore put, do not perform a normal page unload/save.
  crashed=[];t.on('crash',lambda _:crashed.append(True))
  # Use bounded navigation; the raw Page.crash CDP request can never reply.
  try:
   with t.expect_event('crash',timeout=8000):
    try:t.goto('chrome://crash',wait_until='commit',timeout=5000)
    except Error:pass
  except Error:
   if not crashed:raise
  assert crashed,'No renderer crash event'
  proof['renderer_crashed']=True
  t.close();t=c.new_page();t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto(html.resolve().as_uri(),wait_until='domcontentloaded');boot()
  t.wait_for_function("!!state.resume1105",timeout=15000)
  proof['recovered']=read()
  q=proof['recovered']
  assert q['memory']['xp']==prior['xp'] and q['memory']['level']==prior['level']
  assert q['memory']['bossLife'][id]['used']==prior['bossLife'][id]['used']
  assert q['memory']['bossLife'][id]['wins']==prior['bossLife'][id]['wins']
  assert t.evaluate("async()=>!!(await km1105Go())")
  t.wait_for_function("km388Run&&km388Run.status==='active'",timeout=15000)
  t.evaluate("()=>{state.autoBattle=false;state.paused=false;state.player.hp=state.player.maxHp;km388Run.left=Math.min(km388Run.left,1.2)}")
  t.wait_for_function("km388Run?.status==='won'&&km388Run?.kmP0BossCommit==='confirmed'",timeout=30000)
  proof['confirmed']=read();rw=proof['confirmed']['run']['reward'];disk=proof['confirmed']['disk']
  assert rw['xp']>0 and rw['levels']==0
  assert disk['xp']==prior['xp']+rw['xp'] and disk['level']==prior['level']
  assert disk['bossLife'][id]['wins']==prior['bossLife'][id]['wins']+1
  assert disk['bossLife'][id]['used']==prior['bossLife'][id]['used']
  assert not disk['interrupted'] and not disk['entry']
  t.screenshot(path=str(out/'recovered-confirmed.png'))
  for i in range(2):
   t.reload(wait_until='domcontentloaded');boot()
   t.wait_for_function("!km328Writing",timeout=15000)
   q=read();proof['reload'+str(i)]=q
   for k in ['disk','local','memory']:
    assert q[k]['xp']==disk['xp'] and q[k]['level']==disk['level'],q
    assert q[k]['bossLife'][id]==disk['bossLife'][id],q
   assert not q['disk']['interrupted'] and not q['disk']['entry']
   assert not t.evaluate("!!state.resume1105||!!km388Run")
  proof['passed']=not errors
 except Exception as e:proof['exception']=str(e);proof['passed']=False
 finally:
  proof['errors']=errors
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
  print(json.dumps(proof,ensure_ascii=False),flush=True)
  c.close();b.close()
sys.exit(0 if proof.get('passed') else 1)
