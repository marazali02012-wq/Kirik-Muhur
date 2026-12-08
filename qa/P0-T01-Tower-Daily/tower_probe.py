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
 t.evaluate("""async full=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:30,missionIndex:16,questRewards:Array.from({length:16},(_,i)=>'mission-'+i)});
 const day=km3101Day(Date.now());state.bossLife=Object.fromEntries(KM3105_TOWER.slice(0,15).map(x=>[x.id,{day,used:0,readyAt:0,lastAt:0,wins:1}]));state.fate146=null;
 while(full&&km332Count()<km200Cap())state.inv.push(km332Make('boots',1,2));
 baseStats();if(!await km390Checkpoint())throw Error('fixture');}""",w==412)
 def panel(t):
  t.evaluate("()=>km3106Menu('tower')")
  t.locator('#km3159Claim').wait_for()
 def read(t):
  return t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));const snap=w=>({total:w.fate146?.craft?.dailyTotal||0,day:w.fate146?.craft?.dailyDay??-1,seq:w.gearSeq,inv:w.inv.length,mail:(w.mail200||[]).length,gear:Object.keys(w.gear||{}).length});return {native:snap(n),cache:snap(lc),ram:snap(state),defs:!!itemdefs['g'+(window.testRewardSeq||state.gearSeq)],text:$('km3159Daily').innerText,disabled:$('km3159Claim').disabled,abort:window.towerAborts||0};}""")
 panel(t);a=read(t)
 assert a['native']==a['cache']==a['ram'] and not a['disabled'] and '2 kader özü' in a['text'],a
 t.locator('#km3159Claim').scroll_into_view_if_needed()
 t.screenshot(path=str(out/'before.png'))
 t.evaluate("""()=>{window.testRewardSeq=km238FusionSeq(state);window.towerAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreTowerPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
  if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).fate146?.craft?.dailyTotal>0){window.towerAborts++;this.transaction.abort();}return r;};}""")
 t.locator('#km3159Claim').tap()
 t.wait_for_function("window.towerAborts>0&&!km328Writing&&!km390Entering")
 z=read(t);t.screenshot(path=str(out/'abort.png'))
 ok=z['native']==z['cache']==z['ram']==a['native'] and not z['disabled'] and not z['defs'] and not errors
 d=dict(width=w,passed=ok,before=a,abort=z,errors=errors)
 if ok:
  t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreTowerPut;}")
  t.locator('#km3159Claim').tap()
  t.wait_for_function("!km390Entering&&!km328Writing&&$('km3159Claim').disabled")
  g=read(t);x=g['native'];old=a['native']
  assert x==g['cache']==g['ram'] and x['total']==old['total']+2 and x['gear']==old['gear']+1 and x['seq']>old['seq'] and g['defs'],g
  assert x['inv']==old['inv']+(w==360) and x['mail']==old['mail']+(w==412),g
  assert t.evaluate("async()=>await km3159Claim()") is False
  assert t.evaluate("async()=>await km3159Claim(Date.now()-86400000)") is False
  t.screenshot(path=str(out/'accepted.png'))
  assert t.locator('#km3106Close').is_visible()
  t.locator('#km3114HubBack').tap()
  assert not t.locator('#km3159Claim').count()
  t.close();t=boot();panel(t);re=read(t)
  assert re['native']==re['cache']==re['ram'] and re['native']['total']==x['total'] and re['native']['day']==x['day'] and re['disabled'] and not errors,re
  # Loading can grant old first-time stock rewards; verify this exact tower item separately.
  reopened_item=t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw);return Object.keys(n.gear).map(id=>[id,n.gear[id].slot,(n.inv||[]).filter(q=>q===id).length,(n.mail200||[]).filter(q=>q===id).length]);}""")
  match=[i for i in reopened_item if i[0]=='g'+str(x['seq'])]
  assert len(match)==1 and match[0][2:]==[int(w==360),int(w==412)],match
  d['reopened_item']=match[0]
  d.update(confirmed=g,reopened=re,back=True)
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close();sys.exit(not ok)
