"""Isolated companion order regression, controlled NPC fixture."""
import json,sys,time
from pathlib import Path
from playwright.sync_api import sync_playwright
html,profile,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
O="""()=>({coins:state.coins,n:state.missionIndex,pet:state.petOpen,reveal:$('km335Reveal')?.dataset.title??null,reward:km325RewardOpen?window.__km325LastReward?.id:null,receipts:[...state.questRewards]})"""
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(profile.resolve(),executable_path='/tmp/chromium',args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 p=c.pages[0];errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 try:
  p.goto(html.resolve().as_uri());p.locator('#km3114Start').click()
  p.evaluate("""()=>{state.missionIndex=3;state.quest=3;state.level=4;state.xp=0;state.coins=505;state.petOpen=false;state.pet=false;state.mountOpen=false;state.mount=false;
    state.questRewards=['mission-0','mission-1','mission-2','side324-regions'];const n=KM326_NPCS.forest.find(x=>x.id==='ranger');enterZone('forest',n.x,n.y);
    state.player.x=n.x;state.player.y=n.y;state.km3125Side=null;state.km3130Train=false;state.autoBattle=false;state.autoPath=false;state.manual156=true;
    state.questPhase='return';state.missionKills=2;baseStats();if(!save(false,null,true))throw Error('Fixture invalid');
  }""")
  assert p.evaluate('deliverMissionAtNPC()')
  t=time.monotonic()
  p.wait_for_function("()=>km325RewardOpen && window.__km325LastReward?.id==='mission-3' && !$('km335Reveal')",timeout=3000)
  main=p.evaluate(O);elapsed=time.monotonic()-t;assert elapsed<1.5 and main['coins']==595 and main['pet'] and main['receipts'].count('mission-3')==1,main
  p.locator('#km325RewardOk').click()
  p.wait_for_function("()=>$('km335Reveal')?.dataset.title==='Ruh Tilkisi' && !km325RewardOpen",timeout=3000)
  fox=p.evaluate(O);assert fox['receipts']==main['receipts'] and fox['coins']==main['coins'] and not errors,fox
  (out/'kanit.json').write_text(json.dumps({'main':main,'fox':fox,'delay':elapsed,'errors':errors},ensure_ascii=False,indent=2))
  print('Fox order OK',elapsed)
 finally:c.close()
