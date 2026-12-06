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
  t.goto((root/'durable-wave.html').as_uri()+('?qa=xp-dungeon-wave-fixture' if qa else '')+suffix,wait_until='domcontentloaded')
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
 if mode=='abort':
  p.evaluate("""()=>{const original=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
   const t=original.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='wave-boundary'){window.__kmXpdAbort=true;this.transaction.abort()}return t;
  }}""")
  assert p.evaluate("kmXpdCommitBoundary()") is False
  assert p.evaluate("window.__kmXpdAbort===true && kmQaStatus.phase==='wave-refused' && km388Run.qaTainted")
  assert p.evaluate("kmQaRead()")==before
  p.close();p=page();b=enter(p);b.tap()
  p.wait_for_function("kmQaStatus.phase==='restored'",timeout=10000)
  got=p.evaluate(switch)
  assert got['used']==1 and got['wave']==1 and [e[3] for e in got['foe']]==[126,126] and got['xp']==17
  out={'w':w,'mode':mode,'abort_kept_initial':True,'scene':got}
 else:
  p.evaluate("""()=>{window.__kmXpdAfterCommit=new Promise(()=>{});void kmXpdCommitBoundary()}""")
  p.wait_for_function("kmQaStatus.phase==='wave-committed'",timeout=25000)
  info=p.evaluate("kmQaRead()")
  sc=info['entry'];assert info['world']==before['world'] and sc['id']==before['entry']['id']
  assert sc['phase']=='wave-boundary' and sc['wave']==2 and sc['used']==1 and sc['scene']['xp']==17
  assert len(sc['scene']['enemies'])==3
  p.close();p=page();b=enter(p);b.tap()
  p.wait_for_function("kmQaStatus.phase==='restored'",timeout=10000)
  got=p.evaluate(switch)
  expected={'id':sc['id'],'seed':sc['seed'],'zone':sc['scene']['zone'],'clock':sc['clock'],'wave':2,
      'actor':[sc['scene']['player'][k] for k in ['x','y','hp','mp','cd','skillCd','skill2Cd','skill3Cd','healCd']],
      'foe':[[e[k] for k in ['id','x','y','hp','cd']] for e in sc['scene']['enemies']],'xp':17,'used':1,'paused':True,'auto':True}
  assert got==expected,(got,expected)
  assert p.evaluate("km328Booted && kmQaFrozen() && kmNormalCast===null && km329Shots.length===0")
  assert p.evaluate("kmQaRead()")==info
  a=p.evaluate("""()=>({ai:km388Run.combat,p:state.player,e:state.enemies,m:kmXpdMotion()})""")
  assert a=={'ai':sc['battle'],'p':sc['scene']['player'],'e':sc['scene']['enemies'],'m':sc['motion']},(a,sc['motion'])
  p.screenshot(path=root/f'durable-{w}.jpg',quality=83)
  out={'w':w,'mode':mode,'committed_before_native_close':True,'same_world':True,'frame':sc['frame'],'scene':got}
 assert not errors,errors
 (root/f'durable-{w}-{mode}.json').write_text(json.dumps(out,indent=2))
 print(out)
