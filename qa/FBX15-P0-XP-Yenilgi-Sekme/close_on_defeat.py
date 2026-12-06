"""Real Chromium tab close on XP defeat panel, offline synthetic save only."""
import hashlib,json,os,sys
from playwright.sync_api import sync_playwright
from prior import root,uri,record,init,compact,verify
if os.getenv('TEST_HUD')=='1':
 target=root/'hud.html'
 assert hashlib.sha256(target.read_bytes()).hexdigest()=='dcf0472851420bf92b629711ae6a26efc9207a9f9c47016240d04436dd7a9dee'
 uri=target.as_uri()
width,kind=int(sys.argv[1]),sys.argv[2]
out=root/os.getenv('EVIDENCE_DIR','xp-results')/f'{width}-{kind}';out.mkdir(parents=True,exist_ok=True)
read="""()=>({m:state.missionIndex,phase:state.questPhase,zone:state.zone,gold:state.coins,
 lv:state.level,xp:state.xp,side:state.km3125Side,moss:state.sq.moss??null,manual:km3156Manual(),
 auto:state.autoPath,fight:state.autoBattle,xy:[Math.round(state.player.x),Math.round(state.player.y)],
 hp:Math.round(state.player.hp),receipts:[...state.questRewards],label:$('trackBtn').textContent,
 action:$('trackBtn').dataset.questAction??null,
 arena:km3102Access(KM3132_XPA).remaining,dungeon:km3102Access(KM3132_XPD).remaining})"""
r={'width':width,'kind':kind,'errors':[]}
keys=('m','phase','zone','gold','lv','xp','side','moss','manual','auto','fight','xy','hp','receipts')
def same(a,b,tags):
 changed={k:[a[k],b[k]] for k in tags if a[k]!=b[k]}
 assert not changed,changed
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':800 if width==360 else 852},has_touch=True,is_mobile=True,offline=True)
 c.add_init_script(init)
 def page(u=uri):
  p=c.new_page();p.on('pageerror',lambda e:r['errors'].append(str(e)));p.goto(u,wait_until='domcontentloaded')
  p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=23000)
  return p
 def waitdisk(p):
  p.wait_for_function("async()=>{const d=await records();return d.local&&d.local===d.idb}")
 def tap(p,s):p.locator(s).first.tap()
 try:
  p=page(uri+'#onizleme')
  # A made-up guardian seed, not a user record; test-only level grants PvE access.
  o=json.loads(record);o['level']=4;o['xp']=17;p.evaluate("x=>records(x)",json.dumps(o,ensure_ascii=False,separators=(',',':')))
  p.close();p=page();tap(p,'#km3114Start')
  r['start']=p.evaluate(read)
  assert r['start']['m']==16 and r['start']['gold']==4509 and r['start']['lv']==4 and r['start']['xp']==17,r['start']
  tap(p,'#trackBtn');tap(p,'#km324Quest:visible');tap(p,'button[data-qtab="1"]:visible')
  tap(p,'button[data-sq-route="moss"]:visible')
  p.wait_for_function("()=>state.sq.moss?.n===1 && $('trackBtn').dataset.questAction==='pause'",timeout=50000)
  tap(p,'#trackBtn');p.wait_for_function("()=>km3156Manual()&&$('trackBtn').dataset.questAction==='resume'")
  r['paused']=p.evaluate(read)
  assert r['paused']['moss']=={'st':'active','n':1} and r['paused']['side']=='moss' and not r['paused']['auto'] and not r['paused']['fight']
  p.screenshot(path=out/'once.jpg',quality=68)
  if kind=='xparena':
   tap(p,'#km3124ArenaBtn');tap(p,'[data-km3124-tab="1"]:visible')
  else:tap(p,'#km3106DungeonBtn')
  tap(p,f'[data-km3124-id="{kind}"]:visible');tap(p,'#km3132Enter:visible')
  p.wait_for_function("(kind)=>km388Run?.def.kind===kind && state.autoBattle",arg=kind)
  # Position and damage are controlled; the actual enemy frame defeats the character.
  p.evaluate("""()=>{const e=state.enemies.find(x=>!x.dead);e.x=state.player.x+8;e.y=state.player.y;
      e.attack=100000;e.cd=0;for(const k of ['cd','skillCd','skill2Cd','skill3Cd'])state.player[k]=30;}""")
  p.locator('#km3132Exit:visible').wait_for(timeout=20000)
  loss=p.evaluate("""()=>({s:km388Run.status,hp:state.player.hp,reward:km388Run.reward??null,text:$('modalBody').textContent,
         hudHP:$('hpText').textContent,hudWidth:$('hpFill').style.width,maxHP:state.player.maxHp,
         hpWorld:km388Run.snapshot.player.hp,world:{xp:km388Run.snapshot.xp,gold:km388Run.snapshot.coins,
         arena:km3102Access(KM3132_XPA,km388Run.snapshot).remaining,dungeon:km3102Access(KM3132_XPD,km388Run.snapshot).remaining}})""")
  r['loss']=loss
  r['hudCorrect']=loss['hudHP']==f"0/{loss['maxHP']}" and loss['hudWidth']=='0%'
  if os.getenv('EXPECT_HUD')=='green':assert r['hudCorrect'],loss
  if os.getenv('EXPECT_HUD')=='red':assert not r['hudCorrect'],loss
  assert loss['s']=='lost' and loss['hp']==0 and loss['reward'] is None and 'YENİLGİ' in loss['text'] and '+0 XP' in loss['text'],loss
  assert loss['world']['gold']==r['paused']['gold'] and loss['world']['xp']==r['paused']['xp']
  p.screenshot(path=out/'yenilgi.jpg',quality=69)
  waitdisk(p);v=p.evaluate('records()');r['checkpoint']=compact(v)
  st=json.loads(v['local']);r['diskMark']=st['dungeonInterrupted']
  assert st['dungeonInterrupted'] and st['hp']>0 and st['coins']==4509 and st['xp']==17
  p.close();assert p.is_closed()
  p=page();tap(p,'#km3114Start')
  r['reopened']=p.evaluate(read)
  same(r['paused'],r['reopened'],keys)
  field='arena' if kind=='xparena' else 'dungeon';other='dungeon' if field=='arena' else 'arena'
  assert r['reopened'][field]==r['paused'][field]-1 and r['reopened'][other]==r['paused'][other]
  assert r['reopened']['action']=='resume'
  r['reopenedHUD']=p.evaluate("()=>({text:$('hpText').textContent,expected:Math.ceil(state.player.hp)+'/'+state.player.maxHp})")
  assert r['reopenedHUD']['text']==r['reopenedHUD']['expected']
  p.wait_for_timeout(1850)
  same(r['reopened'],p.evaluate(read),keys+(field,other))
  p.screenshot(path=out/'geri.jpg',quality=69)
  tap(p,'#trackBtn')
  p.wait_for_function("()=>!km3156Manual()&&$('trackBtn').dataset.questAction==='pause'")
  p.wait_for_function("()=>state.sq.moss?.n===2",timeout=40000)
  r['next']=p.evaluate(read)
  assert r['next']['gold']==4509 and 'side327-moss' not in r['next']['receipts']
  p.screenshot(path=out/'devam.jpg',quality=69)
  assert not r['errors'],r['errors']
  r['passed']=True
 finally:
  (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  b.close()
