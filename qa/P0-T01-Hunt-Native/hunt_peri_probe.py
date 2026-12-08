"""Current Sv500→Peri path must not consume an av order or advance Peri XP on abort."""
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
 exp=t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,coins:1000,materials:10,missionIndex:3,questRewards:['mission-0','mission-1','mission-2','lv335-5','lv335-10','lv335-15'],hunt122:null,level:500,xp:0,peri165:{lv:1,xp:km3165Need(1)-1,legacyLevel:0}});
  baseStats();const d=km122Ledger(state);d.list[0].n=d.list[0].need;state.hunt122=d;const r=km122Reward(d.list[0],0);
  if(!await km390Checkpoint())throw Error('seed');km3124Category('event',0);return {before:[1000,10,500,1,km3165Need(1)-1,false],after:[1000+r.gold,10+r.dust,500,2,r.xp-1,true]};}""")
 t.evaluate("""()=>{window.periAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.periPut=put;p.put=function(v,k){const r=put.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).hunt122?.list[0]?.c){window.periAborts++;this.transaction.abort();}return r;};}""")
 t.locator('[data-km122claim="0"]').tap();t.wait_for_function("window.periAborts>0&&!km390Entering&&!km328Writing")
 def read():
  return t.evaluate("""async()=>{const r=await km328ReadIdb();const norm=x=>[x.coins,x.materials,x.level,x.peri165.lv,x.peri165.xp,!!x.hunt122.list[0].c];return {memory:norm(state),native:norm(JSON.parse(r.raw)),local:norm(JSON.parse(localStorage.getItem(SAVE_V32)))};}""")
 red=read();assert red['memory']==red['native']==red['local']==exp['before'],red
 t.evaluate("()=>{IDBObjectStore.prototype.put=window.periPut;}")
 t.locator('[data-km122claim="0"]').tap();t.wait_for_function('!km390Entering&&state.hunt122.list[0].c')
 yes=read();assert yes['native']==yes['local']==yes['memory']==exp['after'] and not errors,yes
 d=dict(abort=red,accepted=yes,passed=True,errors=errors);out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print(d);b.close()
