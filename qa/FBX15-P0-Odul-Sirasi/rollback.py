"""Controlled game-browser fixture: failed local save must not leak companion or award presentation."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
for n in ('html','chromium','result'):p.add_argument(n,type=Path)
a=p.parse_args()
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=str(a.chromium.resolve()),args=['--no-sandbox'])
 pg=b.new_page(viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.goto(a.html.resolve().as_uri());pg.locator('#km3114Start').click()
 for _ in range(3):pg.locator('#km329Next').click()
 s=pg.evaluate("""()=>{
   const n=KM326_NPCS.forest.find(n=>n.id==='ranger');
   state.missionIndex=3;state.quest=3;state.questRewards=['mission-0','mission-1','mission-2'];state.level=4;state.xp=0;
   state.petOpen=false;state.pet=false;state.coins=505;state.questPhase='return';state.missionKills=2;
   state.autoPath=false;state.autoBattle=false;state.introRouting=false;state.paused=false;state.manual156=false;state.km3125Side=null;
   enterZone('forest',n.x,n.y);state.player.x=n.x;state.player.y=n.y;state.missionKills=2;state.questPhase='return';
   const snapshot=()=>({mission:state.missionIndex,gold:state.coins,pet:state.petOpen,receipts:[...state.questRewards],queue:km325RewardQueue.map(x=>x.id),
                         after:km325CompanionAfterMission.length,reveal:!!$('km335Reveal'),phase:state.questPhase});
   const before=snapshot(),original=save;let attempts=0;
   save=(...a)=>{if(a[2]===true){attempts++;return false;}return original(...a);};
   let rejected;try{rejected=deliverMissionAtNPC();}finally{save=original;}
   return {before,failed:snapshot(),rejected,attempts};
 }""")
 assert s['rejected'] is False and s['attempts']==1,s
 assert s['failed']==s['before'],s
 # Wait for real failed-attempt debounce, without modifying time or browser clock.
 pg.wait_for_timeout(1600)
 s['retry']=pg.evaluate("""()=>{state.paused=false;let before=state.missionIndex,done=deliverMissionAtNPC();return {mode:done?'explicit':before===4?'automatic':'not-settled',gold:state.coins,pet:state.petOpen,receipt:state.questRewards.filter(x=>x==='mission-3').length,repeat:deliverMissionAtNPC()}}""")
 assert s['retry'].pop('mode') in ('automatic','explicit') and s['retry']=={'gold':595,'pet':True,'receipt':1,'repeat':False},s
 pg.wait_for_function("()=>window.__km325LastReward?.id==='mission-3' && km325RewardOpen && !$('km335Reveal')")
 pg.locator('#km325RewardOk').click()
 pg.wait_for_function("()=>$('km335Reveal')?.dataset.title==='Ruh Tilkisi' && !km325RewardOpen")
 assert not errors,errors
 s['pageErrors']=errors;a.result.write_text(json.dumps(s,indent=2));print(json.dumps(s,ensure_ascii=False))
 b.close()
