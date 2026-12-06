"""Test real Chromium touch suspension, replaying an isolated side route."""
from pathlib import Path
import json,math,sys
from playwright.sync_api import sync_playwright
html,seed,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
s=json.loads(seed.read_text());key=s['key'];save=s['save']
R="""()=>({zone:state.zone,xy:[Math.round(state.player.x),Math.round(state.player.y)],side:state.km3125Side,moss:state.sq.moss??null,
 gold:state.coins,m:state.missionIndex,manual:km3156Manual(),path:state.autoPath,battle:state.autoBattle,held:km3136Held(),shown:!$('km3136Stick').hidden,
 action:$('trackBtn').dataset.questAction??null,label:$('trackBtn').textContent,route:state.mapRoute?{zone:state.mapRoute.zone,x:state.mapRoute.x,y:state.mapRoute.y}:null,
 target:moveTarget?{x:Math.round(moveTarget.x),y:Math.round(moveTarget.y)}:null})"""
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':393,'height':852},has_touch=True,is_mobile=True)
 c.add_init_script("try {const k="+json.dumps(key)+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(save)+");}catch(e){}")
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));proof={}
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').click()
 p.evaluate("""()=>{state.km3125Side=null;state.manual156=false;state.autoPath=false;state.autoBattle=false;state.km3130Train=false;
   state.sq.moss={st:'active',n:1};state.questRewards=state.questRewards.filter(v=>v!=='side327-moss');
   enterZone('forest',257,447);state.player.x=257;state.player.y=447;state.player.hp=state.player.maxHp;state.navDelay=0;moveTarget=null;path=[];syncUI();
 }""")
 p.locator('#trackBtn').click();p.locator('#km324Quest:visible').click()
 p.locator('button[data-qtab="1"]:visible').click();p.locator('button[data-sq-route="moss"]:visible').click()
 p.wait_for_function("()=>state.km3125Side==='moss'&&$('trackBtn').dataset.questAction==='pause'&&!!moveTarget",timeout=6000)
 active=p.evaluate(R);assert active['moss']=={'st':'active','n':1} and not active['manual'],active
 session=c.new_cdp_session(p)
 def finger(kind,x=0,y=0):session.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[] if kind=='touchEnd' else [{'x':x,'y':y,'id':1}]})
 finger('touchStart',180,640)
 p.wait_for_function("()=>km3156Manual()&&km3136Held()&&$('trackBtn').dataset.questAction==='resume'",timeout=3500)
 halted=p.evaluate(R)
 assert halted['manual'] and halted['held'] and halted['shown'] and not halted['battle'] and not halted['path'] and halted['route'] is None and halted['target'] is None,halted
 p.screenshot(path=out/'touch-halted.jpg',quality=86)
 finger('touchMove',218,603);p.wait_for_timeout(400)
 moved=p.evaluate(R);assert math.dist(halted['xy'],moved['xy'])>=8 and moved['moss']==halted['moss'],(halted,moved)
 finger('touchEnd');p.wait_for_function("()=>!km3136Held()")
 released=p.evaluate(R);p.wait_for_timeout(360);still=p.evaluate(R)
 assert released['manual'] and not released['shown'] and still['xy']==released['xy'] and still['moss']==active['moss'],(released,still)
 p.reload();p.locator('#km3114Start').click();rest=p.evaluate(R)
 assert rest['manual'] and not rest['held'] and rest['action']=='resume' and rest['moss']==still['moss'] and rest['side']=='moss' and rest['gold']==active['gold'],rest
 p.screenshot(path=out/'reload-paused.jpg',quality=84)
 p.locator('#trackBtn').click();p.wait_for_function("()=>!km3156Manual()&&$('trackBtn').dataset.questAction==='pause'",timeout=5000)
 go=p.evaluate(R)
 p.wait_for_function("()=>state.sq.moss?.n>=2",timeout=22000);second=p.evaluate(R);target={'x':980,'y':560}
 assert math.hypot(second['xy'][0]-target['x'],second['xy'][1]-target['y'])<62 and second['moss']['n']==2 and not errors,(second,errors)
 p.screenshot(path=out/'second-target.jpg',quality=85)
 proof={'tracked':active,'touchStart':halted,'touchMove':moved,'released':released,'stationary':still,'reopened':rest,'resumed':go,'secondTarget':second,'expectedPoint':target,'errors':errors}
 (out/'kanit.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
 print({'stoppedOnStart':halted['manual'],'moved':round(math.dist(halted['xy'],moved['xy']),1),'keptAfterReload':rest['manual'],'advanced':second['moss']['n']})
 b.close()
