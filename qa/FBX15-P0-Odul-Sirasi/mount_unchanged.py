"""Verify that the fox-only fix does not reorder the separate mount reveal or trigger again."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
for n in ('old','new','chromium','result'):p.add_argument(n,type=Path)
a=p.parse_args();rows=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=str(a.chromium.resolve()),args=['--no-sandbox'])
 for name,p in [('before',a.old),('after',a.new)]:
  pg=b.new_page(viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
  errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto(p.resolve().as_uri());pg.locator('#km3114Start').click()
  for _ in range(3):pg.locator('#km329Next').click()
  before=pg.evaluate("""()=>{
   const idx=KM337.mount.m;state.missionIndex=idx;state.quest=idx;state.questRewards=Array.from({length:idx},(_,i)=>'mission-'+i);
   state.level=7;state.xp=0;state.coins=500;state.petOpen=true;state.mountOpen=false;state.mount=false;state.rideMode=false;
   state.introRouting=false;state.autoPath=false;state.autoBattle=false;state.manual156=false;state.km3125Side=null;state.paused=false;
   const m=missionInfo(),n=KM326_NPCS[m.returnZone].find(x=>x.id===m.returnNpc);
   enterZone(m.returnZone,n.x,n.y);state.player.x=n.x;state.player.y=n.y;state.questPhase='return';state.missionKills=m.count;
   const paid=deliverMissionAtNPC();return {paid,title:$('km335Reveal')?.dataset.title??null,open:km325RewardOpen,mount:state.mountOpen,
    gold:state.coins,next:state.missionIndex,receipt:state.questRewards.filter(x=>x==='mission-'+idx).length,duplicate:deliverMissionAtNPC()};
  }""")
  assert before['paid'] and before['receipt']==1 and before['title']=='Ay Işığı Geyiği' and before['mount'] and not before['open'] and not before['duplicate'],before
  pg.locator('#km335RevealOk').click()
  pg.wait_for_function("()=>window.__km325LastReward?.id==='mission-7'",timeout=12000)
  assert not errors,errors
  rows.append({'build':name,**before,'afterTitle':pg.evaluate("()=>window.__km325LastReward.id"),'pageErrors':errors})
  pg.close()
 b.close()
assert {k:v for k,v in rows[0].items() if k!='build'}=={k:v for k,v in rows[1].items() if k!='build'},rows
a.result.write_text(json.dumps(rows,ensure_ascii=False,indent=2));print(json.dumps(rows,ensure_ascii=False))
