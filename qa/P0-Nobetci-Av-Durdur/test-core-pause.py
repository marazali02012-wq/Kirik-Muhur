"""Real offline game, fresh profile, touch controls only; no game-state writes."""
import hashlib,sys,time,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,TimeoutError
src=Path(sys.argv[1]).resolve(); w=int(sys.argv[2]); out=Path(sys.argv[3]); out.mkdir(parents=True,exist_ok=True)
R={'source':hashlib.sha256(src.read_bytes()).hexdigest(),'width':w,'trace':[],'errors':[]}
READ="""()=>({m:state.missionIndex,p:state.questPhase,zone:state.zone,mode:state.mode,manual:km3156Manual(),running:kmP0QuestRunning(),hp:state.player.hp,button:$('trackBtn').innerText,x:Math.round(state.player.x),y:Math.round(state.player.y),lv:state.level,totalXp:KM29_CUM[state.level]+state.xp,gold:state.coins,xp:state.xp,mat:state.materials,sq:state.sq?.core||null,side:state.km3125Side,route:state.mapRoute?.id||null,receipt:state.questRewards.filter(x=>x==='side327-core').length,reward:km325RewardOpen ? window.__km325LastReward?.id : null,modal:!$('modal').classList.contains('hidden')})"""
with sync_playwright() as play:
 b=play.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':w,'height':568 if w==320 else 915},has_touch=True,is_mobile=True,offline=True)
 p=c.new_page();p.on('pageerror',lambda err:R['errors'].append(str(err)))
 def boot(fresh):
  p.goto(src.as_uri(),wait_until='load',timeout=160000)
  p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=45000)
  p.locator('#km3114Start').tap()
  if fresh:
   for _ in range(3):
    if p.locator('#km329Next').is_visible():p.locator('#km329Next').tap();p.wait_for_timeout(260)
  p.wait_for_function("state.mode==='game'",timeout=30000)
 def read():return p.evaluate(READ)
 def dump(): (out/'result.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
 try:
  boot(True)
  # Progress only via the same controls a player can use.
  R['before_unlock_panels']=[]
  opening=time.monotonic()
  last=None; last_action=0; changed=0
  while time.monotonic()-opening<210:
   d=read(); now=time.monotonic(); sig=(d['m'],d['p'],d['zone'],d['x']//30,d['y']//30,d['modal'],d['reward'])
   if sig!=last:
    if last is None or sig[:3]!=last[:3] or sig[-2:]!=last[-2:]:
     R.setdefault('unlock_trace',[]).append(d);dump();print('UNLOCK',d,flush=True)
    changed=now;last=sig
   if d['mode']=='dead' and p.locator('#respawn').is_visible():
    p.locator('#respawn').tap();last_action=now
   elif p.locator('#km325RewardOk').is_visible():
    R['before_unlock_panels'].append(d['reward']);p.locator('#km325RewardOk').tap()
   elif d['m']>=3 and not d['modal']:break
   elif not d['modal'] and now-changed>3 and now-last_action>3 and not p.evaluate('kmP0QuestRunning()') and p.locator('#trackBtn').is_visible() and any(t in p.locator('#trackBtn').inner_text() for t in ('BAŞLA','DEVAM')):
    p.locator('#trackBtn').tap();last_action=now
   p.wait_for_timeout(220)
  else: raise RuntimeError(('Third main quest did not complete',read()))
  assert p.evaluate("['mission-0','mission-1','mission-2'].every(id=>state.questRewards.filter(x=>x===id).length===1)")
  p.wait_for_function("!km325RewardOpen && state.missionIndex===3",timeout=10000)
  # A level-up receipt may already be queued after the second quest.
  R['settled_reward_panels']=[]
  for _ in range(16):
   if p.locator('#km325RewardOk').is_visible():
    R['settled_reward_panels'].append(read()['reward']);p.locator('#km325RewardOk').tap()
   p.wait_for_timeout(160)
  if p.locator('#trackBtn').is_visible() and p.evaluate('kmP0QuestRunning()'):p.locator('#trackBtn').tap(timeout=8000)
  R['start']=read(); assert not R['start']['sq'] and not R['start']['receipt']
  if p.locator('#km188More').is_visible():p.locator('#km188More').tap()
  p.locator('#km329Side').tap(timeout=8000)
  p.locator('[data-sq-route="core"]').wait_for(state='visible')
  p.screenshot(path=str(out/'accept.jpg'),quality=89)
  p.locator('[data-sq-route="core"]').tap()
  start=time.monotonic(); last=None; savedOne=False
  while time.monotonic()-start<240:
   d=read();sig=[d['zone'],d['side'],d['sq'],d['receipt'],d['reward']]
   if sig!=last:
    print(d,flush=True);R['trace'].append(d);dump();last=sig
   if d.get('sq') and d['sq'].get('n')==1 and not savedOne:
    p.screenshot(path=str(out/'combat.jpg'),quality=88)
    p.locator('#trackBtn').tap(timeout=8000)
    p.wait_for_function('km3156Manual()',timeout=8000)
    stopped=read();p.wait_for_timeout(4200);held=read()
    R['paused']=[stopped,held];dump()
    assert stopped['zone']==p.evaluate("km3140SideZone(KM327_SIDE.find(q=>q.id==='core'))") and stopped['sq']=={'st':'active','n':1},stopped
    assert (stopped['x'],stopped['y'],stopped['sq'])==(held['x'],held['y'],held['sq']),R['paused']
    assert held['manual'] and not held['running'] and held['receipt']==0,held
    p.screenshot(path=str(out/'paused.jpg'),quality=88)
    boot(False);opened=read();p.wait_for_timeout(3000);waiting=read()
    R['paused_reopened']=[opened,waiting];dump()
    assert opened['sq']==waiting['sq']=={'st':'active','n':1} and waiting['receipt']==0,(opened,waiting)
    assert opened['manual'] and waiting['manual'] and not waiting['running'],(opened,waiting)
    assert (opened['x'],opened['y'],opened['m'])==(waiting['x'],waiting['y'],waiting['m']),(opened,waiting)
    p.screenshot(path=str(out/'reopened.jpg'),quality=88)
    if waiting['side']=='core' and p.locator('#trackBtn').is_visible() and 'DEVAM' in waiting['button']:
     p.locator('#trackBtn').tap(timeout=8000); R['resume_control']='trackBtn'
    else:
     if p.locator('#km188More').is_visible(): p.locator('#km188More').tap()
     p.locator('#km329Side').tap(timeout=8000)
     p.locator('[data-sq-route="core"]').tap(timeout=8000);R['resume_control']='core route card'
    p.wait_for_function("!km3156Manual() && state.km3125Side==='core'",timeout=8000)
    R['resumed']=read();dump();savedOne=True
   if d['mode']=='dead' and p.locator('#respawn').is_visible():
    R.setdefault('respawns',[]).append(d);p.locator('#respawn').tap()
   if d['reward']=='side327-core':
    R['paid']=d;R['native_confirmed']=p.evaluate("kmP0RewardConfirmed.has('side327-core')");p.screenshot(path=str(out/'reward.jpg'),quality=89);break
   p.wait_for_timeout(260)
  assert R.get('paid') and R['paid']['sq']=={'st':'done','n':2} and R['paid']['receipt']==1,R['trace'][-4:]
  assert savedOne and any(x['sq']=={'st':'active','n':0} for x in R['trace'])
  for i in range(2):
   boot(False);d=read();R.setdefault('reopen',[]).append(d)
   assert d['receipt']==1 and d['sq']==R['paid']['sq'],d
  assert R.get('native_confirmed') is True
  assert R['paid']['m']==3 and R['paid']['zone']=='village', 'Side reward was delayed until the story restarted'
  assert any(x['sq']=={'st':'active','n':2} for x in R['trace'])
  delivers=next(x for x in reversed(R['trace']) if x['sq']=={'st':'active','n':2} and x['zone']=='village')
  assert R['paid']['totalXp']-delivers['totalXp']==110,(delivers,R['paid'])
  assert R['paid']['gold']-delivers['gold'] == 90 and R['paid']['mat']-delivers['mat']==3,(delivers,R['paid'])
  assert all(x['gold']==R['paid']['gold'] and x['xp']==R['paid']['xp'] and x['mat']==R['paid']['mat'] for x in R['reopen'])
  assert not R['errors']
  R['pass']=True
 finally:
  dump()
  b.close()

