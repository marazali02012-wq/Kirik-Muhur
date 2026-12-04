"""Resume real profile after the auto-route was paused at the already-open level gate."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from story import verify_mission,write_json
p=argparse.ArgumentParser()
for n in ('html','chromium','profile','output'):p.add_argument(n,type=Path)
a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);errors=[]
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(a.profile.resolve(),executable_path=str(a.chromium.resolve()),args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 pg=c.pages[0];pg.on('pageerror',lambda e:errors.append(str(e)))
 try:
  pg.goto(a.html.resolve().as_uri());pg.locator('#km3114Start').click()
  state=pg.evaluate("""()=>({mission:state.missionIndex,level:state.level,gold:state.coins,phase:state.questPhase,manual:km3156Manual(),auto:state.autoPath,mount:state.mountOpen,label:$('trackBtn').textContent})""")
  write_json(a.output/'resumed-profile-start.json',state)
  assert state['mission']==7 and state['level']==7 and state['gold']==1089 and not state['mount'],state
  verify_mission(pg,7,a.output)
  state=pg.evaluate("""()=>({mission:state.missionIndex,gold:state.coins,mount:state.mount,mountOpen:state.mountOpen,
   legacySwipeTutorialVisible:!!$('km337Tut'),tutorialMarker:state.tutMount,receipt:state.questRewards.filter(x=>x==='mission-7').length})""")
  assert state['mission']==8 and state['gold']==1183 and state['mountOpen'] and not state['legacySwipeTutorialVisible'] and state['receipt']==1,state
  write_json(a.output/'persisted-mount.json',state);assert not errors,errors
 finally:
  write_json(a.output/'page-errors.json',errors)
  c.close()
