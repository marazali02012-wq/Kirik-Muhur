"""Real native tab closure after strict commit, before the lab displays the first arena scene."""
from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
import sys
sys.path.insert(0,str(Path(os.environ['KM_SEED_DIR'])))
from seed_init import init
root=Path('.').resolve()
w=int(sys.argv[1]);mode=sys.argv[2] if len(sys.argv)>2 else 'done'
seed=json.loads((Path(os.environ['KM_SEED_DIR'])/'seed.json').read_text())['save']
seed=json.loads(seed) if isinstance(seed,str) else seed
seed.update(level=4,xp=17,classId='guardian',gender='m')
errors=[]
switch="""() => {
 const a=km388Run,p=state.player;
 return {id:a.qaInitial,seed:a.qaSeed,zone:state.zone,clock:a.left,wave:a.wave,
 actor:[p.x,p.y,p.hp,p.mp,p.cd,p.skillCd,p.skill2Cd,p.skill3Cd,p.healCd],
 foe:state.enemies.map(e=>[e.id,e.x,e.y,e.hp,e.cd]),xp:a.snapshot.xp,used:a.snapshot.bossLife.xp_dungeon.used,paused:state.paused,auto:state.autoBattle};
}"""
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 cx=br.new_context(offline=True,viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True)
 cx.add_init_script(init)
 def page(suffix='',qa=True):
  t=cx.new_page();t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto((root/'wave.html').as_uri()+('?qa=xp-dungeon-wave-fixture' if qa else '')+suffix,wait_until='domcontentloaded')
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=45000)
  return t
 def enter(t):
  t.locator('#km3114Start').tap();t.locator('#km3106DungeonBtn:visible').tap()
  t.locator('[data-km3124-id="xpdungeon"]:visible').tap()
  return t.locator('#km3132Enter:visible')
 p=page('#onizleme')
 previous=p.evaluate("x=>records(JSON.stringify(x))",seed)['idb']
 p.close()
 p=page()
 b=enter(p)
 p.wait_for_function("!km328Writing&&!km328Pending");previous=p.evaluate("async()=> (await kmQaRead()).world")

 b.tap();p.wait_for_function("kmQaStatus.phase==='committed'&&km388Run?.qaInitial",timeout=15000)
 before=p.evaluate("kmQaRead()")
 r=p.evaluate("kmXpdScan(880)")
 m=p.evaluate("kmXpdScan(400,true)")
 assert m['first']==r['last'], (m['first'],r['last'])
 assert m['last']['wave']==2 and m['last']['pending'] and m['last']['pending']['sameList'],m['last']
 after=p.evaluate("kmQaRead()")
 assert before==after and r['worldXP']==17 and r['used']==1,(before==after,r['worldXP'],r['used'])
 assert r['first']['wave']==1 and len(r['first']['foes'])==2
 if r['last']['wave']==2:
  assert len(r['last']['foes'])==3 and r['last']['clock']<r['first']['clock']
  assert [x['type'] for x in r['last']['foes']]==['sentinel','wisp','shade']
  assert [x['hp'] for x in r['last']['foes']]==[145]*3
  p.screenshot(path=root/f'wave-{w}.jpg',quality=82)
 out={'browser_errors':errors,'result':r,'mid':m};(root/f'probe-{w}.json').write_text(json.dumps(out,indent=2))
 assert not errors,errors
 p.screenshot(path=root/f'mid-{w}.jpg',quality=82)
 print('MID',m['last']['step'],m['last']['pending'],m['last']['ai'],m['last']['avatar']['hp'],[(x['id'],x['hp']) for x in m['last']['foes']])
 print({k:[r[k]['wave'],r[k]['step'],r[k]['clock'],r[k]['avatar']['hp'],[x['hp'] for x in r[k]['foes']],r[k]['pending']] for k in ('first','last')},r['worldXP'],r['used'])
