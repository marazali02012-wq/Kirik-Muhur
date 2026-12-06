"""Capture the real browser surfaces on the same controlled quest hand-in."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser()
for n in ('old','new','chromium','output'):ap.add_argument(n,type=Path)
a=ap.parse_args();a.output.mkdir(exist_ok=True,parents=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=str(a.chromium.resolve()),args=['--no-sandbox'])
 for mode,p in [('before',a.old),('after',a.new)]:
  pg=b.new_page(viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
  err=[];pg.on('pageerror',lambda e:err.append(str(e)))
  pg.goto(p.resolve().as_uri());pg.locator('#km3114Start').click()
  for _ in range(3):pg.locator('#km329Next').click()
  pg.evaluate("""()=>{
   const n=KM326_NPCS.forest.find(n=>n.id==='ranger');
   state.missionIndex=3;state.quest=3;state.questRewards=['mission-0','mission-1','mission-2'];state.level=4;state.xp=0;
   state.petOpen=false;state.pet=false;state.coins=505;state.autoPath=false;state.autoBattle=false;state.introRouting=false;
   state.paused=false;state.manual156=false;state.km3125Side=null;
   enterZone('forest',n.x,n.y);state.player.x=n.x;state.player.y=n.y;state.missionKills=2;state.questPhase='return';
   if(!deliverMissionAtNPC())throw Error('controlled hand-in failed');
  }""")
  for act in (('companion','reward') if mode=='before' else ('reward','companion')):
   if act=='companion':pg.wait_for_function("()=>$('km335Reveal')?.dataset.title==='Ruh Tilkisi' && !km325RewardOpen")
   else:pg.wait_for_function("()=>window.__km325LastReward?.id==='mission-3' && km325RewardOpen && !$('km335Reveal')")
   pg.wait_for_timeout(450)
   pg.screenshot(path=a.output/f'{mode}-{act}.png')
   pg.locator('#km335RevealOk' if act=='companion' else '#km325RewardOk').click()
  assert not err,err
  pg.close()
 b.close()
