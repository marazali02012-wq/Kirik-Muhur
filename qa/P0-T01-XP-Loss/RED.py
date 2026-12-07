"""Controlled XP defeat/arena timeout handler with native abort; no natural combat claim."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
outcome=sys.argv[4];assert outcome in ('lost','timeout')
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
  assert t.evaluate("async kind=>!!(await km388Start(kind==='timeout'?KM3132_XPA:KM3132_XPD))",outcome)
  t.wait_for_function("km388Run?.status==='active'&&state.enemies.length>0")
  # Actual first-hit and periodic native checkpoint; no XP award is mocked.
  t.evaluate("""()=>{state.autoBattle=false;state.paused=false;const e=state.enemies.find(x=>!x.dead);e.hp=Math.max(1,e.hp-1);km1104Mark();}""")
  t.wait_for_function("km388Run?.km1104===true",timeout=15000)
  t.evaluate("km1105Write()")
  t.wait_for_function("!km328Writing",timeout=15000)
  proof['before']=read()
  assert proof['before']['disk']['interrupted'] and proof['before']['disk']['entry']['fought']==1
  assert proof['before']['disk']['entry']['live']
  t.evaluate("""()=>{window.__xpAborts=0;const put=IDBObjectStore.prototype.put;window.__xpOriginalPut=put;IDBObjectStore.prototype.put=function(v,k){const z=put.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'){const x=JSON.parse(v);if(!x.dungeonInterrupted||!x.entry1104){window.__xpAborts++;this.transaction.abort()}}return z;};}""")
  # Invoke real terminal handler with controlled outcome, not a natural defeat simulation.
  assert t.evaluate("status=>km388Finish(status)",outcome)
  t.wait_for_timeout(1000)
  proof['after']=read()
  t.screenshot(path=str(out/'terminal.png'))
  a=proof['after'];prior=proof['before']['disk']
  assert a['run']['status']==outcome,a
  assert a['run']['reward'] is None,a
  assert a['aborts']>0,'Terminal abort not exercised'
  assert a['disk']['entry'] and a['disk']['interrupted'],a
  assert a['disk']['xp']==prior['xp'] and a['disk']['level']==prior['level']
  assert a['disk']['bossLife']==prior['bossLife']
  proof['safe']=bool(a['blocked'] and a['local']['entry'] and a['local']['interrupted'] and not t.locator('#km388Exit,#km3132Exit').first.is_visible())
  if candidate:
   assert proof['safe'] and a['run']['commit']=='failed',a
   assert a['local']['bossLife']==a['disk']['bossLife']
   assert not t.evaluate("km388Exit(true)")
   staged=t.evaluate("km388Run.kmP0BossRaw")
   target=json.loads(staged)
   assert target['xp']==prior['xp'] and target['level']==prior['level']
   assert target['bossLife']==prior['bossLife']
   assert not target['entry1104'] and not target['dungeonInterrupted']
   t.evaluate("()=>{IDBObjectStore.prototype.put=window.__xpOriginalPut;return true;}")
   t.locator('#kmP0BossSaveRetry').tap()
   t.wait_for_function("km388Run?.kmP0BossCommit==='confirmed'",timeout=15000)
   assert t.evaluate("async()=>{const d=await km328ReadIdb();return d.ok&&d.raw===km388Run.kmP0BossRaw}")
   assert t.evaluate("km388Run.kmP0BossRaw")==staged
   assert not t.evaluate("km388Finish('won')")
   proof['confirmed']=read()
   t.screenshot(path=str(out/'confirmed.png'))
   # Reload BEFORE clicking exit; terminal result must not offer the old battle again.
   for i in range(2):
    t.reload(wait_until='domcontentloaded');boot()
    t.wait_for_function("!km328Writing",timeout=15000)
    q=read();proof['reload'+str(i)]=q
    for k in ['disk','local','memory']:
     assert q[k]['xp']==target['xp'] and q[k]['level']==target['level'],q
     assert q[k]['bossLife']==target['bossLife'],q
    assert not q['disk']['interrupted'] and not q['disk']['entry'],q
    assert not t.evaluate("!!state.resume1105||!!km388Run"),q
   proof['retry_passed']=True
  proof['passed']=proof['safe'] and (not candidate or proof.get('retry_passed')) and not errors
 except Exception as e:proof['exception']=str(e);proof['passed']=False
 finally:
  proof['errors']=errors
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
  print(json.dumps(proof,ensure_ascii=False),flush=True)
  c.close();b.close()
sys.exit(0 if proof.get('passed') else 1)
