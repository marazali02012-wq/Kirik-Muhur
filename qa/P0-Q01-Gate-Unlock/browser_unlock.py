"""Real Chromium, synthetic isolated fixture; compare original and unlock candidate."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
old,new,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
rows=[]
with sync_playwright() as w:
 b=w.chromium.launch(args=['--no-sandbox'])
 for width,height in [(360,800),(412,915)]:
  for variant,html in [('before',old),('after',new)]:
   c=b.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
   p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
   row={'width':width,'variant':variant,'errors':errors}
   try:
    p.goto(html.resolve().as_uri());p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
    p.locator('#km3114Start').tap()
    for _ in range(4):
     p.wait_for_timeout(300)
     if p.locator('#km329Next').is_visible():p.locator('#km329Next').tap()
    p.wait_for_function("state.mode==='game'",timeout=30000)
    # Same synchronous game frame: valid locked route, unlock by synthetic stats,
    # invoke the real automatic controller. Do not mock movement or reward code.
    row['proof']=p.evaluate("""()=>{closeModal();stopMissionMovement();state.missionIndex=13;state.questPhase='ready';state.level=9;state.manual156=false;state.km3125Side=null;state.km3130Train=false;state.introRouting=false;state.paused=false;state.questRewards=Array.from({length:13},(_,i)=>'mission-'+i);enterZone('ashpass',330,700);stopMissionMovement();const g=km3130Gate();km3130Auto();const locked=state.mapRoute?.id;state.level=g.lv;state.player.attack=Math.max(500,state.player.attack);const unlocked=km3130Gate()===null;const before=state.questRewards.slice();km3125Auto();return {g,locked,unlocked,route:state.mapRoute?.id??null,phase:state.questPhase,receipts:JSON.stringify(before)===JSON.stringify(state.questRewards),mission:state.missionIndex};}""")
    q=row['proof'];row['passed']=not errors and q['g']['kind']=='growth' and q['locked']=='kmP0GateWait' and q['unlocked'] and q['receipts'] and q['mission']==13 and ((variant=='before' and q['route']=='kmP0GateWait') or (variant=='after' and q['route']!='kmP0GateWait'))
    p.screenshot(path=str(out/f'{variant}-{width}.png'))
   except Exception as e:row['passed']=False;row['exception']=str(e)
   finally:
    rows.append(row);c.close();(out/'unlock-browser.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False));print(json.dumps(row,ensure_ascii=False),flush=True)
 b.close()
sys.exit(0 if len(rows)==4 and all(r['passed'] for r in rows) else 1)
