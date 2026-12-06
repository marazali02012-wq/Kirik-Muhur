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
  t.goto((root/'durable-mid.html').as_uri()+('?qa=xp-dungeon-wave-fixture' if qa else '')+suffix,wait_until='domcontentloaded')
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
 assert before['entry']['phase']=='wave-boundary' and before['entry']['frame']==144
 if mode=='abort':
  p.evaluate("""()=>{const original=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
   const t=original.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='wave-mid'){window.__kmXpdAbort=true;this.transaction.abort()}return t;
  }}""")
  assert p.evaluate("Promise.race([kmXpdCommitBoundary(true),new Promise(r=>setTimeout(()=>r({status:kmQaStatus,flag:window.__kmXpdAbort}),7000))])") is False
  print("native abort returned",flush=True)
  assert p.evaluate("window.__kmXpdAbort===true && kmQaStatus.phase==='wave-refused' && km388Run.qaTainted")
  assert p.evaluate("kmQaRead()")==before
  print("before reopening",flush=True)
  p.close();p=page();b=enter(p);b.tap();p.wait_for_function("kmQaStatus.phase==='restored'",timeout=10000)
  assert p.evaluate("kmQaRead()")==before
  got=p.evaluate(switch)
  assert got['used']==1 and got['wave']==2 and [e[3] for e in got['foe']]==[145]*3 and got['xp']==17
  assert p.evaluate("kmNormalCast===null && km388Run.qaFrame===144")
  out={'w':w,'mode':mode,'abort_kept_wave_start_exactly':True,'scene':got}
 else:
  p.evaluate("""()=>{window.__kmXpdAfterCommit=new Promise(()=>{});void kmXpdCommitBoundary(true)}""")
  p.wait_for_function("kmQaStatus.phase==='wave-committed'&&kmQaStatus.frame>144",timeout=25000)
  info=p.evaluate("kmQaRead()");sc=info['entry']
  assert info['world']==before['world'] and sc['id']==before['entry']['id']
  assert sc['phase']=='wave-mid' and sc['frame']==163 and sc['scene']['xp']==17 and sc['used']==1
  assert sc['motion']['pending']=={'enemy':'km3132-2-1','extra':'km3132-2-0'}
  def readcast():
   return p.evaluate("""()=>({same:kmNormalCast?.owner===state.player&&kmNormalCast?.wave===state.enemies&&kmNormalCast?.run===km388Run,anim:state.player.attackAnim,id:kmNormalCast?.e?.id, extra:kmNormalCast?.extra?.id})""")
  want=readcast(); oldscene=p.evaluate(switch)
  assert want=={'same':True,'anim':sc['scene']['player']['attackAnim'],'id':'km3132-2-1','extra':'km3132-2-0'},want
  control=p.evaluate("kmXpdScan(12)")
  assert p.evaluate("kmQaRead()")==info
  p.close();p=page();b=enter(p);b.tap();p.wait_for_function("kmQaStatus.phase==='restored'",timeout=10000)
  assert p.evaluate("kmQaRead()")==info and p.evaluate(switch)==oldscene and readcast()==want
  p.screenshot(path=root/f'mid-restored-{w}.jpg',quality=83)
  resumed=p.evaluate("kmXpdScan(12)")
  assert resumed==control and p.evaluate("kmQaRead()")==info,(control,resumed)
  last=resumed['last']; hp=[e['hp'] for e in last['foes']]
  assert last['wave']==2 and hp[0]<145 and hp[1]<145 and hp[2]==145, hp
  out={'w':w,'mode':mode,'same_save_after_native_close':True,'same_after_12_native_steps':True,'cast':want,'frame':sc['frame'],'foe_hp':hp,'scene':oldscene}
 assert not errors,errors
 (root/f'mid-{w}-{mode}.json').write_text(json.dumps(out,indent=2))
 print(out)
