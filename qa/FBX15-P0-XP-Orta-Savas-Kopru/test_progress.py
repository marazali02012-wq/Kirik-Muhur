from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
from seed_init import init
root=Path('.').resolve()
w=int(sys.argv[1]);mode=sys.argv[2] if len(sys.argv)>2 else 'commit'
seed=json.loads((root/'seed.json').read_text())['save'];seed=json.loads(seed) if isinstance(seed,str) else seed
seed.update(level=4,xp=17)
err=[]
snapshot="""()=>{const q=km388Run,p=state.player,e=state.enemies[0];return {
 id:q.qaInitial,frame:q.qaFrame,rng:q.qaSeed,clock:q.left,scene:[p.x,p.y,p.hp,p.mp,p.cd,p.skillCd,p.skill2Cd,p.skill3Cd,p.healCd,p.attackAnim,e.x,e.y,e.hp,e.cd,e.dead,state.targetId],
 motion:kmQaMotionPack(),xp:q.snapshot.xp,used:q.snapshot.bossLife.xp_arena.used,paused:state.paused
}}"""
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True);c.add_init_script(init)
 def page(suffix=''):
  p=c.new_page();p.on('pageerror',lambda e:err.append(str(e)))
  p.goto((root/'progress.html').as_uri()+'?qa=xp-initial'+suffix,wait_until='domcontentloaded')
  p.wait_for_function('typeof km328Booted!=="undefined"&&km328Booted',timeout=45000)
  return p
 def enter(p,resume=False):
  p.locator('#km3114Start').tap();p.locator('#km3124ArenaBtn').tap()
  p.locator('[data-km3124-tab="1"]:visible').tap();p.locator('[data-km3124-id="xparena"]:visible').tap()
  if resume:p.wait_for_function("document.getElementById('km3132Enter')?.textContent.includes('Aynı sahneyi')")
  p.locator('#km3132Enter:visible').tap()
  p.wait_for_function("km388Run?.qaInitial&&state.paused")
 p=page('#onizleme');p.evaluate('x=>records(JSON.stringify(x))',seed);p.close()
 p=page();enter(p);first=p.evaluate(snapshot);world=p.evaluate('async()=> (await kmQaRead()).world')
 assert first['used']==1 and first['frame']==0 and first['xp']==17
 # Progress through actual movement and two attack preparations using the original engine.
 for i in range(100):
  z=p.evaluate("""async()=>{const ok=await kmQaCheckpointProgress(1);return {ok,phase:kmQaStatus.phase,
    hp:state.enemies[0].hp,cast:!!kmNormalCast,frame:km388Run.qaFrame}}""")
  assert z['ok'],z
  if z['hp']<267 and z['cast']:break
 else:raise AssertionError('no real first hit plus next pending swing')
 prior=p.evaluate(snapshot);old=p.evaluate('kmQaRead()')
 assert prior['scene'][12]<267 and prior['motion']['normal'] and prior['scene'][0:2]!=first['scene'][0:2]
 assert old['world']==world and old['entry']['id']==first['id']
 if mode=='commit':
  # Establish an uninterrupted reference without writing, then reload the known native commit.
  p.evaluate('kmQaStepCore(8)');expected=p.evaluate(snapshot)
  assert expected['frame']==prior['frame']+8 and expected['scene'][12]<prior['scene'][12]
  p.close();p=page();enter(p,True)
  assert p.evaluate(snapshot)==prior
  p.evaluate("()=>{window.__kmQaProgressHold=new Promise(()=>{});void kmQaCheckpointProgress(8)}")
  p.wait_for_function("kmQaStatus.phase==='progress-committed'")
  got=p.evaluate(snapshot);assert got==expected,{k:[v,expected[k]] for k,v in got.items() if v!=expected[k]}
  p.close();p=page();enter(p,True);same=p.evaluate(snapshot)
  assert same==expected,(same,expected)
  assert p.evaluate('kmQaRead()')['world']==world and same['used']==1 and same['xp']==17
  p.screenshot(path=root/f'progress-{w}.jpg',quality=83)
  result={'mode':mode,'width':w,'initial':first,'pending':prior,'after_actual_close':same,'complete_world_exact':True,'one_entry':True}
 elif mode=='queued':
  ctrl=page('#onizleme');p.bring_to_front();p.wait_for_function("document.visibilityState==='visible'")
  p.evaluate("""()=>{window.__kmQaProgressBeforeWrite=new Promise(r=>window.qaAdvance=r);void kmQaCheckpointProgress(8)}""")
  p.wait_for_function("kmQaStatus.phase==='progress-waiting'")
  ctrl.evaluate("""()=>new Promise(ok=>{
   const o=indexedDB.open('kirikMuhurKayit',1);o.onsuccess=()=>{
     const db=o.result,tx=db.transaction('kayit','readwrite'),s=tx.objectStore('kayit');
     let hold=true;window.qaUnlock=()=>hold=false;window.qaDone=new Promise(r=>tx.oncomplete=()=>{db.close();r(true)});
     const ping=()=>{if(hold)s.get(KM_QA_SLOT).onsuccess=ping};ping();ok(true);
   };
  })""")
  p.evaluate("qaAdvance();void 0");p.wait_for_function("kmQaStatus.phase==='progress-queued'")
  p.close();ctrl.evaluate("qaUnlock();void 0");assert ctrl.evaluate('qaDone');ctrl.close()
  p=page();enter(p,True);same=p.evaluate(snapshot)
  assert same==prior and p.evaluate('kmQaRead()')==old
  result={'mode':mode,'width':w,'native_tab_closed_WHILE_progress_waits':True,'prior_row_byte_exact':True,'restored':same}
 else:
  p.evaluate("""()=>{const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
  const q=put.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='progress'){window.qaAborted=true;this.transaction.abort()}return q;}}""")
  assert p.evaluate('kmQaCheckpointProgress(8)') is False and p.evaluate('window.qaAborted===true')
  assert p.evaluate('kmQaRead()')==old
  p.close();p=page();enter(p,True);same=p.evaluate(snapshot);assert same==prior
  result={'mode':mode,'width':w,'native_abort':True,'old_state_exact':True,'restored':same}
 assert not err,err
 (root/f'progress-{w}-{mode}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(w,mode,prior['frame'],prior['scene'][12],same['frame'],same['scene'][12]);b.close()
