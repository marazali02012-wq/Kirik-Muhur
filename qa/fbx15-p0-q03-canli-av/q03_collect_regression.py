"""Q03: real quest HUD button, movement, forest return and single NPC receipt."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
html,seed,out=map(Path,sys.argv[1:4])
width=int(sys.argv[4]) if len(sys.argv)>4 else 393
mode=sys.argv[5] if len(sys.argv)>5 else 'baseline'
out.mkdir(parents=True,exist_ok=True)
data=json.loads(seed.read_text())
snapshot="""()=>{const q=KM327_SIDE.find(q=>q.id==='moss'),n=KM326_NPCS.forest.find(n=>n.id===q.npc),p=state.player;
 return {pos:{x:p.x,y:p.y},zone:state.zone,side:state.km3125Side,target:km3140Target(),route:state.mapRoute,
 manual:km3156Manual(),active:kmP0QuestRunning(),progress:state.sq.moss,status:km327Status(q),receipt:state.questRewards.filter(r=>r==='side327-moss').length,
 npc:{name:n.name,x:n.x,y:n.y,d:dist(p,n)},heading:$('questTitle').textContent,desc:$('questDesc').textContent,
 button:$('trackBtn').textContent,coins:state.coins,xp:state.xp,level:state.level,opened:km325RewardOpen,moving:!!moveTarget,
 toast:$('toast').textContent, log:$('battleLogBody').textContent, reward:window.__km325LastReward??null}}"""
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':width,'height':800 if width==360 else 852},is_mobile=True,has_touch=True)
 c.add_init_script("try{let k="+json.dumps(data['key'])+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(data['save'])+");}catch(e){}")
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').tap()
 p.evaluate("""()=>{state.km3130Train=false;state.manual156=true;state.autoPath=false;state.autoBattle=false;
 state.km3125Side='moss';state.sq.moss={st:'active',n:2};state.questRewards=state.questRewards.filter(x=>x!=='side327-moss');
 enterZone('forest',257,447);state.player.x=257;state.player.y=447;state.player.hp=state.player.maxHp;
 state.enemies=[];state.mapRoute=null;moveTarget=null;path=[];syncUI();if(!save(false,null,true))throw Error('Fixture not saved');}""")
 get=lambda:p.evaluate(snapshot)
 ev={'initial':get()}
 assert ev['initial']['manual'] and ev['initial']['status']=='active' and ev['initial']['target']=={'zone':'forest','x':560,'y':330},ev
 track=p.locator('#trackBtn');track.tap()
 p.wait_for_function("()=>state.km3125Side==='moss'&&!km3156Manual()&&state.sq.moss.n===2&&!!moveTarget&&dist(state.player,{x:257,y:447})>20")
 track.tap();ev['paused']=get()
 assert ev['paused']['manual'] and ev['paused']['progress']['n']==2 and not ev['paused']['moving'],ev
 p.screenshot(path=out/'01-paused.jpg',quality=86)
 p.wait_for_timeout(360);ev['still']=get()
 assert ev['still']['pos']==ev['paused']['pos'] and ev['still']['receipt']==0,ev
 p.reload();p.locator('#km3114Start').tap();ev['reloaded']=get()
 assert ev['reloaded']['manual'] and ev['reloaded']['target']==ev['initial']['target'] and ev['reloaded']['progress']['n']==2,ev
 track.tap()
 p.wait_for_function("()=>state.sq.moss.n===3&&km327Status(KM327_SIDE.find(q=>q.id==='moss'))==='turnin'&&!km3156Manual()&&state.mapRoute?.id==='sq-moss'&&state.mapRoute?.x===300&&state.mapRoute?.y===340", timeout=30000)
 if mode=='green':p.wait_for_function("()=>document.querySelector('#questDesc').textContent==='Teslim: Otacı Lin · 3/3'",timeout=3500)
 ev['returning']=get();p.screenshot(path=out/'02-returning.jpg',quality=86)
 assert ev['returning']['target']=={'zone':'forest','x':ev['returning']['npc']['x'],'y':ev['returning']['npc']['y']} and ev['returning']['receipt']==0,ev
 assert ev['returning']['npc']['d']>62,ev
 if mode=='red':
  assert 'Harita hedefine ulaşıldı' in (ev['returning']['toast']+ev['returning']['log']),ev
  assert '3/3' not in ev['returning']['desc'],ev
 if mode=='green':
  assert 'Harita hedefine ulaşıldı' not in (ev['returning']['toast']+ev['returning']['log']),ev
  assert ev['returning']['desc']=='Teslim: Otacı Lin · 3/3',ev
 track.tap();ev['returnPaused']=get();p.wait_for_timeout(400)
 if mode=='green':assert ev['returnPaused']['desc']=='Teslim: Otacı Lin · 3/3',ev
 assert ev['returnPaused']['manual'] and ev['returnPaused']['pos']==get()['pos'],ev
 track.tap()
 p.wait_for_function("()=>state.sq.moss.st==='done'&&window.__km325LastReward?.id==='side327-moss'",timeout=24000)
 ev['paid']=get();assert ev['paid']['npc']['d']<=62 and ev['paid']['receipt']==1 and ev['paid']['coins']-ev['initial']['coins']==70,ev
 assert ev['paid']['status']=='done' and ev['paid']['reward']['id']=='side327-moss',ev
 p.screenshot(path=out/'03-reward.jpg',quality=86)
 p.locator('#km325RewardOk').tap()
 p.reload();p.locator('#km3114Start').tap();ev['postReload']=get()
 assert ev['postReload']['receipt']==1 and ev['postReload']['coins']==ev['paid']['coins'] and ev['postReload']['status']=='done',ev
 assert not errors,errors
 ev['errors']=errors;ev['width']=width;ev['mode']=mode
 (out/'kanit.json').write_text(json.dumps(ev,ensure_ascii=False,indent=2)+'\n')
 print(width,'OK',ev['paused']['button'],ev['returning']['npc'],ev['paid']['coins']-ev['initial']['coins'],ev['paid']['receipt'])
 b.close()
