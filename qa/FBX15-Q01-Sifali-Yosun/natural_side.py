"""Run a real NPC side quest while the story gate is closed; no player or clock injection."""
import argparse,time,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
from story import write_json
p=argparse.ArgumentParser()
for k in ('html','profile','out'):p.add_argument(k,type=Path)
p.add_argument('side');p.add_argument('--chromium',default='/tmp/chromium');p.add_argument('--pause-check',choices=('observe','require'));p.add_argument('--width',type=int,default=393);p.add_argument('--height',type=int,default=852);p.add_argument('--respawn',action='store_true');p.add_argument('--mission',type=int,default=13);p.add_argument('--restore',type=Path);p.add_argument('--recover-death',action='store_true')
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
READ="""id=>({maxHp:state.player.maxHp,mode:state.mode,mp:Math.round(state.player.mp),maxMp:state.player.maxMp,m:state.missionIndex,phase:state.questPhase,zone:state.zone,hp:Math.round(state.player.hp),
  gold:state.coins,lv:state.level,xp:state.xp,power:km324Power(),gate:km3130Gate(),
  av:km3132Ledger(state),side:state.km3125Side,step:state.sq[id]??null,
  receipts:[...state.questRewards],rendered:window.__km325LastReward?.id??null,open:km325RewardOpen,
  pos:[Math.round(state.player.x),Math.round(state.player.y)],auto:state.autoBattle,autoMain:state.autoPath,
  manual:km3156Manual(),label:$('trackBtn').textContent,aria:$('trackBtn').getAttribute('aria-label'),action:$('trackBtn').dataset.questAction??null})"""
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(a.profile.resolve(),executable_path=a.chromium,args=['--no-sandbox'],viewport={'width':a.width,'height':a.height},has_touch=True,is_mobile=True,offline=True)
 if a.restore:
  checkpoint=json.loads(a.restore.read_text())
  assert checkpoint['key']=='kirikMuhurQuestFlowV324Test'
  assert hashlib.sha256(a.html.read_bytes()).hexdigest()==checkpoint['htmlSha256']
  assert hashlib.sha256(checkpoint['save'].encode()).hexdigest()==checkpoint['saveSha256']
  k,saved=map(json.dumps,(checkpoint['key'],checkpoint['save']))
  c.add_init_script(f"try {{ if(location.protocol==='file:'&&!localStorage.getItem({k}))localStorage.setItem({k},{saved}); }} catch(e) {{}}")
 pg=c.pages[0];errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 try:
  pg.goto(a.html.resolve().as_uri());pg.locator('#km3114Start').click()
  before=pg.evaluate(READ,a.side); key='side327-'+a.side
  definition=pg.evaluate("""id=>{const q=KM327_SIDE.find(q=>q.id===id);return {...q,status:km327Status(q),need:km327Need(q)}}""",a.side)
  assert definition['status']=='available' and before['gate'] and before['m']==a.mission and key not in before['receipts'],(before,definition)
  pg.locator('#trackBtn').click();pg.locator('#km324Quest:visible').click();pg.locator('button[data-qtab="1"]:visible').click()
  pg.locator('button[data-sq-route="'+a.side+'"]:visible').click()
  track=[];pause=None;deaths=[];t=time.monotonic()
  while time.monotonic()-t<90:
   v=pg.evaluate(READ,a.side)
   if not track or v!=track[-1]['state']:
    track.append({'s':round(time.monotonic()-t,2),'state':v})
    if len(track)%10==1:print(track[-1],flush=True)
   if (a.respawn or a.recover_death) and v['hp']<=0:
    assert len(deaths)<3 and not v['auto'] and not v['autoMain'] and v['step']['n']<definition['need'],v
    ctl=pg.locator('#respawn:visible');ctl.wait_for(timeout=5000)
    pg.screenshot(path=a.out/f'death-{len(deaths)}.jpg',quality=84)
    name=ctl.inner_text();ctl.click()
    pg.wait_for_function("()=>state.mode==='game' && state.zone==='village' && state.player.hp>0",timeout=5000)
    raised=pg.evaluate(READ,a.side);pg.screenshot(path=a.out/f'respawn-{len(deaths)}.jpg',quality=84)
    assert raised['hp']==raised['maxHp'] and raised['mp']==raised['maxMp'] and raised['step']==v['step'] and raised['side']==v['side'] and raised['receipts']==v['receipts'] and raised['gold']==v['gold'] and raised['m']==v['m'],(v,raised)
    deaths.append({'before':v,'button':name,'after':raised});write_json(a.out/'deaths.json',deaths);print(deaths[-1],flush=True)
    continue
   if a.pause_check and pause is None and v['step'] and 0<v['step']['n']<definition['need'] and v['action']=='pause':
    pg.locator('#trackBtn').click();held=pg.evaluate(READ,a.side)
    assert held['manual'] and not held['auto'] and not held['autoMain'] and held['side']==a.side,held
    pg.screenshot(path=a.out/'paused.jpg',quality=84)
    pg.wait_for_timeout(500);stable=pg.evaluate(READ,a.side)
    assert stable['step']==held['step'] and stable['pos']==held['pos'],(held,stable)
    pg.reload();pg.locator('#km3114Start').click();reloaded=pg.evaluate(READ,a.side)
    assert reloaded['manual'] and not reloaded['auto'] and reloaded['side']==a.side and reloaded['step']==held['step'],reloaded
    pg.screenshot(path=a.out/'paused-reload.jpg',quality=84)
    pg.locator('#trackBtn').click()
    pg.wait_for_function("(id)=>state.km3125Side===id&&!km3156Manual()&&$('trackBtn').dataset.questAction==='pause'",arg=a.side,timeout=3000)
    resumed=pg.evaluate(READ,a.side)
    assert not resumed['manual'] and resumed['side']==a.side and resumed['action']=='pause',resumed
    correct=all('DEVAM ET' in i['label'] and i['aria']=='Göreve devam et' and i['action']=='resume' for i in (held,reloaded))
    pause={'held':held,'stable':stable,'reloaded':reloaded,'resumed':resumed,'correctResumeLabel':correct}
    write_json(a.out/'pause.json',pause);print(pause,flush=True)
   if v['open'] and v['rendered']==key:break
   pg.wait_for_timeout(200)
  write_json(a.out/'route.json',track)
  assert v['step']=={'st':'done','n':definition['need']} and v['receipts'].count(key)==1 and v['m']==a.mission and v['av']['used']==before['av']['used'] and v['open'],v
  award=pg.evaluate("""()=>{const r=window.__km325LastReward;return {id:r.id,title:r.title,npc:r.npc,coin:r.coin,xp:r.xp,mat:r.mat}}""")
  assert award['coin']==definition['coin'] and award['xp']==definition['xp'],award
  pg.screenshot(path=a.out/'delivery.jpg',quality=84)
  pg.reload();pg.locator('#km3114Start').click();after=pg.evaluate(READ,a.side)
  assert after['m']==v['m'] and after['gold']==v['gold'] and after['receipts']==v['receipts'] and after['step']==v['step'],after
  assert not pg.evaluate("id=>km327TurnIn(KM327_SIDE.find(q=>q.id===id))",a.side)
  if a.pause_check:
   assert pause is not None,pause
   if a.pause_check=='require':assert pause['correctResumeLabel'],pause
  if a.respawn:assert len(deaths)>=1,deaths
  assert not errors, errors
  log={'before':before,'definition':definition,'completion':v,'reward':award,'reload':after,'blockedDuplicate':1,'deaths':deaths,'pageErrors':errors}
  write_json(a.out/'kanit.json',log);print(log,flush=True)
 finally:write_json(a.out/'page-errors.json',errors);c.close()

