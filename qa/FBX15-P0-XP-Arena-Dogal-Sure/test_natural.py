from pathlib import Path
import json,os,sys,time
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from seed_init import init
W=int(sys.argv[1]);case=sys.argv[2];root=Path('/tmp/km-natural')
seed=json.loads((here.parent/'seed.json').read_text())['save'];seed=json.loads(seed) if isinstance(seed,str) else seed
seed.update(level=4,xp=17)
err=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/chromium'),args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':W,'height':800 if W==360 else 852},has_touch=True,is_mobile=True)
 c.add_init_script(init)
 def page(suffix=''):
  p=c.new_page()
  p.on('pageerror',lambda e:err.append(str(e)))
  p.goto((root/'index.html').as_uri()+'?qa=xp-initial&clock=natural'+suffix,wait_until='domcontentloaded')
  p.wait_for_function('typeof km328Booted!=="undefined"&&km328Booted',timeout=45000)
  return p
 def enter(p,resume=False):
  p.bring_to_front()
  p.locator('#km3114Start').tap();p.locator('#km3124ArenaBtn').tap()
  p.locator('[data-km3124-tab="1"]:visible').tap();p.locator('[data-km3124-id="xparena"]:visible').tap()
  if resume:p.wait_for_function("document.getElementById('km3132Enter')?.textContent.includes('Aynı sahneyi')")
  p.locator('#km3132Enter:visible').tap()
  p.wait_for_function("km388Run?.qaInitial&&state.paused");p.locator('#kmQaNaturalControl').wait_for()
 def read(p):return p.evaluate('kmQaRead()')
 q=page('#onizleme');q.evaluate('x=>records(JSON.stringify(x))',seed);q.close()
 p=page();enter(p);prior=read(p)
 if case=='abort':
  p.evaluate("""()=>{const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
    const q=put.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='progress'){window.qaAborted=true;this.transaction.abort()}return q;}}""")
 elif case in ('queued','hidden'):
  q=page('#onizleme');p.bring_to_front()
 if case=='queued':
  # Hold before entering the real transaction, then queue behind an independent native writer.
  p.evaluate("()=>{window.__kmQaProgressBeforeWrite=new Promise(r=>window.releaseQA=r)}")
 elif case in ('terminal-hold','terminal-abort'):
  if case=='terminal-hold':p.evaluate("()=>{window.__kmQaTerminalHold=new Promise(()=>{})}")
  else:p.evaluate("""()=>{const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
     const q=put.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='terminal'){window.qaAborted=true;this.transaction.abort()}return q;}}""")
 start=time.monotonic();p.locator('#kmQaNaturalControl').tap()
 if case=='queued':
  p.wait_for_function("kmQaStatus.phase==='progress-waiting'")
  assert q.evaluate("""()=>new Promise(ok=>{
   const o=indexedDB.open('kirikMuhurKayit',1);o.onsuccess=()=>{
    const db=o.result,tx=db.transaction('kayit','readwrite'),s=tx.objectStore('kayit');
    let locked=true;window.unlockQA=()=>locked=false;window.finishedQA=new Promise(r=>tx.oncomplete=()=>{db.close();r(true)});
    const ping=()=>{if(locked)s.get(KM_QA_SLOT).onsuccess=ping};ping();ok(true);
   };
  })""")
  p.evaluate("releaseQA();void 0");p.wait_for_function("kmQaStatus.phase==='progress-queued'");p.close();q.evaluate("unlockQA();void 0")
  assert q.evaluate('finishedQA');q.close();p=page();enter(p,True);after=read(p);assert after==prior
 elif case=='abort':
  p.wait_for_function("window.qaAborted===true&&!kmQaNaturalOn");assert read(p)==prior
  p.close();p=page();enter(p,True);after=read(p);assert after==prior
 elif case in ('terminal','terminal-hold','terminal-abort'):
  if case=='terminal-abort':
   p.wait_for_function("window.qaAborted===true&&!kmQaNaturalOn",timeout=42000)
   after=read(p);x=after['entry'];assert x['phase']=='progress' and json.loads(after['world'])['xp']==17
   p.close();p=page();enter(p,True);assert read(p)==after
  else:
   p.wait_for_function("kmQaStatus.phase==='terminal-committed'",timeout=42000)
   after=read(p);x=after['entry'];assert x['phase']=='terminal' and x['status']=='won' and x['reward']['xp']==171
   assert json.loads(after['world'])['xp']==188
   assert x['observed']['frame']==x['fromFrame']+1
   if case=='terminal-hold':
    assert p.evaluate("km388Run.status==='active'") and p.locator('#modalBody h1:visible').filter(has_text='ZAFER').count()==0
    p.close();p=page();assert read(p)==after
   else:
    p.wait_for_function("!kmQaNaturalOn&&document.querySelector('#modalBody h1')?.textContent==='ZAFER'")
    p.screenshot(path=root/f'{W}-terminal.jpg',quality=84);assert p.evaluate('kmQaTerminal(true)') is False
 elif case=='hidden':
  p.wait_for_function("km388Run.qaFrame>=16")
  p.evaluate("""()=>{Object.defineProperty(document,'visibilityState',{configurable:true,get:()=> 'hidden'});document.dispatchEvent(new Event('visibilitychange'));}""")
  p.wait_for_function("document.visibilityState==='hidden'&&!kmQaNaturalOn&&!kmQaWorking",timeout=6000)
  after=read(p);p.wait_for_timeout(550);assert read(p)==after
  p.evaluate("""()=>{delete document.visibilityState;document.dispatchEvent(new Event('visibilitychange'));}""")
  assert p.evaluate("document.visibilityState==='visible'&&!kmQaNaturalOn")
  p.wait_for_timeout(300);assert read(p)==after
 elif case=='progress':
  p.wait_for_function("km388Run.qaFrame>=32&&kmQaStatus.phase==='progress-committed'",timeout=20000)
  elapsed=time.monotonic()-start
  assert elapsed>=1.19,elapsed
  p.locator('#kmQaNaturalControl').tap()
  p.wait_for_function('!kmQaNaturalOn&&!kmQaWorking')
  after=read(p);x=after['entry'];assert x['phase']=='progress' and x['scene']['enemies'][0]['hp']<267
  assert x['natural'] is True and after['world']==prior['world'] and x['id']==prior['entry']['id']
  p.screenshot(path=root/f'{W}-progress.jpg',quality=84);p.wait_for_timeout(470);assert read(p)==after
  p.close();p=page();enter(p,True);assert read(p)==after
  assert p.evaluate('km388Run.qaFrame')==x['frame'] and p.evaluate('km388Run.qaSeed')==x['seed']
  assert not p.evaluate('kmQaNaturalOn')
  p.locator('#kmQaNaturalControl').tap()
  p.wait_for_function('x=>km388Run.qaFrame>x+2',arg=x['frame'])
 else:raise AssertionError(case)
 assert after['entry']['id']==prior['entry']['id'] and after['entry']['used']==prior['entry']['used']
 assert not err,err
 x=after['entry'];con={'width':W,'case':case,'phase':x['phase'],'frame':x.get('frame',x.get('observed',{}).get('frame',0)),
 'clock':x.get('clock',x.get('observed',{}).get('clock')),'worldXP':json.loads(after['world'])['xp'],
 'used':x['used'],'duration':round(time.monotonic()-start,3),'errors':err}
 print(con);(root/f'{W}-{case}.json').write_text(json.dumps(con,ensure_ascii=False)+'\n')
