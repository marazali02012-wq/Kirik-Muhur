"""Normal manual route still confirms arrival in real world-map UI."""
from pathlib import Path
import json,sys
from playwright.sync_api import sync_playwright
html,seed,out=map(Path,sys.argv[1:4]);data=json.loads(seed.read_text())
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':393,'height':852},has_touch=True,is_mobile=True)
 c.add_init_script("try{const k="+json.dumps(data['key'])+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(data['save'])+");}catch(e){}")
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').tap()
 p.evaluate("""()=>{state.km3130Train=false;state.manual156=true;state.autoPath=false;state.autoBattle=false;
 state.km3125Side=null;enterZone('forest',257,447);state.player.x=257;state.player.y=447;
 state.player.hp=state.player.maxHp;state.mapRoute=null;moveTarget=null;path=[];syncUI();}""")
 p.locator('#mapBtn').tap();p.locator('[data-world-zone="forest"]').tap();p.locator('[data-map-point="herbalist"]').tap();p.locator('#worldGo').tap()
 p.wait_for_function("()=>$('battleLogBody').textContent.includes('Harita hedefine ulaşıldı')",timeout=14000)
 r=p.evaluate("""()=>({manual:km3156Manual(),side:state.km3125Side,route:state.mapRoute,zone:state.zone,d:dist(state.player,{x:300,y:340}),toast:$('toast').textContent})""")
 assert r['side'] is None and r['route'] is None and r['d']<48 and not errors,(r,errors)
 out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print("manual map OK",r)
 b.close()
