"""Real browser, natural story; controlled 6s delivery delay of the native receipt callback (not physical disk delay)."""
import hashlib,sys,time,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,TimeoutError
src=Path(sys.argv[1]).resolve(); w=int(sys.argv[2]); out=Path(sys.argv[3]); out.mkdir(parents=True,exist_ok=True)
R={'source':hashlib.sha256(src.read_bytes()).hexdigest(),'width':w,'trace':[],'errors':[]}
assert R['source']=='ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f'
READ="""()=>({m:state.missionIndex,p:state.questPhase,zone:state.zone,mode:state.mode,x:Math.round(state.player.x),y:Math.round(state.player.y),lv:state.level,totalXp:KM29_CUM[state.level]+state.xp,gold:state.coins,xp:state.xp,mat:state.materials,sq:state.sq?.moss||null,side:state.km3125Side,route:state.mapRoute?.id||null,lampSq:state.sq?.forestHerbs||null,lampStatus:km327Status(KM327_SIDE.find(q=>q.id==='forestHerbs')),lampReceipt:state.questRewards.filter(x=>x==='side327-forestHerbs').length,receipt:state.questRewards.filter(x=>x==='side327-moss').length,reward:km325RewardOpen ? window.__km325LastReward?.id : null,track:($('trackBtn')?.textContent||'').trim(),training:!!state.km3130Train,trainButton:($('km3139Train')?.textContent||'').trim(),modalTitle:($('modalBody')?.querySelector('h1,h2')?.textContent||'').trim(),modal:!$('modal').classList.contains('hidden')})"""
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
  while time.monotonic()-opening<560:
   d=read(); now=time.monotonic(); sig=(d['m'],d['p'],d['zone'],d['x']//30,d['y']//30,d['track'],d['training'],d['trainButton'],d['modal'],d['reward'])
   if sig!=last:
    if last is None or sig[:3]!=last[:3] or sig[-5:]!=last[-5:]:
     R.setdefault('unlock_trace',[]).append(d);dump();print('UNLOCK',d,flush=True)
    changed=now;last=sig
   if d['mode']=='dead' and p.locator('#respawn').is_visible():
    p.locator('#respawn').tap();last_action=now
   elif p.locator('#km325RewardOk').is_visible():
    R['before_unlock_panels'].append(d['reward']);p.locator('#km325RewardOk').tap()
   elif d['m']>=5 and not d['modal']:break
   elif d['modal'] and d['trainButton']=='GELİŞİM AVI BAŞLAT' and now-last_action>2:
    R.setdefault('gate_actions',[]).append({'m':d['m'],'lv':d['lv'],'action':d['trainButton']});dump()
    p.locator('#km3139Train').tap();last_action=now
   elif not d['modal'] and now-changed>3 and now-last_action>3 and not d['training'] and not p.evaluate('kmP0QuestRunning()') and p.locator('#trackBtn').is_visible() and any(t in d['track'] for t in ('BAŞLA','DEVAM','GELİŞİM')):
    R.setdefault('gate_actions',[]).append({'m':d['m'],'lv':d['lv'],'action':d['track']});dump()
    p.locator('#trackBtn').tap();last_action=now
   p.wait_for_timeout(220)
  else:
   p.screenshot(path=str(out/'unlock-stuck.jpg'),quality=85)
   raise RuntimeError(('Fifth main quest did not complete',read()))
  assert p.evaluate("['mission-0','mission-1','mission-2','mission-3','mission-4'].every(id=>state.questRewards.filter(x=>x===id).length===1)")
  p.wait_for_function("!km325RewardOpen && state.missionIndex===5",timeout=10000)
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
  p.locator('[data-sq-route="moss"]').wait_for(state='visible')
  assert p.locator('[data-sq-route="forestHerbs"]').count()==1 and read()['lampStatus']=='available'
  p.screenshot(path=str(out/'accept.jpg'),quality=89)
  # Delay delivery to the game's receipt-confirmation handler only, after native completion.
  # No game state, clock, or reward writes are injected.
  p.evaluate("""()=>{const original=kmP0ConfirmRewardReceipts;const test=window.__delayQA={first:null,delivered:null,early:false,callbacks:0};
    kmP0ConfirmRewardReceipts=function(raw){
      let ids=[];try{ids=JSON.parse(raw).questRewards||[]}catch(e){}
      if(!ids.includes('side327-moss')||test.delivered!==null)return original(raw);
      test.callbacks++;
      if(test.first===null){test.first=performance.now();setTimeout(()=>{test.delivered=performance.now();original(raw)},6000);}
      if(kmP0RewardConfirmed.has('side327-moss'))test.early=true;
    };
  }""")
  # Observe actual collection tick coordinates; polling can see the next movement frame.
  p.evaluate("""()=>{const original=km327Tick;window.__mossTickQA=[];
    km327Tick=function(...args){
      const before=state.sq?.moss?.n??0;
      const {x,y}=state.player,zone=state.zone,tracking=state.km3125Side;
      const result=original.apply(this,args);
      const after=state.sq?.moss?.n??0;
      if(after>before)window.__mossTickQA.push({before,after,x,y,zone,tracking});
      return result;
    };
  }""")
  p.locator('[data-sq-route="moss"]').tap()
  start=time.monotonic(); last=None; savedOne=False
  while time.monotonic()-start<240:
   d=read();sig=[d['zone'],d['side'],d['sq'],d['receipt'],d['reward']]
   if sig!=last:
    print(d,flush=True);R['trace'].append(d);dump();last=sig
   if d.get('sq') and d['sq'].get('n')==1 and not savedOne:
    p.screenshot(path=str(out/'collect.jpg'),quality=89);savedOne=True
   if d['mode']=='dead' and p.locator('#respawn').is_visible():
    R.setdefault('respawns',[]).append(d);p.locator('#respawn').tap()
   delay=p.evaluate("window.__delayQA")
   if delay['first'] is not None and delay['delivered'] is None:
    assert d['reward']!='side327-moss' and not p.evaluate("kmP0RewardConfirmed.has('side327-moss')"),'early success'
    R['pending_observed']=True
    if not R.get('pending_screen'):
     p.screenshot(path=str(out/'pending.jpg'),quality=85);R['pending_screen']=True
   if delay['delivered'] is not None and d['reward']!='side327-moss':
    if p.locator('#km325RewardOk').is_visible():p.locator('#km325RewardOk').tap()
    elif not d['modal'] and p.evaluate('kmP0QuestRunning()') and p.locator('#trackBtn').is_visible():p.locator('#trackBtn').tap()
   if d['reward']=='side327-moss':
    R['delay']=delay;R['reward_text']=p.locator('#km325RewardGrid').inner_text()
    R['paid']=d;R['native_confirmed']=p.evaluate("kmP0RewardConfirmed.has('side327-moss')");p.screenshot(path=str(out/'reward.jpg'),quality=89);break
   p.wait_for_timeout(260)
  assert R.get('paid') and R['paid']['sq']=={'st':'done','n':3} and R['paid']['receipt']==1,R['trace'][-4:]
  assert savedOne and any(x['sq']=={'st':'active','n':0} for x in R['trace'])
  R['collection_ticks']=p.evaluate("window.__mossTickQA")
  for i in range(2):
   boot(False);d=read();R.setdefault('reopen',[]).append(d)
   assert d['receipt']==1 and d['sq']==R['paid']['sq'],d
  assert R.get('native_confirmed') is True
  assert R['pending_observed'] and R['delay']['delivered']-R['delay']['first']>=5900 and not R['delay']['early']
  assert '+70' in R['reward_text'] and '+90' in R['reward_text'] and '+2' in R['reward_text']
  assert any(x['sq']=={'st':'active','n':3} for x in R['trace'])
  delivers=next(x for x in reversed(R['trace']) if x['sq']=={'st':'active','n':3} and x['zone']=='forest')
  # Story may progress after the 4.5s bounded hold. Verify displayed payout separately from any combat loot.
  assert all(x['gold']==R['paid']['gold'] and x['xp']==R['paid']['xp'] and x['mat']==R['paid']['mat'] for x in R['reopen'])
  assert all(x['lampStatus']=='available' and not x['lampReceipt'] for x in [R['paid'],*R['reopen']])
  assert [(x['before'],x['after']) for x in R['collection_ticks']]==[(0,1),(1,2),(2,3)]
  for row,pt in zip(R['collection_ticks'],((230,470),(980,560),(560,330))):
   assert row['zone']=='forest' and row['tracking']=='moss'
   assert (row['x']-pt[0])**2+(row['y']-pt[1])**2<46**2,row
  assert all(not x['lampReceipt'] and x['lampSq'] is None for x in R['trace'])
  assert not R['errors'],R['errors']
  R['pass']=True
 finally:
  dump()
  b.close()
