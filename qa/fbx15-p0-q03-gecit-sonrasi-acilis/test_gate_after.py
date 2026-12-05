"""Real Chromium: cross the town gate, then close/reopen with the same profile."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,math,hashlib
H,S,O=map(Path,sys.argv[1:4]);w=int(sys.argv[4]); mode=sys.argv[5]; O.mkdir(parents=True,exist_ok=True)
d=json.loads(S.read_text());key=d['key'];seed=d['save']
assert hashlib.sha256(H.read_bytes()).hexdigest()=='36da3e8bff08d877dbe65d6ee380d459ee9a5f9de7ba02152494752b432888d7'
read="""()=>{const s=JSON.parse(localStorage.getItem(SAVE_V32));return {zone:state.zone,x:state.player.x,y:state.player.y,
 side:state.km3125Side,n:state.sq.pack?.n,manual:km3156Manual(),battle:state.autoBattle,move:!!moveTarget,
 lock:state.targetId,b:state.enemies.find(e=>e.id===state.targetId&&!e.dead)?.type,
 coins:state.coins,xp:state.xp,receipt:state.questRewards.filter(r=>r==='side327-pack').length,
 btn:$('trackBtn').textContent,save:{zone:s.zone,x:s.x,y:s.y,side:s.track140,n:s.sq.pack?.n,coins:s.coins,xp:s.xp,manual:s.manual156}}}"""
with sync_playwright() as g:
 br=g.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=br.new_context(offline=True,viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True)
 c.add_init_script("try{let k="+json.dumps(key)+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(seed)+");}catch(e){}")
 errors=[]
 def op():
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto(H.resolve().as_uri());p.locator('#km3114Start').tap();return p
 p=op()
 p.evaluate("""()=>{state.km3130Train=false;state.manual156=true;state.autoPath=false;state.autoBattle=false;
 state.pet=false;state.skillAuto=[]; state.km3125Side='pack';state.sq.pack={st:'active',n:1};
 state.questRewards=state.questRewards.filter(r=>r!=='side327-pack');
 enterZone('village',1055,640);state.player.x=1055;state.player.y=640;state.player.hp=state.player.maxHp;
 state.mapRoute=null;moveTarget=null;path=[];state.targetId=null;syncUI();if(!save(false,null,true))throw Error('seed not stored');}""")
 start=p.evaluate(read)
 p.locator('#trackBtn').tap()
 p.wait_for_function("()=>state.zone==='forest'&&JSON.parse(localStorage.getItem(SAVE_V32)).zone==='forest'",timeout=15000)
 atGate=p.evaluate(read)
 assert atGate['zone']==atGate['save']['zone']=='forest' and atGate['save']['side']=='pack' and atGate['save']['n']==1,atGate
 assert atGate['x']<340 and atGate['coins']==start['coins'] and atGate['xp']==start['xp'] and atGate['receipt']==0,atGate
 if mode=='paused':
  p.wait_for_function("()=>$('trackBtn').textContent.includes('DURDUR')",timeout=5000)
  p.locator('#trackBtn').tap()
 closing=p.evaluate(read)
 assert closing['manual']==(mode=='paused') and closing['save']['zone']=='forest', closing
 p.close();p=op();back=p.evaluate(read)
 assert back['zone']==back['save']['zone']=='forest' and back['side']=='pack' and back['receipt']==0 and back['n']==1,back
 assert back['coins']==start['coins'] and back['xp']==start['xp'] and back['manual']==(mode=='paused'),back
 assert math.hypot(back['x']-closing['x'],back['y']-closing['y'])<45,(closing,back)
 if mode=='paused':
  p.wait_for_timeout(500);still=p.evaluate(read)
  assert still['x']==back['x'] and still['y']==back['y'] and not still['battle'] and still['lock'] is None,still
  p.screenshot(path=O/'01-reopened.jpg',quality=86);p.locator('#trackBtn').tap()
 else:p.screenshot(path=O/'01-reopened.jpg',quality=86)
 p.wait_for_function("()=>state.zone==='forest'&&state.km3125Side==='pack'&&!state.mapRoute&&state.enemies.some(e=>e.id===state.targetId&&!e.dead&&e.type==='thorn')&&$('trackBtn').textContent.includes('DURDUR')",timeout=10000)
 p.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
 after=p.evaluate(read);assert after['n']==1 and after['receipt']==0 and after['coins']==start['coins'] and not errors,(after,errors)
 p.screenshot(path=O/'02-resumed.jpg',quality=86)
 (O/'proof.json').write_text(json.dumps({'width':w,'mode':mode,'start':start,'atGate':atGate,'closing':closing,'back':back,'after':after,'errors':errors},ensure_ascii=False,indent=2)+'\n')
 print(w,mode,atGate['save'],back['zone'],after['lock'])
 br.close()
