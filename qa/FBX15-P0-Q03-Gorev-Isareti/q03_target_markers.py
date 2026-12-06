"""Exercise real minimap marker drawing with isolated progression and live-target fixtures."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
html,seed,out=map(Path,sys.argv[1:4]); mode=sys.argv[4]; vpw=int(sys.argv[5]) if len(sys.argv)>5 else 393; out.mkdir(parents=True,exist_ok=True)
s=json.loads(seed.read_text());key=s['key'];save=s['save'];assert key=='kirikMuhurQuestFlowV324Test'
M="""(()=>{const p=CanvasRenderingContext2D.prototype,f=p.strokeRect;
p.strokeRect=function(...v){if(this.canvas.id==='miniMapCanvas'&&this.strokeStyle==='#f7df8f')window.__q03Marker=v;return f.apply(this,v);};
const ft=p.fillText;p.fillText=function(txt,x,y,...rest){if(this.canvas.id==='game'&&txt==='?'){const q=window.__q03WorldNpcMarkers||(window.__q03WorldNpcMarkers=[]);q.push({x,y});if(q.length>16)q.shift();}return ft.call(this,txt,x,y,...rest);};
})()"""
S="""()=>{window.__q03Marker=null;paintMiniMap();return {zone:state.zone,idx:state.missionIndex,stage:state.questPhase,gate:km3130Gate(),side:state.km3125Side,
 manual:km3156Manual(),gold:state.coins,progress:state.missionKills,moss:state.sq.moss??null,active:state.targetId??null,
 marker:window.__q03Marker,target:km3140Target(),worldSize:[W,H]}}"""
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':vpw,'height':800 if vpw==360 else 852},has_touch=True,is_mobile=True)
 c.add_init_script("try{const k="+json.dumps(key)+";if(location.protocol==='file:'&&!localStorage.getItem(k))localStorage.setItem(k,"+json.dumps(save)+");}catch(e){}")
 c.add_init_script(M)
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(html.resolve().as_uri());p.locator('#km3114Start').click()
 def record(label):
  a=p.evaluate(S)
  if a['target'] and a['target']['zone']==a['zone']:
   g=a['target'];w,h=a['worldSize'];expected=[int(g['x']*128/w+.5)-5,int(g['y']*128/h+.5)-5,10,10]
   assert a['marker']==expected,(label,a,expected)
  else:assert a['marker'] is None,(label,a)
  return a
 def pose(z,x,y):
  p.evaluate("""([z,x,y])=>{state.km3125Side=null;state.km3130Train=false;state.manual156=true;state.autoPath=false;state.autoBattle=false;state.mapRoute=null;state.targetId=null;
   enterZone(z,x,y);state.player.x=x;state.player.y=y;state.player.hp=state.player.maxHp;syncUI();
  }""",[z,x,y])
 pose('village',550,560)
 lock=record('locked');assert lock['gate'] and lock['gate']['lv']==14 and lock['idx']==16,lock
 p.screenshot(path=out/'locked.jpg',quality=86)
 # Active side objective keeps its own marker even while main story is level-locked.
 pose('forest',257,447)
 sideExpected=p.evaluate("""()=>{state.km3125Side='moss';state.sq.moss={st:'active',n:1};state.questRewards=state.questRewards.filter(v=>v!=='side327-moss');
  syncUI();if(!save(false,null,true))throw Error('Fixture save');const n=KM327_SIDE.find(x=>x.id==='moss').points[1];return {zone:'forest',x:n.x,y:n.y}}""")
 side=record('side');assert side['gate'] and side['target']==sideExpected,side
 p.reload();p.locator('#km3114Start').click();resume=record('sideReload')
 assert resume['target']==sideExpected and resume['marker']==side['marker'] and resume['manual'] and resume['side']=='moss',resume
 p.screenshot(path=out/'side-reload.jpg',quality=83)
 npcExpected=p.evaluate("""()=>{state.sq.moss.n=3;window.__q03WorldNpcMarkers=[];syncUI();const q=KM327_SIDE.find(x=>x.id==='moss'),n=state.npcs.find(x=>x.id===q.npc);return {zone:q.zone,x:n.x,y:n.y,id:n.id,name:n.name}}""")
 turn=record('sideNpc'); assert turn['target']=={k:npcExpected[k] for k in ('zone','x','y')},(turn,npcExpected)
 p.wait_for_function("(id)=>{const r=km3172LabelRects.find(x=>x.id===id);return !!r&&!!window.__q03WorldNpcMarkers?.some(a=>Math.abs(a.x-r.x)<1&&Math.abs(a.y-r.y+15)<1);}",arg=npcExpected['id'],timeout=3000)
 npcWorld=p.evaluate("(id)=>{const r=km3172LabelRects.find(x=>x.id===id);return {label:r,mark:window.__q03WorldNpcMarkers.find(a=>Math.abs(a.x-r.x)<1&&Math.abs(a.y-r.y+15)<1)};}",npcExpected['id'])
 p.screenshot(path=out/'side-return.jpg',quality=83)
 pose('arena',800,800)
 collectTarget=p.evaluate("""()=>{state.missionIndex=6;state.quest=6;state.questPhase='hunt';state.missionKills=1;state.questRewards=state.questRewards.filter(id=>!id.startsWith('mission-')||Number(id.slice(8))<6);
  const m=missionInfo(),p=m.points[1];syncUI();return {zone:m.zone,x:p.x,y:p.y}}""")
 collect=record('mainCollect');assert collect['target']==collectTarget,collect
 deliverTarget=p.evaluate("""()=>{state.questPhase='return';state.missionKills=2;const m=missionInfo(),n=state.npcs.find(x=>x.id===m.returnNpc);syncUI();return {zone:m.returnZone,x:n.x,y:n.y}}""")
 deliver=record('mainNpc');assert deliver['target']==deliverTarget,deliver
 pose('forest',520,530)
 huntExpected=p.evaluate("""()=>{state.missionIndex=8;state.quest=8;state.questPhase='hunt';state.missionKills=0;state.questRewards=Array.from({length:8},(_,i)=>'mission-'+i);
  state.enemies=enemiesFor('forest');const a=state.enemies.filter(e=>e.type===missionInfo().id);if(a.length<2)throw Error('Need two valid hunt enemies for this fixture');
  a[0].dead=true;a[0].hp=0;const e=a[1];state.targetId=e.id;syncUI();return {zone:'forest',x:e.x,y:e.y,id:e.id,deadId:a[0].id}}""")
 hunt=record('huntLive'); p.screenshot(path=out/'hunt.jpg',quality=84)
 p.evaluate("()=>{for(const e of state.enemies.filter(e=>e.type===missionInfo().id)){e.dead=true;e.hp=0;}}")
 empty=record('huntEmpty')
 aligned=hunt['target']=={k:huntExpected[k] for k in ('zone','x','y')}
 assert not errors,errors
 if mode=='red':assert lock['target'] is not None and lock['marker'] is not None and not aligned and empty['marker'] is not None,(lock,hunt,huntExpected,empty)
 elif mode=='green':assert lock['target'] is None and lock['marker'] is None and aligned and empty['marker'] is None,(lock,hunt,huntExpected,empty)
 else:raise AssertionError(mode)
 extra={}
 if mode=='green':
  near=p.evaluate("""()=>{state.enemies=enemiesFor('forest');const selected=state.enemies.find(e=>!e.dead&&e.type!==missionInfo().id);
   state.targetId=selected?.id||'not-a-quest-target';
   const n=state.enemies.filter(e=>!e.dead&&e.type===missionInfo().id).sort((a,b)=>dist(a,state.player)-dist(b,state.player))[0];
   if(!n)throw Error('No matching target');return {zone:'forest',x:n.x,y:n.y};
  }""")
  other=record('ignoreUnrelatedSelectedEnemy');assert other['target']==near,other
  pose('arena',480,610)
  cross=record('crossZone');assert cross['marker'] is None and (cross['target'] or {}).get('zone')=='forest',cross
  extra.update(ignoreUnrelatedSelectedEnemy=other,crossZone=cross)
 x={'width':vpw,'extra':extra,'mode':mode,'locked':lock,'side':side,'sideReload':resume,'sideReturn':turn,'sideNpc':npcExpected,'sideNpcWorldMark':npcWorld,'mainCollect':collect,'mainReturn':deliver,'activeHunt':hunt,'expectedLive':huntExpected,'emptyHunt':empty,'errors':errors}
 (out/'kanit.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
 print({'lockedMarker':lock['marker'],'huntMarker':hunt['marker'],'matchesLive':aligned,'allDeadMarker':empty['marker'],'sideAfterReload':resume['target'],'deliveryNpc':npcExpected['name']})
 b.close()
