"""Track the real main-story Ash Lord and ensure there is never a second live copy."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from story import READ,verify_mission,write_json
p=argparse.ArgumentParser()
for k in ('html','profile','out'):p.add_argument(k,type=Path)
p.add_argument('--chromium',default='/tmp/chromium')
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(a.profile.resolve(),executable_path=a.chromium,args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 pg=c.pages[0];errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 try:
  pg.expose_binding('kmObserveAsh',lambda _,data:write_json(a.out/'boss.json',data))
  pg.add_init_script("""window.__testAsh=[];let ashSent=false;setInterval(()=>{
   if(typeof state==='undefined')return;
   if(state.missionIndex===16&&window.__testAsh.length&&!ashSent){ashSent=true;window.kmObserveAsh(window.__testAsh);}
   if(state.zone!=='ashpass'||state.missionIndex!==15||!state.player)return;
   const p=state.player,bosses=state.enemies.filter(e=>e.boss).map(e=>({id:e.id,type:e.type,hp:Math.round(e.hp),maxHp:e.maxHp,dead:!!e.dead}));
   const data={phase:state.questPhase,kills:state.missionKills,auto:state.autoBattle,hp:Math.round(p.hp),mp:Math.round(p.mp),bosses};
   const seen=window.__testAsh;if(seen.length<1600&&JSON.stringify(seen[seen.length-1])!==JSON.stringify(data))seen.push(data);
  },80);""")
  pg.goto(a.html.resolve().as_uri());pg.locator('#km3114Start').click()
  initial=pg.evaluate(READ);write_json(a.out/'start.json',initial)
  assert initial['mission']==15 and 'mission-14' in initial['receipts'] and 'mission-15' not in initial['receipts'],initial
  if not(initial['auto'] or initial['intro']):pg.locator('#trackBtn').click()
  pg.wait_for_function("()=>state.zone==='ashpass'&&state.enemies.some(e=>e.type==='ashlord'&&!e.dead)",timeout=20000)
  pg.screenshot(path=a.out/'fight.jpg',quality=86)
  verify_mission(pg,15,a.out)
  arr=json.loads((a.out/'boss.json').read_text())
  boss=[v for row in arr for v in row['bosses'] if v['type']=='ashlord']
  assert boss and len({v['id'] for v in boss})==1 and any(v['dead'] for v in boss),boss
  assert all(sum(v['type']=='ashlord' and not v['dead'] for v in row['bosses'])<=1 for row in arr),arr
  assert max(v['hp'] for v in boss)>min(v['hp'] for v in boss) and any(row['kills']==1 for row in arr),arr
  assert not errors,errors
  print({'samples':len(arr),'boss_id':boss[0]['id'],'hp_seen':[max(v['hp'] for v in boss),min(v['hp'] for v in boss)],'max_live':max(sum(v['type']=='ashlord' and not v['dead'] for v in row['bosses']) for row in arr)},flush=True)
 finally:write_json(a.out/'page-errors.json',errors);c.close()
