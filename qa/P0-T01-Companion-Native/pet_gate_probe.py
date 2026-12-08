"""Real mount evolution threshold: reject two essences, consume exactly three."""
import json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3])
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 t=b.new_page(viewport={'width':412,'height':900},has_touch=True,is_mobile=True)
 errors=[];t.on('pageerror',lambda e:errors.append(str(e)))
 t.goto(src.resolve().as_uri(),wait_until='domcontentloaded');t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
 for _ in range(4):
  t.wait_for_timeout(270)
  if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
 t.wait_for_function("state.mode==='game'&&!km328Writing")
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:55,coins:1500,materials:100,mountOpen:true,mountLv:10,mount:false,questRewards:[...state.questRewards,'lv335-5','lv335-10','lv335-15'],mat29:km29MatSan({mount_evo:2})});baseStats();if(!await km390Checkpoint())throw Error('fixture');km3129Comp('mount');}""")
 assert t.locator('#km3129Up').is_disabled() and '3' in t.locator('.km3129why').text_content()
 assert t.evaluate("async()=>await km334PetUp('mount')") is False
 t.evaluate("""async()=>{state.mat29.mount_evo=3;if(!await km390Checkpoint())throw Error('fixture');km3129Comp('mount');}""")
 t.locator('#km3129Up').tap();t.wait_for_function('!km390Entering&&state.mountLv===11')
 d=t.evaluate("""async()=>{const n=await km328ReadIdb(),l=JSON.parse(localStorage.getItem(SAVE_V32));const get=x=>[x.coins,x.materials,x.mat29.mount_evo,x.mountLv];return {native:get(JSON.parse(n.raw)),local:get(l),memory:get(state)};}""")
 assert d['native']==d['local']==d['memory']==[700,79,0,11] and not errors,(d,errors)
 d.update(lockedWithTwo=True,passed=True,errors=errors);out.write_text(json.dumps(d,indent=2)+'\n');print(d);b.close()
