"""From the naturally persisted tenth mission: clear growth gate and verify Ash Pass hand-in."""
import argparse,time
from pathlib import Path
from playwright.sync_api import sync_playwright
from story import verify_mission,write_json
READ="""()=>({mission:state.missionIndex,level:state.level,xp:state.xp,power:km324Power(),coins:state.coins,
 gate:km3130Gate(),budget:km3132Ledger(state),arena:km3102Access(KM3132_XPA).remaining,dungeon:km3102Access(KM3132_XPD).remaining,
 receipts:[...state.questRewards],zone:state.zone,pos:[Math.round(state.player.x),Math.round(state.player.y)],
 pages:state.sq?.pages||null,side:state.km3125Side,ash:km326Unlocked('ashpass'),mainAuto:state.autoPath})"""
p=argparse.ArgumentParser()
for k in ('html','profile','out'):p.add_argument(k,type=Path)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(a.profile.resolve(),executable_path='/tmp/chromium',args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 pg=c.pages[0]; errors=[];ledger=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 def record(step,o=None):
  o=pg.evaluate(READ) if o is None else o;ledger.append({'step':step,**o});write_json(a.out/'ledger.json',ledger);print(step,o,flush=True);return o
 try:
  pg.goto(a.html.resolve().as_uri());pg.locator('#km3114Start').click()
  start=record('start'); assert start['mission']==10 and start['level']==8 and start['xp']==28 and start['power']==215 and start['coins']==1459 and start['gate']=={'kind':'growth','lv':9,'power':220} and start['arena']==2 and start['dungeon']==0 and start['ash'] and start['pages'] is None,start
  for i in (1,2):
   pg.locator('#trackBtn').click()
   assert pg.locator('#km3139Train').is_disabled()
   if i==1:pg.screenshot(path=a.out/'gate-before.jpg',quality=87)
   pg.locator('#km3139XPA').click();pg.locator('#km3132Enter').click()
   pg.wait_for_function("()=>km388Run?.def.kind==='xparena' && state.autoBattle",timeout=15000)
   pg.locator('#km3132Exit').wait_for(timeout=195000)
   reward=record(f'arena-win-{i}',pg.evaluate("()=>({status:km388Run.status,xp:km388Run.reward?.xp,expected:km3132Prize(km388Run.def,km388Run.startLevel),wave:km388Run.wave})"))
   assert reward['status']=='won' and reward['xp']==reward['expected'] and reward['xp']>0,reward
   if i==2:pg.screenshot(path=a.out/'last-xp-arena.jpg',quality=87)
   pg.locator('#km3132Exit').click();pg.locator('#km3122Close:visible').first.click(timeout=7000)
   z=record(f'after-arena-{i}');assert z['arena']==2-i and z['budget']['used']==95 and z['mission']==10 and z['coins']==1459,z
  pg.locator('#trackBtn').click();pg.locator('#km324Quest:visible').click()
  pg.locator('button[data-qtab="1"]:visible').click()
  pg.locator('button[data-sq-route="pages"]:visible').click()
  timeline=[];t0=time.monotonic()
  for _ in range(300):
   z=pg.evaluate(READ)
   if not timeline or z!=timeline[-1]['state']:
    timeline.append({'seconds':round(time.monotonic()-t0,2),'state':z})
   if 'side327-pages' in z['receipts']:break
   pg.wait_for_timeout(250)
  write_json(a.out/'pages-route.json',timeline)
  pages=record('pages');assert pages['pages']=={'st':'done','n':2} and pages['receipts'].count('side327-pages')==1 and pages['mission']==10 and pages['level']==9 and pages['coins']==1539 and pages['gate'] is None,pages
  assert any(k['state']['pages']=={'st':'active','n':1} for k in timeline)
  pg.locator('#km325RewardOk').wait_for(timeout=7000);pg.screenshot(path=a.out/'side-reward.jpg',quality=87);pg.locator('#km325RewardOk').click()
  pg.wait_for_function('()=>!km325RewardOpen && !km325RewardQueue.length',timeout=7000)
  pg.reload();pg.locator('#km3114Start').click()
  rec=record('side-reload')
  assert rec['mission']==10 and rec['coins']==1539 and rec['pages']==pages['pages'] and rec['receipts']==pages['receipts'],rec
  assert not pg.evaluate("km327TurnIn(KM327_SIDE.find(q=>q.id==='pages'))")
  pg.screenshot(path=a.out/'gate-after.jpg',quality=87)
  out=a.out/'mission-10';out.mkdir(exist_ok=True)
  verify_mission(pg,10,out)
  end=record('final');assert end['mission']==11 and end['receipts'].count('mission-10')==1 and not errors,(end,errors)
 finally:write_json(a.out/'page-errors.json',errors);c.close()
