"""Exact V30a: normal XP-dungeon timed victory then real terminal return from an isolated paused-side-quest checkpoint."""
import hashlib,json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
w=int(sys.argv[1]); root=Path.cwd(); html=root/'index.html'; out=root/str(w);out.mkdir(exist_ok=True)
sha=hashlib.sha256(html.read_bytes()).hexdigest()
assert sha==os.environ['EXPECTED_HTML_SHA']
proof={'sha256':sha,'width':w};errors=[]
with sync_playwright() as api:
 b=api.chromium.launch_persistent_context(out/'profile',executable_path=os.environ.get('CHROME'),args=['--no-sandbox'],viewport={'width':w,'height':round(w*2.16)},has_touch=True,is_mobile=True,offline=True)
 p=b.pages[0];p.on('pageerror',lambda e:errors.append(str(e)))
 def enter():
  p.wait_for_function('km328Booted')
  p.locator('#km3114Start').click()
  for _ in range(4):
   p.wait_for_timeout(220)
   if p.locator('#km329Next').is_visible():p.locator('#km329Next').tap()
  p.wait_for_function("state.mode==='game'&&!km328Writing")
 def read():
  return p.evaluate("""()=>({zone:state.zone,m:state.missionIndex,xp:state.xp,lv:state.level,gold:state.coins,receipts:[...state.questRewards],side:state.km3125Side,sideN:state.sq.moss?.n,manual:km3156Manual(),rights:km3102Access(KM3132_XPD).remaining,run:km388Run?.status??null,resume:!!state.resume1105,wins:state.bossLife.xp_dungeon?.wins??0,gear:Object.values(state.equipment).filter(Boolean).sort()})""")
 try:
  p.goto(html.as_uri());enter()
  assert p.evaluate("""async()=>{const e=KM326_NPCS.village.find(n=>n.id==='elder');enterZone('village',e.x,e.y);state.missionIndex=9;state.questRewards=Array.from({length:9},(_,i)=>'mission-'+i);state.questRewards.push('lv335-5','lv335-10','lv335-15');state.level=29;for(const slot of KM332_SLOT_ORDER){const id=km332Make(slot,5,2);state.inv.push(id);state.equipment[slot]=id;if(!km209GemGear(state,slot))throw Error('Invalid fixture equipment: '+slot);}baseStats();state.xp=50;state.km3125Side='moss';state.sq.moss={st:'active',n:1};state.km3130Train=false;state.autoPath=false;state.autoBattle=false;state.manual156=true;delete state.bossLife.xp_dungeon;return await km390Checkpoint()}""")
  base=proof['base']=read();assert base['rights']==2 and base['manual'] and base['sideN']==1,base
  p.locator('#km3106DungeonBtn').click();p.locator('[data-km3124-id="xpdungeon"]:visible').first.click();proof["detail"]=p.locator("#modalBody").inner_text();proof["access"]=p.evaluate("km3102Access(KM3132_XPD)");p.locator("#km3132Enter:visible").click(timeout=4000)
  p.wait_for_function("km388Run?.def.kind==='xpdungeon'&&km388Run.status==='active'")
  proof['inside']=read()
  p.wait_for_function("km388Run?.wave>=4", timeout=60000)
  p.locator('#trackBtn:visible').tap()
  p.locator('#km3132Resume:visible').wait_for(timeout=5000)
  notes=p.locator('#modalBody').inner_text()
  status=p.evaluate("()=>({wave:km388Run.wave,defWaves:km388Run.def.waves,status:km388Run.status})")
  proof['pause']={'screen':notes,**status}
  p.screenshot(path=out/'pause.jpg',quality=82)
  print(proof['pause'],flush=True)
  assert status['status']=='active' and status['wave']>=4,proof
  assert ('Dalga '+str(status['wave'])+' · '+str(p.evaluate("km1106Kills(km388Run)"))+' öldürme') in notes,notes
  assert ('Dalga '+str(status['wave'])+'/3') not in notes,notes
  frozen=p.evaluate("()=>({left:km388Run.left,wave:km388Run.wave,kills:km1106Kills(km388Run)})")
  p.wait_for_timeout(1100)
  assert p.evaluate("()=>({left:km388Run.left,wave:km388Run.wave,kills:km1106Kills(km388Run)})")==frozen
  p.locator('#km3132Resume:visible').tap()
  p.wait_for_function("(x)=>km388Run.status==='active'&&km388Run.left<x.left-.6",arg=frozen)
  proof['resume']=p.evaluate("()=>({left:km388Run.left,wave:km388Run.wave,kills:km1106Kills(km388Run),rights:km3102Access(KM3132_XPD,km388Run.snapshot).remaining})")
  assert proof['resume']['rights']==1 and proof['resume']['kills']>=frozen['kills'] and not errors,proof
 finally:
  proof['errors']=errors;(out/'evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));b.close()
