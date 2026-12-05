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
seed.update(level=4,xp=17)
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
  t.goto((root/'bridge.html').as_uri()+('?qa=xp-dungeon-initial' if qa else '')+suffix,wait_until='domcontentloaded')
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
 if mode=='done':
  p.evaluate("()=>{window.__kmQaHold=new Promise(()=>{});}")
 elif mode=='queued':
  control=page('#onizleme')
  p.bring_to_front();p.wait_for_function("document.visibilityState==='visible'")
  p.evaluate("()=>{window.__kmQaBeforeWrite=new Promise(r=>window.__kmQaContinueWrite=r);}")
 elif mode=='abort':
  p.evaluate("""()=>{const original=IDBObjectStore.prototype.put;
   IDBObjectStore.prototype.put=function(v,k){const r=original.call(this,v,k);if(k===KM_QA_SLOT){window.__kmQaAbortHit=true;this.transaction.abort()};return r;};}""")
 b.tap()
 if mode=='done':
  p.wait_for_function("kmQaStatus.phase==='committed'",timeout=15000)
  pre=p.evaluate("""async()=>{const v=await kmQaRead();return {v,visible:!!km388Run.qaInitial,clock:km388Run.left,w:state.player.hp,e:state.enemies.map(x=>x.hp)};}""")
  assert not pre['visible']
  info=pre['v']['entry'];assert info['id'] and info['world']==pre['v']['world']!=previous
  a=json.loads(info['world']);assert a['xp']==17 and a['bossLife']['xp_dungeon']['used']==1
  assert pre['clock']==info['clock'] and pre['e']==[126,126]
  p.close() # actual renderer context closes, not a JS beforeunload mock
  p=page();r=enter(p)
  r.wait_for(state='visible');p.wait_for_function("document.getElementById('km3132Enter').textContent.includes('Aynı sahneyi')")
  r.tap();p.wait_for_function("kmQaStatus.phase==='restored'")
  got=p.evaluate(switch)
  expected={'id':info['id'],'seed':info['seed'],'zone':info['scene']['zone'],'clock':info['clock'],'wave':1,
      'actor':[info['scene']['player'][k] for k in ['x','y','hp','mp','cd','skillCd','skill2Cd','skill3Cd','healCd']],
      'foe':[[e[k] for k in ['id','x','y','hp','cd']] for e in info['scene']['enemies']],'xp':17,'used':1,'paused':True,'auto':False}
  assert got==expected,(got,expected)
  p.wait_for_timeout(1000);assert p.evaluate(switch)==got
  p.screenshot(path=root/f'bridge-{w}-native.jpg',quality=82)
  result={'width':w,'mode':mode,'strict_initial':True,'scene':got,'before_scene_not_open_after_commit':True}
 elif mode=='queued':
  p.wait_for_function("kmQaStatus.phase==='waiting'")
  control.evaluate("""()=>new Promise((resolve,reject)=>{
   const r=indexedDB.open('kirikMuhurKayit',1);
   r.onsuccess=()=>{const db=r.result,t=db.transaction('kayit','readwrite'),s=t.objectStore('kayit');
    let keep=true;window.__kmQaReleaseBlock=()=>keep=false;window.__kmQaBlockDone=new Promise(ok=>t.oncomplete=()=>{db.close();ok(true)});
    const cycle=()=>{if(keep){const g=s.get(KM_QA_SLOT);g.onsuccess=cycle;g.onerror=reject;}};
    cycle();resolve(true);
   };r.onerror=reject;
  })""")
  p.evaluate("window.__kmQaContinueWrite();void 0")
  p.wait_for_function("kmQaStatus.phase==='queued'")
  p.wait_for_timeout(120)
  assert p.evaluate("kmQaStatus.phase==='queued'&&!km388Run.qaInitial")
  p.close()
  control.evaluate("window.__kmQaReleaseBlock();void 0")
  assert control.evaluate("window.__kmQaBlockDone")
  row=control.evaluate("""()=>new Promise((resolve,reject)=>{const r=indexedDB.open('kirikMuhurKayit',1);
   r.onsuccess=()=>{const db=r.result,t=db.transaction('kayit','readonly'),s=t.objectStore('kayit');
    const w=s.get(SAVE_V32),a=s.get(KM_QA_SLOT);t.oncomplete=()=>{db.close();resolve({w:w.result,entry:a.result??null});};};
   r.onerror=reject;
  })""")
  assert row['entry'] is None and row['w']==previous
  result={'width':w,'mode':mode,'native_queued_close':True,'old_world_byte_exact':True,'row_missing':True,'used':0}
 else:
  p.wait_for_function("kmQaStatus.phase==='rejected'",timeout=15000)
  row=p.evaluate("kmQaRead()")
  assert row['entry'] is None and row['world']==previous, (row['entry'],row['world']==previous)
  assert p.evaluate("window.__kmQaAbortHit===true && !km388Run && !km390Entering && !state.bossLife?.xp_dungeon?.used")
  result={'width':w,'mode':mode,'old_world_byte_exact':True,'row_missing':True,'used':0,'native_abort_handler_observed':True}
 assert not errors,errors
 (root/f'bridge-{w}-{mode}.json').write_text(json.dumps(result,indent=2)+'\n')
 print(result);br.close()
