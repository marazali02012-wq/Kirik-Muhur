"""Controlled mission-13 bridge -> 2 wolves -> NPC -> one reward -> reopen."""
import json, os, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
src,w,out=Path(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
r={'width':w,'errors':[],'trace':[],'passed':False}
state_read="""()=>({m:state.missionIndex,phase:state.questPhase,zone:state.zone,
 kills:state.missionKills,rc:[...state.questRewards],coins:state.coins,level:state.level,
 track:$('trackBtn').textContent,auto:state.autoPath,x:Math.round(state.player.x),y:Math.round(state.player.y)})"""
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':w,'height':915 if w==412 else 800},has_touch=True,is_mobile=True)
 t=c.new_page();t.on('pageerror',lambda e:r['errors'].append(str(e)))
 def boot():
  t.goto(src.resolve().as_uri());t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  t.locator('#km3114Start').tap()
  for _ in range(6):
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
   t.wait_for_timeout(200)
  t.wait_for_function("state.mode==='game'",timeout=30000)
 def snap():return t.evaluate(state_read)
 try:
  boot()
  r['fixture']=t.evaluate("""()=>{closeModal();stopMissionMovement();
   state.missionIndex=13;state.questPhase='hunt';state.missionKills=0;state.level=11;state.xp=0;
   state.questRewards=[...Array.from({length:13},(_,i)=>'mission-'+i),'lv335-5','lv335-10'];
   state.km3125Side=null;state.km3130Train=false;state.manual156=false;state.introRouting=false;state.pet=false;state.skillAuto=[];
   enterZone('forest',553,605);stopMissionMovement();
   const p=state.player;p.hp=p.maxHp=391;p.attack=100;p.def=25;
   const es=state.enemies.filter(x=>x.type==='thorn').slice(0,2);if(es.length!==2)throw Error('need two wolves');
   [[700,660],[810,650]].forEach(([x,y],i)=>{const e=es[i];e.x=x;e.y=y;e.speed=0;e.hp=210;
      if(blocked('forest',x,y))throw Error('bad fixture location');});
   state.enemies=es;state.autoPath=true;state.autoBattle=true;state.navDelay=0;syncUI();
   return {enemyIds:es.map(e=>e.id),gate:km3130Gate(),mission:missionInfo(),power:km324Power()};
  }""")
  assert r['fixture']['gate'] is None,r['fixture']
  r['before']=snap()
  deadline=time.monotonic()+55; last=None
  while time.monotonic()<deadline:
   s=snap(); k=(s['m'],s['kills'],s['phase'],s['zone'])
   if last!=k:r['trace'].append(s);last=k
   if s['m']==14:break
   t.wait_for_timeout(140)
  r['delivered']=snap()
  assert r['delivered']['m']==14 and r['delivered']['rc'].count('mission-13')==1,r['delivered']
  assert any(s['kills']==1 for s in r['trace']) and any(s['phase']=='return' and s['kills']==2 for s in r['trace']),r['trace']
  assert [x for x in r['delivered']['rc'] if x not in r['before']['rc']]==['mission-13'],(r['delivered'],r['before'])
  assert r['delivered']['zone']==r['fixture']['mission']['returnZone'],r['delivered']
  t.screenshot(path=out/'delivery.jpg',quality=82)
  t.wait_for_timeout(1800);t.goto('about:blank');boot();r['reload']=snap()
  assert all(r['reload'][k]==r['delivered'][k] for k in ['m','rc','coins','level']),r
  assert not r['errors'],r['errors']
  t.screenshot(path=out/'reopen.jpg',quality=82)
  r['passed']=True
 except Exception as e:
  r['failure']=repr(e)
  try:r['failure_state']=snap();t.screenshot(path=out/'failure.jpg',quality=82)
  except Exception:pass
 finally:b.close()
(out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:r.get(k) for k in ['width','passed','trace','reload','failure','errors']},ensure_ascii=False),flush=True)
sys.exit(not r['passed'])
