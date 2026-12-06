"""Natural ash-pass combat and story progression from the verified 11th mission."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
from story import READ,verify_mission,write_json
p=argparse.ArgumentParser()
for k in ('html','profile','out'):p.add_argument(k,type=Path)
p.add_argument('--chromium',default='/tmp/chromium')
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(a.profile.resolve(),executable_path=a.chromium,args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 pg=c.pages[0]; errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 try:
  pg.add_init_script("""window.__testWispSamples=[]; setInterval(()=>{
   if(typeof state==='undefined'||state.zone!=='ashpass'||state.missionIndex!==11||!state?.player)return;
   const p=state.player,k=window.__testWispSamples,t=Array.isArray(state.enemies)?state.enemies.filter(e=>e.type==='wisp').map(e=>({id:e.id,hp:Math.round(e.hp),dead:!!e.dead})):[];
   const r={phase:state.questPhase,kills:state.missionKills,auto:state.autoBattle,hp:Math.round(p.hp),mp:Math.round(p.mp),stats:Object.fromEntries(Object.keys(p).filter(s=>/skill.*cd|^cd|^cooldown/i.test(s)).map(s=>[s,p[s]])),enemies:t};
   if(k.length<900&&JSON.stringify(k[k.length-1])!==JSON.stringify(r))k.push(r);
  },100)""")
  # Playwright's reload inside the common verifier is expected. Save the observed
  # real combat samples as the reward first appears, independently of that reload.
  pg.expose_binding('kmObserveWispSamples',lambda _,data:write_json(a.out/'combat.json',data))
  pg.add_init_script("""setInterval(()=>{
   if(typeof state!=='undefined'&&state.missionIndex===12&&window.__testWispSamples?.length&&!window.__testWispEmitted){
    window.__testWispEmitted=true;window.kmObserveWispSamples(window.__testWispSamples);
   }
  },60)""")
  pg.goto(a.html.resolve().as_uri());pg.locator('#km3114Start').click()
  initial=pg.evaluate(READ);write_json(a.out/'start.json',initial)
  assert initial['mission']==11 and initial['zone']=='ashpass' and initial['coins']==1689 and 'mission-10' in initial['receipts'],initial
  verify_mission(pg,11,a.out)
  result=pg.evaluate(READ)
  assert result['mission']==12 and result['receipts'].count('mission-11')==1 and not errors,(result,errors)
 finally:write_json(a.out/'page-errors.json',errors);c.close()
