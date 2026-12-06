"""Close/reopen an isolated Chromium process at exact points of the three-panel award."""
import argparse,hashlib,json,os,signal,subprocess,time
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
for k in ('html','fixture','out'):p.add_argument(k,type=Path)
p.add_argument('point',choices=('commit','main','between','level','mount','finished'))
p.add_argument('--abrupt',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
profile=(a.out/'profile').resolve();profile.mkdir(exist_ok=True)
src=json.loads(a.fixture.read_text()); key=src['key'];save=src['save']
assert key=='kirikMuhurQuestFlowV324Test' and hashlib.sha256(a.html.read_bytes()).hexdigest()==src['htmlSha256'] and hashlib.sha256(save.encode()).hexdigest()==src['saveSha256']
html=a.html.resolve().as_uri()
BASE="""()=>({coins:state.coins,lv:state.level,xp:state.xp,material:state.materials,n:state.missionIndex,mount:state.mountOpen,
  pet:state.petOpen,gearSeq:state.gearSeq,inventory:[...state.inv],receipt:[...state.questRewards],
  reveal:$('km335Reveal')?.dataset.title??null, reward:km325RewardOpen?window.__km325LastReward?.id:null,
  queue:km325RewardQueue.map(x=>x.id), shown:[...km325RewardShown]})"""
PAY=('coins','lv','xp','material','n','mount','pet','gearSeq','inventory','receipt')
def write(x):(a.out/'kanit.json').write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def launch(w,seed=False):
 # Use a new OS/browser process for every boot with the same isolated test profile.
 proc=subprocess.Popen(['/tmp/chromium','--headless','--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--remote-debugging-address=127.0.0.1','--remote-debugging-port=0','--user-data-dir='+str(profile),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
 path=profile/'DevToolsActivePort'
 end=time.monotonic()+12
 while time.monotonic()<end and proc.poll() is None:
  if path.exists():
   parts=path.read_text().splitlines()
   if len(parts)>=2:
    try:
     browser=w.chromium.connect_over_cdp('http://127.0.0.1:'+parts[0],timeout=1500);break
    except Exception:pass
  time.sleep(.04)
 else:
  if proc.poll() is None:os.killpg(proc.pid,signal.SIGKILL);proc.wait(timeout=5)
  raise AssertionError('Chromium test launch failed')
 ctx=browser.contexts[0];ctx.set_offline(True)
 if seed:ctx.add_init_script("try{const k="+json.dumps(key)+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(save)+");}catch(e){}")
 pg=ctx.pages[0]
 session=ctx.new_cdp_session(pg)
 session.send("Emulation.setDeviceMetricsOverride",{'width':393,'height':852,'deviceScaleFactor':1,'mobile':True})
 session.send("Emulation.setTouchEmulationEnabled",{'enabled':True,'maxTouchPoints':1})
 return proc,browser,pg
def stop(proc,browser,abrupt=False):
 try:
  if abrupt:os.killpg(proc.pid,signal.SIGKILL)
  else:browser.new_browser_cdp_session().send("Browser.close")
 except Exception:
  if proc.poll() is None:os.killpg(proc.pid,signal.SIGKILL)
 proc.wait(timeout=10)
 # Killed Chromium may leave its own test-only socket/lock, never remove unrelated browser locks.
 for name in ('DevToolsActivePort','SingletonLock','SingletonSocket','SingletonCookie'):
  f=profile/name
  if f.exists() or f.is_symlink():f.unlink()
with sync_playwright() as w:
 stages={};errors=[]
 proc,b,pg=launch(w,True)
 def errors_on(p):p.on('pageerror',lambda x:errors.append(str(x)))
 try:
  errors_on(pg);pg.goto(html);pg.locator('#km3114Start').click()
  pg.evaluate("""()=>{state.missionIndex=7;state.quest=7;state.level=9;state.xp=830;state.coins=2500;state.mountOpen=false;state.mount=false;state.tutMount=false;
  state.questRewards=state.questRewards.filter(id=>/^mission-[0-6]$/.test(id)||['side324-regions','side324-shadows','lv335-5'].includes(id));
  const n=KM326_NPCS.village.find(n=>n.id==='groom');enterZone('village',n.x,n.y);
  state.player.x=n.x;state.player.y=n.y;state.km3125Side=null;state.km3130Train=false;state.autoPath=false;state.autoBattle=false;state.manual156=true;
  state.questPhase='return';state.missionKills=1;baseStats();if(!save(false,null,true))throw Error('fixture write');
  }""")
  before=pg.evaluate(BASE);assert before['n']==7 and before['coins']==2500 and not before['mount'],before
  stages.update(before=before,point=a.point,close='SIGKILL browser process group' if a.abrupt else 'Browser.close cold restart')
  # Give only the pre-delivery fixture its own flush; after hand-in the commit cut has no wait.
  pg.wait_for_timeout(350)
  assert pg.evaluate('deliverMissionAtNPC()')
  if a.point not in ('commit',):
   pg.wait_for_function("()=>km325RewardOpen && window.__km325LastReward?.id==='mission-7'",timeout=3000)
  boundary=None
  if a.point=='between':
   boundary=pg.evaluate("()=>{ $('km325RewardOk').click();return ("+BASE+")();}")
   assert not boundary['reward'] and not boundary['reveal'] and 'lv335-10' in boundary['queue'],boundary
  elif a.point not in ('commit','main'):
   pg.locator('#km325RewardOk').click()
  if a.point in ('level','mount','finished'):
   pg.wait_for_function("()=>km325RewardOpen && window.__km325LastReward?.id==='lv335-10'",timeout=3000)
  if a.point in ('mount','finished'):
   pg.locator('#km325RewardOk').click()
   pg.wait_for_function("()=>$('km335Reveal')?.dataset.title==='Ay Işığı Geyiği'",timeout=3000)
  if a.point=='finished':
   pg.locator('#km335RevealOk').click()
   pg.wait_for_function("()=>!$('km335Reveal') && !km325RewardOpen",timeout=3000)
  mark=boundary or pg.evaluate(BASE);stages['atCut']=mark
  assert mark['n']==8 and mark['coins']==2894 and mark['lv']==10 and mark['mount'],mark
  assert mark['receipt'].count('mission-7')==mark['receipt'].count('lv335-10')==1 and mark['gearSeq']==before['gearSeq']+1,mark
  if not a.abrupt and a.point not in ('commit','between'):pg.screenshot(path=a.out/'closed-at.jpg',quality=83)
 finally:stop(proc,b,a.abrupt)
 write(stages)
 for i in range(2):
  proc,b,pg=launch(w)
  try:
   errors_on(pg);pg.goto(html);pg.locator('#km3114Start').click()
   x=pg.evaluate(BASE);stages.setdefault('coldBoots',[]).append(x)
   stages['pageErrors']=errors;write(stages)
   assert all(x[k]==mark[k] for k in PAY),(a.point,a.abrupt,x,mark)
   assert not x['reveal'] and not x['reward'] and not x['queue'],x
   assert not pg.evaluate('deliverMissionAtNPC()')
   if i==0 and not a.abrupt and a.point!='commit':pg.screenshot(path=a.out/'returned.jpg',quality=83)
  finally:stop(proc,b)
 assert not errors,errors
 stages['duplicateAttemptsRejected']=2;write(stages)
 print(a.point,a.abrupt,[s['coins'] for s in stages['coldBoots']],mark['reward'],mark['reveal'])
