"""Real offline game, fresh profile, touch controls only; no game-state writes."""
import hashlib,sys,time,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,TimeoutError
src=Path(sys.argv[1]).resolve(); w=int(sys.argv[2]); out=Path(sys.argv[3]); out.mkdir(parents=True,exist_ok=True)
R={'source':hashlib.sha256(src.read_bytes()).hexdigest(),'width':w,'trace':[],'errors':[]}
READ="""()=>({m:state.missionIndex,p:state.questPhase,zone:state.zone,mode:state.mode,x:Math.round(state.player.x),y:Math.round(state.player.y),lv:state.level,gold:state.coins,xp:state.xp,mat:state.materials,sq:state.sq?.lamp||null,side:state.km3125Side,route:state.mapRoute?.id||null,receipt:state.questRewards.filter(x=>x==='side327-lamp').length,reward:km325RewardOpen ? window.__km325LastReward?.id : null,modal:!$('modal').classList.contains('hidden')})"""
with sync_playwright() as play:
 b=play.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':w,'height':568 if w==320 else 915},has_touch=True,is_mobile=True,offline=True)
 p=c.new_page();p.on('pageerror',lambda err:R['errors'].append(str(err)))
 def boot(fresh):
  p.goto(src.as_uri(),wait_until='load',timeout=85000)
  p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=45000)
  p.locator('#km3114Start').tap()
  if fresh:
   for _ in range(3):
    if p.locator('#km329Next').is_visible():p.locator('#km329Next').tap();p.wait_for_timeout(260)
  p.wait_for_function("state.mode==='game'",timeout=30000)
 def read():return p.evaluate(READ)
 def dump(): (out/'result.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
 try:
  boot(True); R['start']=read(); assert not R['start']['sq'] and not R['start']['receipt']
  # QA only: delay the receipt-confirmation callback after real IndexedDB writes.
  p.evaluate("""()=>{
   const original=kmP0ConfirmRewardReceipts; window.__q416Delayed={start:null,pending:null};
   kmP0ConfirmRewardReceipts=function(raw){
    const d=window.__q416Delayed;
    if(!JSON.parse(raw).questRewards.includes('side327-lamp'))return original(raw);
    if(d.start===null){
     d.start=performance.now();
     setTimeout(()=>{d.release=performance.now();original(d.pending);},7200);
    }
    d.pending=raw;
    if(d.release)return original(raw);
   };
  }""")
  if p.locator('#km188More').is_visible():p.locator('#km188More').tap()
  p.locator('#km329Side').tap(timeout=8000)
  p.locator('[data-sq-route="lamp"]').wait_for(state='visible')
  p.screenshot(path=str(out/'accept.jpg'),quality=89)
  p.locator('[data-sq-route="lamp"]').tap()
  start=time.monotonic(); last=None; savedOne=False; hold=[]
  while time.monotonic()-start<180:
   d=read()
   extra=p.evaluate("""()=>{const q=window.__q416Delayed;return q?.start==null?null:{elapsed:performance.now()-q.start,phase:state.questPhase,modal:km325RewardOpen&&window.__km325LastReward?.id==='side327-lamp',confirm:kmP0RewardConfirmed.has('side327-lamp')};}""")
   if extra is not None:hold.append(extra)
   sig=[d['zone'],d['side'],d['sq'],d['receipt'],d['reward']]
   if sig!=last:
    print(d,flush=True);R['trace'].append(d);dump();last=sig
   if d.get('sq') and d['sq'].get('n')==1 and not savedOne:
    p.screenshot(path=str(out/'collect.jpg'),quality=89);savedOne=True
   if d['reward']=='side327-lamp':
    R['paid']=d;R['native_confirmed']=p.evaluate("kmP0RewardConfirmed.has('side327-lamp')");p.screenshot(path=str(out/'reward.jpg'),quality=89);break
   p.wait_for_timeout(260)
  assert R.get('paid') and R['paid']['sq']=={'st':'done','n':2} and R['paid']['receipt']==1,R['trace'][-4:]
  assert savedOne and any(x['sq']=={'st':'active','n':0} for x in R['trace'])
  R['hold_trace']=hold
  assert any(1.0<x['elapsed']/1000<3.8 and x['phase']=='ready' and not x['modal'] and not x['confirm'] for x in hold),hold
  assert any(4.7<x['elapsed']/1000<7.15 and x['phase']!='ready' and not x['confirm'] for x in hold),hold
  assert all(not x['modal'] for x in hold if not x['confirm']),hold
  for i in range(2):
   boot(False);d=read();R.setdefault('reopen',[]).append(d)
   assert d['receipt']==1 and d['sq']==R['paid']['sq'],d
  assert R.get('native_confirmed') is True
  assert not R['errors']
  R['pass']=True
 finally:
  dump()
  b.close()
