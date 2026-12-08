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
 t=boot()
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:40,missionIndex:16,questRewards:Array.from({length:16},(_,i)=>'mission-'+i),coins:1000,materials:100});
 for(const k of ['helm','boots']){const id=km332Make(k,1,3);state.inv.push(id);state.equipment[k]=id;state.slotEn[k]=3;}
 baseStats();if(km3142Value(KM3142_GOALS[0])!==2||!await km390Checkpoint())throw Error('fixture');}""")
 def panel(t):
  t.evaluate("()=>{state.paused=true;$('modal').classList.remove('hidden');km3142GoalScreen()}")
  t.locator('[data-goal=gear3]').wait_for()
 def read(t):
  return t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));const snap=w=>({gold:w.coins,dust:w.materials,receipt:w.questRewards.filter(q=>q==='goal3142-gear3').length});const b=document.querySelector('[data-goal=gear3]');return {native:snap(n),cache:snap(lc),ram:snap(state),text:b.textContent,disabled:b.disabled,abort:window.growthAborts||0};}""")
 # Normalize one-time startup grants before measuring the exact milestone payout.
 t.close();t=boot()
 t.wait_for_function("state.classId&&document.querySelector('#app').dataset.kmScreen==='world'&&!km390Entering")
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true});if(!await km390Checkpoint())throw Error('reopen fixture');}""")
 panel(t);a=read(t)
 assert t.evaluate("km3134Can()&&!km395Suspended()&&!km325RewardOpen&&kmCanWriteSave()")
 assert a['native']==a['cache']==a['ram'] and a['text']=='Ödülü al' and not a['disabled'],a
 assert t.locator('[data-goal=gear10]').inner_text()=='Demirciye git'
 t.screenshot(path=str(out/'before.png'))
 t.evaluate("""()=>{window.growthAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreGrowthPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
  if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).questRewards.includes('goal3142-gear3')){window.growthAborts++;this.transaction.abort();}return r;};}""")
 t.locator('[data-goal=gear3]').tap()
 t.wait_for_function("window.growthAborts>0&&!km328Writing&&!km390Entering")
 z=read(t);t.screenshot(path=str(out/'abort.png'))
 ok=z['native']==z['cache']==z['ram']==a['native'] and z['text']=='Ödülü al' and not z['disabled'] and not errors
 d=dict(width=w,passed=ok,before=a,abort=z,errors=errors)
 if ok:
  t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreGrowthPut;}")
  t.locator('[data-goal=gear3]').tap()
  t.wait_for_function("!km390Entering&&!km328Writing&&document.querySelector('[data-goal=gear3]').disabled")
  g=read(t);x=g['native'];old=a['native']
  assert x==g['cache']==g['ram']==dict(gold=old['gold']+90,dust=old['dust']+8,receipt=1) and g['text']=='Ödül alındı',g
  assert t.evaluate("async()=>await km3142Claim('gear3')") is False
  assert t.evaluate("async()=>await km3142Claim('gear10')") is False
  t.screenshot(path=str(out/'accepted.png'))
  t.locator('#km3142Back').tap();assert not t.locator('[data-goal=gear3]').count()
  t.close();t=boot();panel(t);re=read(t)
  assert re['native']==re['cache']==re['ram']==x and re['disabled'] and not errors,re
  d.update(confirmed=g,reopened=re,back=True)
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close();sys.exit(not ok)
