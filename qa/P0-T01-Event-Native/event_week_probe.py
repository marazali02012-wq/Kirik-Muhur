"""Verify weekly receipts use their own ledger; a closed week cannot be claimed."""
import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3])
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 t=b.new_page(viewport={'width':412,'height':900},has_touch=True,is_mobile=True)
 errors=[];t.on('pageerror',lambda e:errors.append(str(e)))
 t.goto(src.resolve().as_uri(),wait_until='domcontentloaded');t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
 for _ in range(4):
  t.wait_for_timeout(260)
  if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
 t.wait_for_function("state.mode==='game'&&!km328Writing")
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:4,coins:1000,materials:10,fly1010:0,event131:null});state.event131=km3131Ledger(state);state.event131.weekPoints=240;if(!await km390Checkpoint())throw Error('fixture');km3124Category('event',2);}""")
 btn=t.locator('[data-km3131claim=w240]');btn.tap()
 t.wait_for_function("!km390Entering&&state.event131.weekClaimed.includes('w240')")
 d=t.evaluate("""async()=>{const n=await km328ReadIdb(),l=JSON.parse(localStorage.getItem(SAVE_V32));const get=x=>[x.coins,x.materials,x.fly1010,x.event131.claimed,x.event131.weekClaimed];return {native:get(JSON.parse(n.raw)),local:get(l),memory:get(state)};}""")
 assert d['native']==d['local']==d['memory']==[1160,26,0,[],['w240']],d
 assert t.evaluate("async()=>await km3131Claim('w240')") is False
 assert t.evaluate("async()=>await km3131Claim('w240',Date.now()+8*86400000)") is False
 assert not errors;d.update(duplicateBlocked=True,previousWeekClosed=True,passed=True,errors=errors)
 out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print(d);b.close()
