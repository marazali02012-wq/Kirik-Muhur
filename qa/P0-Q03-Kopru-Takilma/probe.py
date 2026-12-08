import json,os,sys,time
from pathlib import Path
from playwright.sync_api import sync_playwright
src=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
w=int(sys.argv[3]) if len(sys.argv)>3 else 412
r={'samples':[],'errors':[],'width':w}
with sync_playwright() as q:
 b=q.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':w,'height':915 if w==412 else 800},has_touch=True,is_mobile=True)
 t=c.new_page();t.on('pageerror',lambda e:r['errors'].append(str(e)))
 t.goto(src.as_uri());t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted")
 t.locator('#km3114Start').tap()
 for i in range(6):
  t.wait_for_timeout(250)
  if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
 t.wait_for_function("state.mode==='game'")
 r['start']=t.evaluate("""([x,y,px,py])=>{closeModal();stopMissionMovement();
   state.missionIndex=13;state.questPhase='hunt';state.missionKills=0;state.level=11;
   state.questRewards=[...Array.from({length:13},(_,i)=>'mission-'+i),'lv335-5','lv335-10'];
   state.km3125Side=null;state.km3130Train=false;state.manual156=false;state.introRouting=false;
   enterZone('forest',px,py);stopMissionMovement();
   const p=state.player;p.hp=p.maxHp=391;p.attack=100;p.def=25;
   const e=state.enemies.find(s=>s.type==='thorn');if(!e)throw Error('no thorn');
   e.x=x;e.y=y;e.hp=210;e.speed=0;state.enemies=[e];state.pet=false;state.skillAuto=[];
   if(blocked('forest',p.x,p.y)||blocked('forest',e.x,e.y))throw Error('bad fixture location');
   state.autoPath=true;state.autoBattle=true;state.navDelay=0;syncUI();
   const dd=dist(p,e),st=Math.min(p.attackRange*.55,75);
   const aim={x:e.x-(e.x-p.x)/dd*st,y:e.y-(e.y-p.y)/dd*st};
   return {name:missionInfo().title,enemy:e.id,range:p.attackRange,gate:km3130Gate(),d:dd,aim,aimBlocked:blocked('forest',aim.x,aim.y),walkable:km325Walkable(aim),
   toEnemy:findPath(p,e),toAim:findPath(p,km325Walkable(aim))};
 }""",list(map(int,sys.argv[4:8])) if len(sys.argv)>7 else [700,660,553,605])
 assert not r['start']['gate'],r['start']
 t.screenshot(path=out/'start.jpg',quality=78)
 for i in range(20):
  x=t.evaluate("""id=>{const p=state.player,e=state.enemies.find(e=>e.id===id);return {pos:[p.x,p.y],v:[e?.x,e?.y],hp:e?.hp,d:e?dist(p,e):null,kills:state.missionKills,phase:state.questPhase,nav:state.navDelay,move:moveTarget,path:path.slice(0,6),
   auto:state.autoPath,battle:state.autoBattle};}""",r['start']['enemy'])
  r['samples'].append(x)
  if x['kills']>0: break
  t.wait_for_timeout(400)
 t.screenshot(path=out/'end.jpg',quality=78);b.close()
r['passed']=not r['errors'] and any(x['kills']>0 for x in r['samples'])
(out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
print(r['start'],r['samples'][-1],r['passed'])
sys.exit(not r['passed'])
