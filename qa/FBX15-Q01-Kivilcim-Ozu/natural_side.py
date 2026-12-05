"""Run a real NPC side quest while the story gate is closed; no player or clock injection."""
import argparse,time
from pathlib import Path
from playwright.sync_api import sync_playwright
from story import write_json
p=argparse.ArgumentParser()
for k in ('html','profile','out'):p.add_argument(k,type=Path)
p.add_argument('side');p.add_argument('--chromium',default='/tmp/chromium')
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
READ="""id=>({m:state.missionIndex,phase:state.questPhase,zone:state.zone,hp:Math.round(state.player.hp),
  gold:state.coins,lv:state.level,xp:state.xp,power:km324Power(),gate:km3130Gate(),
  av:km3132Ledger(state),side:state.km3125Side,step:state.sq[id]??null,
  receipts:[...state.questRewards],rendered:window.__km325LastReward?.id??null,open:km325RewardOpen,
  pos:[Math.round(state.player.x),Math.round(state.player.y)],auto:state.autoBattle,autoMain:state.autoPath})"""
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(a.profile.resolve(),executable_path=a.chromium,args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 pg=c.pages[0];errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 try:
  pg.goto(a.html.resolve().as_uri());pg.locator('#km3114Start').click()
  before=pg.evaluate(READ,a.side); key='side327-'+a.side
  definition=pg.evaluate("""id=>{const q=KM327_SIDE.find(q=>q.id===id);return {...q,status:km327Status(q),need:km327Need(q)}}""",a.side)
  assert definition['status']=='available' and before['gate'] and before['m']==13 and key not in before['receipts'],(before,definition)
  pg.locator('#trackBtn').click();pg.locator('#km324Quest:visible').click();pg.locator('button[data-qtab="1"]:visible').click()
  pg.locator('button[data-sq-route="'+a.side+'"]:visible').click()
  track=[];t=time.monotonic()
  while time.monotonic()-t<90:
   v=pg.evaluate(READ,a.side)
   if not track or v!=track[-1]['state']:
    track.append({'s':round(time.monotonic()-t,2),'state':v})
    if len(track)%10==1:print(track[-1],flush=True)
   if v['open'] and v['rendered']==key:break
   pg.wait_for_timeout(200)
  write_json(a.out/'route.json',track)
  assert v['step']=={'st':'done','n':definition['need']} and v['receipts'].count(key)==1 and v['m']==13 and v['av']['used']==before['av']['used'] and v['open'],v
  award=pg.evaluate("""()=>{const r=window.__km325LastReward;return {id:r.id,title:r.title,npc:r.npc,coin:r.coin,xp:r.xp,mat:r.mat}}""")
  assert award['coin']==definition['coin'] and award['xp']==definition['xp'],award
  pg.screenshot(path=a.out/'delivery.jpg',quality=84)
  pg.reload();pg.locator('#km3114Start').click();after=pg.evaluate(READ,a.side)
  assert after['m']==v['m'] and after['gold']==v['gold'] and after['receipts']==v['receipts'] and after['step']==v['step'],after
  assert not pg.evaluate("id=>km327TurnIn(KM327_SIDE.find(q=>q.id===id))",a.side)
  assert not errors, errors
  log={'before':before,'definition':definition,'completion':v,'reward':award,'reload':after,'blockedDuplicate':1,'pageErrors':errors}
  write_json(a.out/'kanit.json',log);print(log,flush=True)
 finally:write_json(a.out/'page-errors.json',errors);c.close()
