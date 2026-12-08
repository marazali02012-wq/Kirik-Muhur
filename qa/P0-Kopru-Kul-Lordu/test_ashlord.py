"""P0 controlled Ash Lord regression against the exact bridge test candidate."""
import json, os, sys, time, hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
src=Path(sys.argv[1]).resolve()
width=int(sys.argv[2])
out=Path(sys.argv[3])
out.mkdir(parents=True,exist_ok=True)
r={'width':width,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'trace':[],'errors':[],'passed':False}
assert r['source_sha256']=='b1235418ac5e30f4c4d3f908aead05298e3685c5ae1b503f848c4b99974f3b47'
READ="""()=>({m:state.missionIndex, phase:state.questPhase, zone:state.zone, gold:state.coins, receipt:state.questRewards.filter(v=>v==='mission-15').length, kills:state.missionKills, hp:Math.round(state.player.hp), mode:state.mode, pos:[Math.round(state.player.x),Math.round(state.player.y)], move:moveTarget, auto:state.autoPath, intro:state.introRouting, track:$('trackBtn').textContent, reward:km325RewardOpen, popup:document.querySelector('#modalBody h2')?.textContent??'', bosses:state.enemies.filter(e=>e.boss).map(e=>({id:e.id,type:e.type,hp:Math.round(e.hp),maxHp:e.maxHp,dead:!!e.dead}))})"""
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':width,'height':{360:800,412:915}[width]},has_touch=True,is_mobile=True)
 t=c.new_page();t.on('pageerror',lambda e:r['errors'].append(str(e)))
 def boot():
  t.goto(src.as_uri())
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  t.locator('#km3114Start').tap()
  for _ in range(6):
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
   t.wait_for_timeout(180)
  t.wait_for_function("state.mode==='game'",timeout=20000)
 def snap():return t.evaluate(READ)
 try:
  boot()
  r['fixture']=t.evaluate("""(WIDTH_FOR_FIXTURE)=>{closeModal();stopMissionMovement();
   state.classId='guardian';state.gender='m';state.missionIndex=15;state.questPhase='ready';state.missionKills=0;state.level=11;state.xp=0;state.coins=4042;
   state.questRewards=[...Array.from({length:15},(_,i)=>'mission-'+i),'lv335-5','lv335-10','side324-regions','side324-shadows'];
   state.km3125Side=null;state.km3130Train=false;state.manual156=false;state.introRouting=false;state.pet=false;state.skillAuto=[];
   if(WIDTH_FOR_FIXTURE===360){enterZone('arena',712,330)}else{enterZone('ashpass',940,755)};stopMissionMovement();state.autoBattle=true;state.paused=false;
   const p=state.player;p.hp=p.maxHp=550;p.attack=210;p.def=28;syncUI();
   return {stats:{hp:p.hp,attack:p.attack,def:p.def},mission:missionInfo(),gate:km3130Gate()};
  }""",width)
  r['before']=snap()
  assert r['fixture']['mission']['id']=='ashlord' and r['fixture']['gate'] is None and r['before']['receipt']==0 and sum(x['type']=='ashlord' and not x['dead'] for x in r['before']['bosses'])<=1,r
  if not(r['before']['auto'] or r['before']['intro']):t.locator('#trackBtn').tap()
  prev=None
  for _ in range(450):
   a=snap()
   key=(a['m'],a['phase'],a['gold'],[(x['id'],x['hp'],x['dead']) for x in a['bosses']])
   if key!=prev:
    r['trace'].append(a);prev=key;print(key,flush=True)
   if not (out/'01-fight.jpg').exists() and any(x['type']=='ashlord' and not x['dead'] for x in a['bosses']):
    t.screenshot(path=out/'01-fight.jpg',quality=78)
   if a['m']>=16 or a['mode']=='dead':break
   t.wait_for_timeout(140)
  r['delivered']=snap()
  t.screenshot(path=out/'02-end.jpg',quality=78)
  all_boss=[x for a in r['trace'] if a['zone']=='ashpass' for x in a['bosses']]
  ash=[x for x in all_boss if x['type']=='ashlord']
  assert ash and {x['id'] for x in ash}=={'ashlord1'},r
  assert any(x['hp']>0 and not x['dead'] for x in ash) and any(x['dead'] and x['hp']<=0 for x in ash),r
  assert all(sum(not x['dead'] for x in a['bosses'])<=1 for a in r['trace'] if a['zone']=='ashpass'),r
  assert r['delivered']['m']==16 and r['delivered']['receipt']==1 and r['delivered']['gold']-r['before']['gold']==320,r
  t.wait_for_timeout(6800)
  r['reloads']=[]
  for _ in range(2):
   t.goto('about:blank');boot();a=snap();r['reloads'].append(a)
   assert (a['m'],a['receipt'],a['gold'])==(16,1,r['delivered']['gold']) and not any(x['type']=='ashlord' and not x['dead'] for x in a['bosses']),r
  assert not r['errors'],r
  r['passed']=True
 finally:
  (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  b.close()
