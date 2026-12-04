"""Actual world map UI; failed route must leave active side tracking untouched."""
from pathlib import Path
import json,sys
from playwright.sync_api import sync_playwright
html,seed,out=map(Path,sys.argv[1:4]); mode=sys.argv[4];width=int(sys.argv[5]) if len(sys.argv)>5 else 393;out.mkdir(parents=True,exist_ok=True)
s=json.loads(seed.read_text()); key=s['key']; save=s['save']
R="""()=>({zone:state.zone,mission:state.missionIndex,side:state.km3125Side,moss:state.sq.moss??null,
  coins:state.coins,manual:km3156Manual(),train:!!state.km3130Train,route:state.mapRoute?{zone:state.mapRoute.zone,id:state.mapRoute.id,x:state.mapRoute.x,y:state.mapRoute.y}:null,
  target:km3140Target(),label:$('trackBtn').textContent,gate:km3130Gate(),locked:!km326Unlocked('mistvale')})"""
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox']);c=b.new_context(offline=True,viewport={'width':width,'height':800 if width==360 else 852},has_touch=True,is_mobile=True)
 c.add_init_script("try{const k="+json.dumps(key)+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(save)+");}catch(e){}")
 p=c.new_page();errors=[];p.on('pageerror',lambda x:errors.append(str(x)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').click()
 p.evaluate("""()=>{state.km3130Train=false;state.manual156=true;state.autoPath=false;state.autoBattle=false;state.km3125Side='moss';
  state.sq.moss={st:'active',n:1};state.questRewards=state.questRewards.filter(x=>x!=='side327-moss');
  enterZone('forest',257,447);state.player.x=257;state.player.y=447;state.player.hp=state.player.maxHp;
  state.mapRoute=null;moveTarget=null;path=[];syncUI();if(!save(false,null,true))throw Error('Fixture not saved');}""")
 before=p.evaluate(R);assert before['side']=='moss' and before['locked'] and before['moss']['n']==1 and before['manual'] and before['target']=={'zone':'forest','x':980,'y':560},before
 def map_open():p.locator('#mapBtn').click();p.locator('#worldScene').wait_for()
 def marker():
  m=p.locator('.km3140maptarget:visible')
  return m.first.evaluate("el=>({x:Math.round(parseFloat(el.style.left)*W/100),y:Math.round(parseFloat(el.style.top)*H/100)})") if m.count() else None
 map_open();first=marker();assert first=={'x':980,'y':560},first
 p.locator('[data-world-zone="mistvale"]').click()
 assert 'KİLİTLİ' in p.locator('[data-world-zone="mistvale"]').inner_text() and marker() is None
 p.locator('#worldGo').click();attempt=p.evaluate(R)
 assert p.locator('#worldScene').is_visible() and attempt['zone']=='forest' and attempt['route'] is None,attempt
 p.screenshot(path=out/'locked-attempt.jpg',quality=86)
 p.locator('[data-world-zone="forest"]').click()
 after_marker=marker();p.screenshot(path=out/'returned-map.jpg',quality=86)
 p.locator('#worldClose').click();returned=p.evaluate(R)
 p.reload();p.locator('#km3114Start').click();rest=p.evaluate(R)
 if mode=='red':assert attempt['side'] is None and after_marker is None and rest['side'] is None,(attempt,after_marker,rest)
 elif mode=='green':
  for d in (attempt,returned,rest):
   assert all(before[k]==d[k] for k in ('zone','mission','side','moss','coins','manual','route','target')),d
  assert after_marker==first,(after_marker,first)
 else:raise AssertionError(mode)
 # The valid manual route must remain functionally available and avoid falsely changing the quest count.
 map_open()
 options=p.locator('#worldScene [data-map-point]').evaluate_all("xs=>xs.map(x=>({id:x.dataset.mapPoint,l:x.getAttribute('aria-label')}))")
 valid=p.evaluate("""()=>{const p=state.player,f=WORLD_GRAPH.forest.points;return f.slice().sort((a,b)=>dist(b,p)-dist(a,p))[0].id;}""")
 assert any(x['id']==valid for x in options),options
 p.locator(f'[data-map-point="{valid}"]').click()
 p.locator('#worldGo').click();manual=p.evaluate(R)
 assert manual['moss']['n']==1 and manual['side'] is None and manual['route'] and manual['route']['id']==valid,manual
 assert not errors,errors
 proof={'mode':mode,'first':before,'actualMarker':first,'rejected':attempt,'markerAfterFailure':after_marker,'afterClosing':returned,'reloaded':rest,'validRoute':manual,'errors':errors}
 (out/'kanit.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
 print({'mode':mode,'firstMark':first,'sideAfterLocked':attempt['side'],'resumedSide':rest['side'],'validWaypoint':manual['route']['id']})
 b.close()
