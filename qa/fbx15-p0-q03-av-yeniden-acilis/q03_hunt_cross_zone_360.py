"""An active hunt still walks across the world gate, then targets a living enemy."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
html,seed,out=map(Path,sys.argv[1:4]);data=json.loads(seed.read_text())
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':360,'height':800},is_mobile=True,has_touch=True)
 c.add_init_script("try{let k="+json.dumps(data['key'])+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(data['save'])+");}catch(e){}")
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').tap()
 p.evaluate("""()=>{state.manual156=true;state.km3130Train=false;state.autoPath=false;state.autoBattle=false;state.pet=false;
 state.km3125Side='pack';state.sq.pack={st:'active',n:1};state.questRewards=state.questRewards.filter(x=>x!=='side327-pack');
 enterZone('village',1060,640);state.player.x=1060;state.player.y=640;state.player.hp=state.player.maxHp;
 state.mapRoute=null;moveTarget=null;path=[];state.targetId=null;syncUI();}""")
 read="""()=>({zone:state.zone,x:state.player.x,y:state.player.y,route:state.mapRoute,side:state.km3125Side,
 target:km3140Target(),enemy:state.enemies.find(e=>e.id===state.targetId&&!e.dead)?.type,lock:state.targetId,n:state.sq.pack.n})"""
 p.locator('#trackBtn').tap();start=p.evaluate(read)
 assert start['zone']=='village' and start['route']['id']=='sq-pack' and start['route']['zone']=='forest',start
 p.wait_for_function("()=>state.zone==='forest'&&!state.mapRoute&&state.enemies.some(e=>e.id===state.targetId&&!e.dead&&e.type==='thorn')",timeout=22000)
 after=p.evaluate(read)
 assert after['side']=='pack' and after['n']==1 and after['enemy']=='thorn' and not errors,(after,errors)
 out.write_text(json.dumps({'village':start,'forest':after,'errors':errors},ensure_ascii=False,indent=2)+'\n')
 print('cross-zone OK',start['zone'],after['zone'],after['lock'])
 b.close()
