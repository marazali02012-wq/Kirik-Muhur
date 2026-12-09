"""Exact V30a: normal XP-dungeon timed victory then real terminal return from an isolated paused-side-quest checkpoint."""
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
  return p.evaluate("""()=>({zone:state.zone,m:state.missionIndex,xp:state.xp,lv:state.level,gold:state.coins,receipts:[...state.questRewards],side:state.km3125Side,sideN:state.sq.moss?.n,manual:km3156Manual(),rights:km3102Access(KM3132_XPD).remaining,run:km388Run?.status??null,resume:!!state.resume1105,bank:state.cap106?.bank??0,wins:state.bossLife.xp_dungeon?.wins??0,gear:Object.values(state.equipment).filter(Boolean).sort()})""")
 try:
  p.goto(html.as_uri());enter()
  assert p.evaluate("""async()=>{const e=KM326_NPCS.village.find(n=>n.id==='elder');enterZone('village',e.x,e.y);state.missionIndex=9;state.questRewards=Array.from({length:9},(_,i)=>'mission-'+i);state.questRewards.push('lv335-5','lv335-10','lv335-15');state.level=29;for(const slot of KM332_SLOT_ORDER){const id=km332Make(slot,5,2);state.inv.push(id);state.equipment[slot]=id;if(!km209GemGear(state,slot))throw Error('Invalid fixture equipment: '+slot);}baseStats();state.xp=50;state.km3125Side='moss';state.sq.moss={st:'active',n:1};state.km3130Train=false;state.autoPath=false;state.autoBattle=false;state.manual156=true;delete state.bossLife.xp_dungeon;return await km390Checkpoint()}""")
  base=proof['base']=read();assert base['rights']==2 and base['manual'] and base['sideN']==1,base
  p.locator('#km3106DungeonBtn').click();p.locator('[data-km3124-id="xpdungeon"]:visible').first.click();proof["detail"]=p.locator("#modalBody").inner_text();proof["access"]=p.evaluate("km3102Access(KM3132_XPD)");p.locator("#km3132Enter:visible").click(timeout=4000)
  p.wait_for_function("km388Run?.def.kind==='xpdungeon'&&km388Run.status==='active'")
  proof['inside']=read()
  proof['combat']=[]
  p.wait_for_function("()=>km388Run?.status==='active'&&state.autoBattle")
  while p.evaluate("km388Run?.status==='active'"):
   row=p.evaluate("()=>({left:km388Run.left,hp:state.player.hp,max:state.player.maxHp,auto:state.autoBattle,kills:km1106Kills(km388Run),wave:km388Run.wave,xpEach:km1106PerKill(km388Run.def,km388Run.startLevel,km388Run.diff)})")
   proof['combat'].append(row)
   print(row,flush=True)
   if len(proof['combat'])==3:p.screenshot(path=out/'combat.jpg',quality=82)
   assert len(proof['combat'])<35,proof['combat']
   p.wait_for_timeout(5000)
  p.wait_for_function("km388Run?.status && km388Run.status!=='active'",timeout=210000)
  terminal=proof['terminal']=p.evaluate("""()=>({status:km388Run.status,wave:km388Run.wave,reward:km388Run.reward??null,left:km388Run.left,settled:km388Run.kmP0BossCommit,lv:km388Run.snapshot.level,xp:km388Run.snapshot.xp,bank:km388Run.snapshot.cap106?.bank??0})""")
  print('terminal',terminal,flush=True)
  assert terminal['status']=='won' and terminal['left']==0 and terminal['reward']['kills']>0,terminal
  assert terminal['reward']['xp']==terminal['reward']['kills']*proof['combat'][0]['xpEach'],terminal
  p.wait_for_function("km388Run?.kmP0BossCommit==='confirmed'")
  if not p.locator('#km3132Exit:visible').is_visible():p.locator('#trackBtn:visible').click()
  exit=p.locator('#km3132Exit:visible')
  proof['screen']=p.locator('#modalBody').inner_text()
  assert 'ZAFER' in proof['screen'] and ('+'+str(terminal['reward']['xp'])+' XP') in proof['screen'] and 'İÇERİK MENÜSÜNE DÖN' in exit.inner_text(),proof
  p.screenshot(path=out/'victory.jpg',quality=82);exit.click()
  if p.locator('#km3122Close:visible').first.is_visible():p.locator('#km3122Close:visible').first.click()
  p.wait_for_function("!km388Run&&!km328Writing&&!km390Entering")
  expected={**base,'rights':1,'wins':1,'lv':terminal['lv'],'xp':terminal['xp'],'bank':terminal['bank']};post=proof['post']=read();assert post==expected,(expected,post)
  delta=post['xp']-base['xp']+post['bank']-base['bank']+sum(p.evaluate("km29Need",lv) for lv in range(base['lv'],post['lv']))
  proof['persistedXpDelta']=delta
  assert delta>0 and delta==terminal['reward']['xp'],(base,post,terminal,delta)
  p.screenshot(path=out/'returned.jpg',quality=82)
  proof['reopens']=[]
  for _ in range(2):
   p.reload();enter();r=read();proof['reopens'].append(r);assert r==post,(post,r)
  assert not errors,errors
  proof['passed']=True
 finally:
  proof['errors']=errors;(out/'evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));b.close()
