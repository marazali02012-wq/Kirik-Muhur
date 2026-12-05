"""Q03: quit game after an injected hidden signal near a boundary and reopen."""
from pathlib import Path
import time,json,sys
from playwright.sync_api import sync_playwright
html,seed,out=map(Path,sys.argv[1:4]);mode=sys.argv[4];width=int(sys.argv[5]);base=json.loads(seed.read_text())
assert mode in ('active','paused')
out.mkdir(parents=True,exist_ok=True)
snap="""()=>({zone:state.zone,x:state.player.x,y:state.player.y,track:state.km3125Side,
 route:state.mapRoute?{...state.mapRoute}:null,target:state.targetId,manual:km3156Manual(),
 battle:state.autoBattle,n:state.sq.pack.n,coins:state.coins,receipt:state.questRewards.filter(x=>x==='side327-pack').length,
 moving:!!moveTarget,vis:document.visibilityState,btn:$('trackBtn').textContent})"""
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':width,'height':800 if width==360 else 852},has_touch=True,is_mobile=True)
 c.add_init_script("try{const k="+json.dumps(base['key'])+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(base['save'])+");}catch(e){}")
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').tap()
 p.evaluate("""s=>{state.km3130Train=false;state.manual156=true;state.autoPath=false;state.autoBattle=false;state.pet=false;state.skillAuto=[];
 state.km3125Side='pack';state.sq.pack={st:'active',n:1};state.questRewards=state.questRewards.filter(x=>x!=='side327-pack');
 enterZone('village',980,640);state.player.x=980;state.player.y=640;state.player.hp=state.player.maxHp;
 state.mapRoute=null;moveTarget=null;path=[];state.targetId=null;syncUI();if(!save(false,null,true))throw Error('fixture save failed');
 const read=eval(s);window.__life=[];
 for(const name of ['visibilitychange','freeze','resume'])document.addEventListener(name,()=>{
   const data=JSON.parse(localStorage.getItem(SAVE_V32));
   window.__life.push({name,t:Date.now(),...read(),saved:{x:data.x,y:data.y,zone:data.zone,track:data.track140,n:data.sq.pack.n,manual:data.manual156,coins:data.coins,at:data.savedAt}});
 });
 }""",snap)
 client=c.new_cdp_session(p);track=p.locator('#trackBtn');track.tap()
 p.wait_for_function("()=>state.player.x>=1015&&state.player.x<1140&&state.zone==='village'&&state.mapRoute?.zone==='forest'&&!!moveTarget&&$('trackBtn').textContent.includes('DURDUR')",timeout=8000)
 if mode=='paused':track.tap()
 pref=p.evaluate(snap)
 assert pref['zone']=='village' and pref['n']==1 and pref['track']=='pack' and pref['vis']=='visible',pref
 assert pref['manual']==(mode=='paused'),pref
 p.evaluate("()=>{Object.defineProperty(document,'visibilityState',{configurable:true,value:'hidden'});document.dispatchEvent(new Event('visibilitychange'))}")
 frozen=p.evaluate(snap)
 time.sleep(1.1)
 resumed=p.evaluate(snap)
 life=p.evaluate("()=>window.__life")
 assert len(life)==1 and frozen['vis']==resumed['vis']=='hidden',life
 assert frozen['x']==resumed['x'] and frozen['y']==resumed['y'],life
 saved=life[0]['saved']
 assert (saved['zone'],saved['track'],saved['n'],saved['manual'])==('village','pack',1,mode=='paused'),life
 assert saved['x']==round(frozen['x']) and saved['y']==round(frozen['y']),life
 # Close the real document without injecting a visible event or relying on pagehide.
 p.close();p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').tap()
 back=p.evaluate(snap)
 assert back['zone']=='village' and back['track']=='pack' and back['n']==1 and back['receipt']==0 and back['manual']==(mode=='paused'),back
 assert 0<=back['x']-saved['x']<=36 and abs(back['y']-saved['y'])<=12,back
 if mode=='paused':
  time.sleep(.45);still=p.evaluate(snap)
  assert still['x']==back['x'] and still['y']==back['y'] and still['manual'] and not still['battle'] and still['route'] is None,still
  p.screenshot(path=out/'01-visible.jpg',quality=86);p.locator('#trackBtn').tap()
 else:p.screenshot(path=out/'01-visible.jpg',quality=86)
 p.wait_for_function("()=>state.zone==='forest'&&state.km3125Side==='pack'&&!state.mapRoute&&state.enemies.some(e=>e.id===state.targetId&&e.type==='thorn'&&!e.dead)",timeout=18000)
 p.wait_for_function("()=>$('trackBtn').textContent.includes('DURDUR')",timeout=4000)
 p.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
 after=p.evaluate(snap)
 assert after['n']==1 and after['receipt']==0 and after['coins']==pref['coins'] and not errors,(after,errors)
 p.screenshot(path=out/'02-forest.jpg',quality=86)
 (out/'kanit.json').write_text(json.dumps({'width':width,'mode':mode,'before':pref,'lifecycle':life,'hiddenStart':frozen,'hiddenEnd':resumed,'visible':back,'forest':after,'errors':errors},ensure_ascii=False,indent=2)+'\n')
 print(mode,width,[f"{x['name']}:{x['vis']}" for x in life],after['zone'],after['target'])
 b.close()
