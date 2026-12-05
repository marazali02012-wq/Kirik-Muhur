from pathlib import Path
import json,os,sys
from seed_init import init
from playwright.sync_api import sync_playwright
root=Path('.').resolve()
w=int(sys.argv[1]); scenario=sys.argv[2]
seed=json.loads((root/'seed.json').read_text())['save'];seed=json.loads(seed) if isinstance(seed,str) else seed
seed.update(level=4,xp=17)
err=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True);c.add_init_script(init)
 def page(suffix=''):
  p=c.new_page();p.on('pageerror',lambda e:err.append(str(e)))
  p.goto(Path('/tmp/km-boundaries/index.html').as_uri()+'?qa=xp-initial'+suffix,wait_until='domcontentloaded')
  p.wait_for_function('typeof km328Booted!=="undefined"&&km328Booted',timeout=45000)
  return p
 def open_entry(p):
  p.locator('#km3114Start').tap();p.locator('#km3124ArenaBtn').tap()
  p.locator('[data-km3124-tab="1"]:visible').tap();p.locator('[data-km3124-id="xparena"]:visible').tap()
 def enter(p,resume=False):
  open_entry(p)
  if resume:p.wait_for_function("document.getElementById('km3132Enter')?.textContent.includes('Aynı sahneyi')")
  p.locator('#km3132Enter:visible').tap()
  p.wait_for_function("km388Run?.qaInitial&&state.paused")
 p=page('#onizleme');p.evaluate('x=>records(JSON.stringify(x))',seed);p.close()
 p=page();enter(p)
 for i in range(4):assert p.evaluate('kmQaCheckpointProgress(8)')
 prior=p.evaluate('kmQaRead()')
 assert prior['entry']['frame']==32 and prior['entry']['scene']['enemies'][0]['hp']==237
 if scenario=='lost':
  # Control the starting health/cooldown in the isolated QA checkpoint only.
  # Do not call finish(), set death or award anything in the test.
  p.evaluate("""()=>new Promise((ok,no)=>{
   const t=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'}),s=t.objectStore(KM328_STORE),q=s.get(KM_QA_SLOT);
   q.onsuccess=()=>{const r=q.result;r.scene.player.hp=1;r.scene.player.healCd=100;r.scene.enemies[0].cd=.01;
      if(!kmQaValidProgress(r,r.world)){t.abort();return;}s.put(r,KM_QA_SLOT);};
   t.oncomplete=()=>ok(true);t.onabort=()=>no(t.error);
  })""")
  p.close();p=page();enter(p,True)
  assert p.evaluate('state.player.hp')==1
  prior=p.evaluate('kmQaRead()')
 if scenario=='abort':
  p.evaluate("""()=>{const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
   const q=put.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='terminal'){window.qaAborted=true;this.transaction.abort()}return q;}}""")
  assert p.evaluate('kmQaTerminal(true)') is False
  assert p.evaluate('window.qaAborted===true') and p.evaluate('kmQaRead()')==prior
  p.close();p=page();enter(p,True);assert p.evaluate('kmQaRead()')==prior
  assert p.evaluate('km388Run.qaFrame')==32
  result={'mode':scenario,'width':w,'native_abort':True,'old_state_exact':True,'restored_frame':32}
 elif scenario=='conflict':
  # Produce a genuinely committed later row with the same match identity, then
  # replay the stale frame against an independent writer's equivalent commit.
  assert p.evaluate('kmQaCheckpointProgress(8)')
  later=p.evaluate('kmQaRead()')
  assert later['entry']['frame']==40 and later['world']==prior['world']
  write="""v=>new Promise((ok,no)=>{
   const q=indexedDB.open('kirikMuhurKayit',1);
   q.onsuccess=()=>{const db=q.result,t=db.transaction('kayit','readwrite',{durability:'strict'});
     t.objectStore('kayit').put(v,KM_QA_SLOT);t.oncomplete=()=>{db.close();ok(true)};t.onabort=()=>no(t.error);};
  })"""
  ctrl=page('#onizleme');assert ctrl.evaluate(write,prior['entry']);p.close();p=page();enter(p,True)
  p.bring_to_front();p.wait_for_function("document.visibilityState==='visible'")
  p.evaluate("""()=>{window.__kmQaTerminalBefore=new Promise(r=>window.qaAdvance=r);window.qaTerminalResult=kmQaTerminal(true)}""")
  p.wait_for_function("kmQaStatus.phase==='terminal-waiting'")
  assert ctrl.evaluate(write,later['entry'])
  p.evaluate("qaAdvance();void 0")
  assert p.evaluate('qaTerminalResult') is False and p.evaluate('kmQaRead()')==later
  p.close();ctrl.close();p=page();enter(p,True)
  assert p.evaluate('km388Run.qaFrame')==40 and p.evaluate('kmQaRead()')==later
  result={'mode':scenario,'width':w,'stale_terminal_rejected':True,'fresh_progress_exact':True,'restored_frame':40}
 elif scenario=='queued':
  ctrl=page('#onizleme');p.bring_to_front();p.wait_for_function("document.visibilityState==='visible'")
  p.evaluate("""()=>{window.__kmQaTerminalBefore=new Promise(r=>window.qaAdvance=r);void kmQaTerminal(true)}""")
  p.wait_for_function("kmQaStatus.phase==='terminal-waiting'")
  ctrl.evaluate("""()=>new Promise(ok=>{
   const o=indexedDB.open('kirikMuhurKayit',1);o.onsuccess=()=>{
    const db=o.result,tx=db.transaction('kayit','readwrite'),s=tx.objectStore('kayit');
    let hold=true;window.qaUnlock=()=>hold=false;window.qaDone=new Promise(r=>tx.oncomplete=()=>{db.close();r(true)});
    const ping=()=>{if(hold)s.get(KM_QA_SLOT).onsuccess=ping};ping();ok(true);
   };
  })""")
  p.evaluate("qaAdvance();void 0");p.wait_for_function("kmQaStatus.phase==='terminal-queued'")
  p.close();ctrl.evaluate("qaUnlock();void 0");assert ctrl.evaluate('qaDone');ctrl.close()
  p=page();enter(p,True);assert p.evaluate('kmQaRead()')==prior and p.evaluate('km388Run.qaFrame')==32
  result={'mode':scenario,'width':w,'native_close_while_queued':True,'old_state_exact':True}
 else:
  win=scenario in ('win','hold')
  if scenario=='hold':
   p.evaluate("()=>{window.__kmQaTerminalHold=new Promise(()=>{});void kmQaTerminal(true)}")
   p.wait_for_function("kmQaStatus.phase==='terminal-committed'",timeout=18000)
  else:
   observed=p.evaluate("""async win=>{const ok=await kmQaTerminal(true);return {ok,phase:kmQaStatus.phase,intent:km388Run.qaIntent,hp:state.player.hp,enemy:state.enemies[0].hp,paused:state.paused}}""",win)
   assert observed['ok'],observed
   assert p.locator('#modalBody h1').inner_text()==('ZAFER' if win else 'YENİLGİ'),observed
   if not win:assert observed['hp']==0 and observed['enemy']>0 and p.locator('#hpFill').evaluate('(e)=>e.style.width')=='0%',observed
   assert p.locator('#km3132Retry').count()==0
   p.screenshot(path=Path('/tmp/km-boundaries')/f'regression-{w}-{scenario}.jpg',quality=82)
   assert p.evaluate('kmQaTerminal(true)') is False
  saved=p.evaluate('kmQaRead()');r=saved['entry'];world=json.loads(saved['world']);priorWorld=json.loads(prior['world'])
  assert r['phase']=='terminal' and r['id']==prior['entry']['id'] and world['dungeonInterrupted'] is False
  assert world['bossLife']['xp_arena']['used']==1 and priorWorld['bossLife']['xp_arena']['lastAt']==world['bossLife']['xp_arena']['lastAt']
  assert r['status']==('won' if win else 'lost') and r['reward']['xp']==(171 if win else 0)
  assert world['xp']==(188 if win else 17) and world['level']==4
  if scenario!='hold':
   p.locator('#km3132Exit:visible').tap();assert p.evaluate('km388Run===null')
   assert p.evaluate('state.xp')==(188 if win else 17)
   assert p.evaluate('kmQaRead()')==saved
  p.close();p=page();open_entry(p)
  p.wait_for_function("document.getElementById('km3132Enter')?.textContent.includes('sonuçlandı')")
  assert p.locator('#km3132Enter:visible').is_disabled()
  assert p.evaluate('kmQaResume()') is False and p.evaluate('kmQaTerminal(true)') is False
  assert p.evaluate('kmQaRead()')==saved
  result={'mode':scenario,'width':w,'status':r['status'],'reward':r['reward'],'observed':r['observed'],'same_id':True,'reload_byte_equal':True,'duplicate_refused':True,'world_xp':world['xp'],'used':1}
 assert not err,err
 (Path('/tmp/km-boundaries')/f'regression-{w}-{scenario}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result);b.close()
