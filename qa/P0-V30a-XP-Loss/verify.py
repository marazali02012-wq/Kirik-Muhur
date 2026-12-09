"""Exact V30a: natural XP-dungeon defeat then real terminal return from an isolated paused-side-quest checkpoint."""
import hashlib,json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
w=int(sys.argv[1]); root=Path.cwd(); html=root/'index.html'; out=root/str(w);out.mkdir(exist_ok=True)
sha=hashlib.sha256(html.read_bytes()).hexdigest()
assert sha=='a0e23986ffbbaef865fb95532195668046a86688256bd9509dd62578d91b3350'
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
  return p.evaluate("""()=>({zone:state.zone,m:state.missionIndex,xp:state.xp,lv:state.level,gold:state.coins,receipts:[...state.questRewards],side:state.km3125Side,sideN:state.sq.moss?.n,manual:km3156Manual(),rights:km3102Access(KM3132_XPD).remaining,run:km388Run?.status??null,resume:!!state.resume1105})""")
 try:
  p.goto(html.as_uri());enter()
  assert p.evaluate("""async()=>{const e=KM326_NPCS.village.find(n=>n.id==='elder');enterZone('village',e.x,e.y);state.missionIndex=9;state.questRewards=Array.from({length:9},(_,i)=>'mission-'+i);state.questRewards.push('lv335-5');state.level=9;state.xp=50;state.km3125Side='moss';state.sq.moss={st:'active',n:1};state.km3130Train=false;state.autoPath=false;state.autoBattle=false;state.manual156=true;delete state.bossLife.xp_dungeon;return await km390Checkpoint()}""")
  base=proof['base']=read();assert base['rights']==2 and base['manual'] and base['sideN']==1,base
  p.locator('#km3106DungeonBtn').click();p.locator('[data-km3124-id="xpdungeon"]:visible').first.click();proof["detail"]=p.locator("#modalBody").inner_text();proof["access"]=p.evaluate("km3102Access(KM3132_XPD)");p.locator("#km3132Enter:visible").click(timeout=4000)
  p.wait_for_function("km388Run?.def.kind==='xpdungeon'&&km388Run.status==='active'")
  proof['inside']=read()
  p.wait_for_function("km388Run?.status && km388Run.status!=='active'",timeout=210000)
  terminal=proof['terminal']=p.evaluate("""()=>({status:km388Run.status,wave:km388Run.wave,reward:km388Run.reward??null})""")
  print('terminal',terminal,flush=True)
  assert terminal['status']=='lost',terminal
  if not p.locator('#km3132Exit:visible').is_visible():p.locator('#trackBtn:visible').click()
  exit=p.locator('#km3132Exit:visible')
  proof['screen']=p.locator('#modalBody').inner_text()
  assert 'YENİLGİ' in proof['screen'] and 'İÇERİK MENÜSÜNE DÖN' in exit.inner_text(),proof
  p.screenshot(path=out/'defeat.jpg',quality=82);exit.click()
  if p.locator('#km3122Close:visible').first.is_visible():p.locator('#km3122Close:visible').first.click()
  p.wait_for_function("!km388Run&&!km328Writing&&!km390Entering")
  expected={**base,'rights':1};post=proof['post']=read();assert post==expected,(expected,post)
  p.screenshot(path=out/'returned.jpg',quality=82)
  proof['reopens']=[]
  for _ in range(2):
   p.reload();enter();r=read();proof['reopens'].append(r);assert r==post,(post,r)
  assert not errors,errors
  proof['passed']=True
 finally:
  proof['errors']=errors;(out/'evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));b.close()
