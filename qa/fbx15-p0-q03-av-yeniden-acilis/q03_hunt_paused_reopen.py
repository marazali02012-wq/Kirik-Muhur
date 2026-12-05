"""Q03: close a tab during a paused hunt and explicitly resume after reopening."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
html,seed,out=map(Path,sys.argv[1:4]);mode=sys.argv[4];width=int(sys.argv[5]) if len(sys.argv)>5 else 393
out.mkdir(parents=True,exist_ok=True)
data=json.loads(seed.read_text())
snapshot="""()=>{const q=KM327_SIDE.find(q=>q.id==='pack'),n=KM326_NPCS.forest.find(n=>n.id===q.npc),p=state.player;return {
 zone:state.zone,side:state.km3125Side,manual:km3156Manual(),battle:state.autoBattle,pos:{x:p.x,y:p.y},route:state.mapRoute,
 target:km3140Target(),lock:state.targetId,walk:moveTarget?{x:moveTarget.x,y:moveTarget.y}:null,
 progress:state.sq.pack,status:km327Status(q),button:$('trackBtn').textContent,desc:$('questDesc').textContent,
 enemies:state.enemies.map(e=>({id:e.id,type:e.type,x:e.x,y:e.y,dead:e.dead,hp:e.hp})),
 npc:{name:n.name,d:dist(p,n)},coins:state.coins,receipt:state.questRewards.filter(r=>r==='side327-pack').length,
 reward:window.__km325LastReward??null}}"""
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':width,'height':800 if width==360 else 852},has_touch=True,is_mobile=True)
 c.add_init_script("try{let k="+json.dumps(data['key'])+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(data['save'])+");}catch(e){}")
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').tap()
 p.evaluate("""()=>{state.km3130Train=false;state.manual156=true;state.autoPath=false;state.autoBattle=false;state.pet=false;state.skillAuto=[];
 state.km3125Side='pack';state.sq.pack={st:'active',n:2};state.questRewards=state.questRewards.filter(x=>x!=='side327-pack');
 enterZone('forest',280,765);state.player.x=280;state.player.y=765;state.player.hp=state.player.maxHp;
 let dead=state.enemies.find(e=>e.id==='thorn1'), live=state.enemies.find(e=>e.id==='thorn2'), other=state.enemies.find(e=>e.id==='shade1');
 if(!dead||!live||!other)throw Error('missing forest enemies');
 const place=(e,x,y)=>{if(blocked('forest',x,y))throw Error('blocked fixture '+x+','+y);Object.assign(e,{x,y,homeX:x,homeY:y,speed:0,cd:100})};
 place(dead,360,759);dead.dead=true;dead.hp=0;
 place(live,490,766);live.hp=12;
 place(other,280,722);
 state.enemies=[dead,live,other];state.mapRoute=null;moveTarget=null;path=[];state.targetId=null;syncUI();
 if(!save(false,null,true))throw Error('Fixture not saved');}""")
 get=lambda:p.evaluate(snapshot)
 ev={'initial':get()}
 assert ev['initial']['manual'] and ev['initial']['target']=={'zone':'forest','x':490,'y':766},ev
 # Public HUD button, not calling game functions for any gameplay step.
 t=p.locator('#trackBtn');t.tap()
 if mode=='red':
  p.wait_for_function("()=>!!state.mapRoute&&!km3156Manual()&&!!moveTarget&&document.querySelector('#trackBtn').textContent.includes('DURDUR')",timeout=5000)
  ev['first']=get();assert ev['first']['route']['id']=='sq-pack' and ev['first']['route']['x']==1040 and ev['first']['target']['x']==490 and not ev['first']['battle'],ev
  p.screenshot(path=out/'01-routing.jpg',quality=86)
 else:
  p.wait_for_function("()=>state.targetId==='thorn2'&&!km3156Manual()&&!!moveTarget",timeout=6000)
  ev['first']=get();assert ev['first']['route'] is None and ev['first']['battle'] and ev['first']['target']['x']==490,ev
  p.screenshot(path=out/'01-routing.jpg',quality=86)
 t.tap();ev['paused']=get();p.wait_for_timeout(300);ev['still']=get()
 assert ev['paused']['manual'] and not ev['paused']['battle'] and ev['still']['pos']==ev['paused']['pos'] and ev['still']['progress']['n']==2,ev
 # Close the actual tab, preserving the browser profile, then revisit the game.
 paused_hp=ev['still']['enemies']
 p.close();p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').tap()
 ev['fresh']=get();p.wait_for_timeout(700);ev['afterWait']=get()
 assert ev['fresh']['manual'] and ev['fresh']['side']=='pack' and ev['fresh']['progress']['n']==2 and ev['fresh']['route'] is None,ev
 assert ev['fresh']['pos']==ev['afterWait']['pos'] and not ev['afterWait']['battle'] and ev['afterWait']['lock'] is None and ev['afterWait']['receipt']==0,ev
 assert ev['fresh']['enemies']==ev['afterWait']['enemies'],ev
 p.screenshot(path=out/'02-reopened-paused.jpg',quality=86)
 p.locator('#trackBtn').tap()
 p.wait_for_function("()=>!km3156Manual()&&state.autoBattle&&document.querySelector('#trackBtn').textContent.includes('DURDUR')&&state.enemies.some(e=>e.id===state.targetId&&e.type==='thorn'&&!e.dead)",timeout=6500)
 p.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
 ev['resumed']=get();assert ev['resumed']['progress']['n']==2 and ev['resumed']['receipt']==0 and ev['resumed']['route'] is None,ev
 p.screenshot(path=out/'03-explicit-resume.jpg',quality=86)
 assert not errors,errors
 ev['mode']=mode;ev['width']=width;ev['errors']=errors
 (out/'kanit.json').write_text(json.dumps(ev,ensure_ascii=False,indent=2)+'\n');print(mode,width,ev['first']['route'],ev['first']['lock'],ev['resumed']['lock'])
 b.close()
