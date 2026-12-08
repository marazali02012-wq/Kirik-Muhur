"""Real offline game, fresh profile, touch controls only; no game-state writes."""
import hashlib,sys,time,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,TimeoutError
src=Path(sys.argv[1]).resolve(); w=int(sys.argv[2]); out=Path(sys.argv[3]); out.mkdir(parents=True,exist_ok=True)
R={'source':hashlib.sha256(src.read_bytes()).hexdigest(),'width':w,'trace':[],'errors':[]}
READ="""()=>({m:state.missionIndex,p:state.questPhase,zone:state.zone,mode:state.mode,x:Math.round(state.player.x),y:Math.round(state.player.y),lv:state.level,totalXp:KM29_CUM[state.level]+state.xp,gold:state.coins,xp:state.xp,mat:state.materials,sq:state.sq?.villageSupply||null,side:state.km3125Side,route:state.mapRoute?.id||null,lampSq:state.sq?.lamp||null,lampStatus:km327Status(KM327_SIDE.find(q=>q.id==='lamp')),lampReceipt:state.questRewards.filter(x=>x==='side327-lamp').length,receipt:state.questRewards.filter(x=>x==='side327-villageSupply').length,reward:km325RewardOpen ? window.__km325LastReward?.id : null,modal:!$('modal').classList.contains('hidden')})"""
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
  p.locator('[data-sq-route="villageSupply"]').wait_for(state='visible')
  assert p.locator('[data-sq-route="lamp"]').count()==1 and read()['lampStatus']=='available'
  p.screenshot(path=str(out/'accept.jpg'),quality=89)
  p.locator('[data-sq-route="villageSupply"]').tap()
  start=time.monotonic(); last=None; savedOne=False
  while time.monotonic()-start<240:
   d=read();sig=[d['zone'],d['side'],d['sq'],d['receipt'],d['reward']]
   if sig!=last:
    print(d,flush=True);R['trace'].append(d);dump();last=sig
   if d.get('sq') and d['sq'].get('n')==1 and not savedOne:
    p.screenshot(path=str(out/'collect.jpg'),quality=89);savedOne=True
   if d['mode']=='dead' and p.locator('#respawn').is_visible():
    R.setdefault('respawns',[]).append(d);p.locator('#respawn').tap()
   if d['reward']=='side327-villageSupply':
    R['paid']=d;R['native_confirmed']=p.evaluate("kmP0RewardConfirmed.has('side327-villageSupply')");p.screenshot(path=str(out/'reward.jpg'),quality=89);break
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
  assert R['paid']['totalXp']-delivers['totalXp']==120,(delivers,R['paid'])
  assert R['paid']['gold']-delivers['gold'] == 70 and R['paid']['mat']-delivers['mat']==2,(delivers,R['paid'])
  assert all(x['gold']==R['paid']['gold'] and x['xp']==R['paid']['xp'] and x['mat']==R['paid']['mat'] for x in R['reopen'])
  assert all(x['lampStatus']=='available' and not x['lampReceipt'] for x in [R['paid'],*R['reopen']])
  # Continue in the same player profile, after both real reopens.
  if p.locator('#trackBtn').is_visible() and p.evaluate('kmP0QuestRunning()'):
   p.locator('#trackBtn').tap(timeout=8000)
  R['lamp_start']=read()
  assert R['lamp_start']['lampStatus']=='available' and not R['lamp_start']['lampSq']
  if p.locator('#km188More').is_visible():p.locator('#km188More').tap()
  p.locator('#km329Side').tap(timeout=8000)
  p.locator('[data-sq-route="lamp"]').tap(timeout=8000)
  R['lamp_trace']=[]
  last=None; start=time.monotonic()
  while time.monotonic()-start<170:
   d=read(); sig=(d['zone'],d['side'],d['lampStatus'],d['lampSq'],d['reward'])
   if sig!=last:
    last=sig; R['lamp_trace'].append(d); dump(); print('LAMP',d,flush=True)
   assert d['sq']=={'st':'done','n':2} and d['receipt']==1,d
   if d['reward']=='side327-lamp':
    R['lamp_paid']=d;R['lamp_confirmed']=p.evaluate("kmP0RewardConfirmed.has('side327-lamp')")
    p.screenshot(path=str(out/'lamp-reward.jpg'),quality=89);break
   p.wait_for_timeout(210)
  else:raise RuntimeError(('No Fener Yağı reward',read()))
  lp=R['lamp_paid']
  assert lp['lampSq']=={'st':'done','n':2} and lp['lampReceipt']==1 and lp['m']==3 and lp['zone']=='village' and R['lamp_confirmed']
  assert [lp[x]-R['lamp_start'][x] for x in ('gold','totalXp','mat')]==[50,60,1]
  assert lp['gold']==546
  for n,pt in enumerate(((300,700),(1150,800)),1):
   for trace,sq in ((R['trace'],'sq'),(R['lamp_trace'],'lampSq')):
    row=next(x for x in trace if x[sq]=={'st':'active','n':n})
    assert (row['x']-pt[0])**2+(row['y']-pt[1])**2<=65**2,row
  for i in range(2):
   boot(False);d=read();R.setdefault('lamp_reopen',[]).append(d);dump()
   assert all(d[k]==lp[k] for k in ('sq','lampSq','receipt','lampReceipt','gold','totalXp','mat')),d
   assert d['reward'] is None,d
  assert not R['errors']
  R['pass']=True
 finally:
  dump()
  b.close()


