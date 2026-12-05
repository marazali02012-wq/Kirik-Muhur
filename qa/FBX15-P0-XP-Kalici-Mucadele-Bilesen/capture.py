"""Offline source encounter capture. No durable journal is wired into the game."""
from pathlib import Path
import json,os,sys,hashlib
from playwright.sync_api import sync_playwright
from seed_init import init
root=Path('.').resolve()
assert hashlib.sha256((root/'base.html').read_bytes()).hexdigest()=='dcf0472851420bf92b629711ae6a26efc9207a9f9c47016240d04436dd7a9dee'
w=int(sys.argv[1]); dest=root/f'evidence-{w}';dest.mkdir(exist_ok=True)
s=json.loads((root/'seed.json').read_text())['save'];s=json.loads(s) if isinstance(s,str) else s;s.update(level=4,xp=17)
mode='xparena'
read="""()=>{const r=km388Run;if(!r||r.def.kind!=='xparena')return null;
 const p=state.player,e=state.enemies[0];
 return {kind:r.def.kind,clock:r.left,wave:r.wave,status:r.status,
 player:{x:p.x,y:p.y,hp:p.hp,maxHp:p.maxHp,mp:p.mp,maxMp:p.maxMp,cd:p.cd,skillCd:p.skillCd,skill2Cd:p.skill2Cd,skill3Cd:p.skill3Cd,healCd:p.healCd},
 enemy:{id:e.id,x:e.x,y:e.y,hp:e.hp,maxHp:e.maxHp,cd:e.cd,dead:e.dead},
 world:{xp:r.snapshot.xp,coins:r.snapshot.coins,mission:r.snapshot.missionIndex,rewards:r.snapshot.questRewards.length,ledger:r.snapshot.bossLife.xp_arena},
 flags:{auto:state.autoBattle,target:state.targetId},reward:r.reward||null}}
"""
errors=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 cx=browser.new_context(offline=True,viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True)
 cx.add_init_script(init)
 def page(suffix=''):
  t=cx.new_page();t.on('pageerror',lambda e:errors.append(str(e)));t.goto((root/'base.html').as_uri()+suffix,wait_until='domcontentloaded')
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=30000)
  return t
 p=page('#onizleme')
 p.evaluate("x=>records(JSON.stringify(x))",s)
 p.close();p=page()
 p.locator('#km3114Start').tap()
 before=p.evaluate("async()=>{const r=await records();return JSON.parse(r.local||r.idb);}")
 p.locator('#km3124ArenaBtn').tap();p.locator('[data-km3124-tab="1"]:visible').tap();p.locator('[data-km3124-id="xparena"]:visible').tap()
 p.locator('#km3132Enter:visible').tap()
 p.wait_for_function("()=>km388Run?.status==='active'&&km388Run.def.kind==='xparena'",timeout=15000)
 initial=p.evaluate(read);p.screenshot(path=dest/'start.jpg',quality=70)
 p.wait_for_function("()=>km388Run?.status==='active'&&state.enemies[0].hp<state.enemies[0].maxHp&&state.enemies[0].hp>0",timeout=35000)
 progress1=p.evaluate(read);p.screenshot(path=dest/'progress1.jpg',quality=70)
 p.wait_for_function("(hp)=>km388Run?.status==='active'&&state.enemies[0].hp<hp&&state.enemies[0].hp>0",arg=progress1['enemy']['hp'],timeout=35000)
 progress2=p.evaluate(read);p.screenshot(path=dest/'progress2.jpg',quality=70)
 p.wait_for_function("()=>['won','lost','timeout'].includes(km388Run?.status)",timeout=90000)
 terminal=p.evaluate(read);p.screenshot(path=dest/'terminal.jpg',quality=70)
 after=p.evaluate("async()=>{const r=await records();return JSON.parse(r.local||r.idb);}")
 assert initial['world']['ledger']['used']==1 and initial['world']['xp']==17
 assert initial['enemy']['id']==progress1['enemy']['id']==progress2['enemy']['id']
 assert 0<progress2['enemy']['hp']<progress1['enemy']['hp']<initial['enemy']['hp']
 assert initial['clock']>progress1['clock']>progress2['clock']>0
 assert not errors,errors
 d={'width':w,'initial':initial,'progress1':progress1,'progress2':progress2,'terminal':terminal,
    'before':{k:before[k] for k in ('xp','coins','missionIndex','bossLife')},
    'after':{k:after[k] for k in ('xp','coins','missionIndex','bossLife')}}
 (dest/'actual.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
 print('actual',w,initial['enemy']['hp'],progress1['enemy']['hp'],progress2['enemy']['hp'],terminal['status'],terminal['reward'])
 browser.close()
