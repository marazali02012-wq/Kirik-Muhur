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
  t.goto((root/'wave3.html').as_uri()+('?qa=xp-dungeon-wave-fixture' if qa else '')+suffix,wait_until='domcontentloaded')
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
 assert p.evaluate("kmXpdCommitBoundary()") is True
 print("boundary committed",flush=True)
 before=p.evaluate("kmQaRead()")
 assert p.evaluate("kmXpdCommitBoundary(true)") is True
 mid=p.evaluate("kmQaRead()")
 assert mid['world']==before['world'] and mid['entry']['frame']==163
 resume=lambda q:q.wait_for_function("kmQaStatus.phase==='restored'",timeout=10000)
 expected=lambda y: y['wave']==3 and y['xp']==17 and y['used']==1 and abs(y['clock']-134.88)<1e-6 and y['actor'][2:4]==[157,86] and [z[3] for z in y['foe']]==[164]*4
 if mode=='abort':
  p.evaluate("""()=>{const f=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
    const z=f.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='wave-third'){window.__ab=true;this.transaction.abort()}return z;
   }}""")
  assert p.evaluate("kmXpdCommitBoundary(false,true)") is False
  assert p.evaluate("window.__ab===true&&km388Run.qaTainted===true")
  assert p.evaluate("kmQaRead()")==mid
  p.close();p=page();enter(p).tap();resume(p)
  assert p.evaluate("kmQaRead()")==mid and p.evaluate("kmNormalCast.extra.id==='km3132-2-0'&&km388Run.qaFrame===163")
  assert p.evaluate("kmXpdCommitBoundary(false,true)") is True
  info=p.evaluate("kmQaRead()");want=p.evaluate(switch);assert expected(want),want
  out={'w':w,'mode':mode,'abort_reopened_mid_and_replayed':True,'frame':info['entry']['frame'],'scene':want}
 else:
  p.evaluate("""()=>{window.__kmXpdAfterCommit=new Promise(()=>{});void kmXpdCommitBoundary(false,true)}""")
  p.wait_for_function("kmQaStatus.phase==='wave-committed'&&kmQaStatus.frame===378",timeout=25000)
  info=p.evaluate("kmQaRead()");sc=info['entry'];want=p.evaluate(switch)
  assert info['world']==mid['world'] and sc['id']==mid['entry']['id'] and sc['phase']=='wave-third' and sc['frame']==378 and not sc['motion'].get('pending') and expected(want),want
  control=p.evaluate("kmXpdScan(880,false,true)")
  assert p.evaluate("kmQaRead()")==info
  p.close();p=page();enter(p).tap();resume(p)
  assert p.evaluate("kmQaRead()")==info and p.evaluate(switch)==want and p.evaluate("kmNormalCast===null && km388Run.qaFrame===378")
  p.screenshot(path=root/f'wave3-restored-{w}.jpg',quality=83)
  replay=p.evaluate("kmXpdScan(880,false,true)")
  assert replay==control and p.evaluate("kmQaRead()")==info
  assert replay['last']['terminalSeen']=='won' and replay['last']['step']==720 and replay['used']==1 and replay['worldXP']==17
  out={'w':w,'mode':mode,'same_save_after_native_close':True,'same_after_natural_terminal':True,'frame':sc['frame'],'endFrame':replay['last']['step'],'terminalSignal':replay['last']['terminalSeen'],'terminalDidNotWriteXP':True,'scene':want}
 assert not errors,errors
 (root/f'wave3-{w}-{mode}.json').write_text(json.dumps(out,indent=2))
 print(out)
