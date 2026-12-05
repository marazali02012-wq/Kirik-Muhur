from pathlib import Path
import json,os,sys,time
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent))
from seed_init import init
W=int(sys.argv[1]);case=sys.argv[2];mode=sys.argv[3] if len(sys.argv)>3 else 'done'
import fcntl
lock=open(f"/tmp/km-natural-{W}.lock","w");fcntl.flock(lock,fcntl.LOCK_EX)
root=Path('/tmp/km-natural')
data=json.loads((here.parent/'seed.json').read_text())['save'];seed=json.loads(data) if isinstance(data,str) else data
seed.update(level=4,xp=379 if case=='level' else 17)
errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':W,'height':800 if W==360 else 852},has_touch=True,is_mobile=True);c.add_init_script(init)
 def openp(suffix=''):
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto((root/'index.html').as_uri()+'?qa=xp-initial&clock=natural'+suffix,wait_until='domcontentloaded')
  p.wait_for_function('typeof km328Booted!=="undefined"&&km328Booted',timeout=45000);return p
 def enter(p,resume=False):
  p.bring_to_front();p.locator('#km3114Start').tap();p.locator('#km3124ArenaBtn').tap()
  p.locator('[data-km3124-tab="1"]:visible').tap();p.locator('[data-km3124-id="xparena"]:visible').tap()
  if resume:p.wait_for_function("document.getElementById('km3132Enter')?.textContent.includes('Aynı sahneyi')")
  p.locator('#km3132Enter:visible').tap();p.wait_for_function("km388Run?.qaInitial&&state.paused")
 def read(p):return p.evaluate('kmQaRead()')
 p=openp('#onizleme');p.evaluate('x=>records(JSON.stringify(x))',seed);p.close()
 p=openp();enter(p)
 if case in ('timeout','lost'):
  assert p.evaluate('kmQaCheckpointProgress(8)')
  # Change fixture cooldown / initial HP only. Do not set encounter time or terminal condition.
  assert p.evaluate("""mode=>new Promise(ok=>{
   const t=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'}),s=t.objectStore(KM328_STORE),q=s.get(KM_QA_SLOT);
   q.onsuccess=()=>{const r=q.result,F=r.scene.player,E=r.scene.enemies[0];
    for(const k of ['cd','skillCd','skill2Cd','skill3Cd','healCd'])F[k]=150;
    E.cd=mode==='timeout'?150:.001;r.motion.normal=null;
    if(mode==='lost')F.hp=1;
    if(!kmQaValidProgress(r,r.world)){t.abort();return;}
    s.put(r,KM_QA_SLOT);
   };t.oncomplete=()=>ok(true);t.onabort=()=>ok(false);
  })""",case)
  p.close();p=openp();enter(p,True)
 before=read(p);assert before['entry']['used']==1
 if mode=='hold':p.evaluate("()=>{window.__kmQaTerminalHold=new Promise(()=>{})}")
 if mode=='abort':p.evaluate("""()=>{const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){
    const q=put.call(this,v,k);if(k===KM_QA_SLOT&&v.phase==='terminal'){window.qaAborted=true;this.transaction.abort()}return q;}}""")
 start=time.monotonic();p.locator('#kmQaNaturalControl').tap()
 if case=='timeout':
  p.wait_for_function("km388Run.qaFrame>=100&&kmQaStatus.phase==='progress-committed'",timeout=25000)
  assert time.monotonic()-start>=3.5
 if mode=='abort':
  p.wait_for_function("window.qaAborted===true&&!kmQaNaturalOn",timeout=170000)
  after=read(p);r=after['entry'];assert r['phase']=='progress' and after['world']==before['world']
  p.close();p=openp();enter(p,True);assert read(p)==after
  rec={'frame':r['frame'],'xp':json.loads(after['world'])['xp'],'nativeAbort':True}
 else:
  p.wait_for_function("kmQaStatus.phase==='terminal-committed'",timeout=170000)
  after=read(p);r=after['entry'];world=json.loads(after['world']);assert r['observed']['frame']==r['fromFrame']+1
  if case=='timeout':
   assert time.monotonic()-start>=89.4 and r['observed']['frame']==2250 and r['observed']['clock']==0
   assert r['status']=='timeout' and r['reward']['xp']==0 and world['xp']==17
  elif case=='lost':
   assert r['status']=='lost' and r['observed']['pHp']==0 and r['observed']['eHp']>0
   assert r['reward']['xp']==0 and world['xp']==17
  elif case=='level':
   assert r['status']=='won' and r['reward']=={'xp':171,'levels':1}
   assert (world['level'],world['xp'],world['hp'],world['mp'])==(5,170,256,92)
  if mode=='hold':
   assert p.evaluate("km388Run.status==='active'")
   p.close();p=openp();assert read(p)==after
  else:
   p.wait_for_function("!kmQaNaturalOn&&!!document.querySelector('#modalBody h1')")
   if case=='lost':assert p.locator('#hpFill').evaluate('(e)=>e.style.width')=='0%'
   assert p.evaluate('kmQaTerminal(true)') is False
   p.screenshot(path=root/f'outcomes-{W}-{case}.jpg',quality=82)
  rec={'observed':r['observed'],'xp':world['xp'],'reward':r['reward'],'level':world['level'],'nativeCloseAfterCommit':mode=='hold'}
 assert r['id']==before['entry']['id'] and r['used']==before['entry']['used'] and not errors,errors
 rec.update(width=W,case=case,mode=mode,used=r['used'],seconds=round(time.monotonic()-start,3),errors=errors)
 (root/f'outcomes-{W}-{case}-{mode}.json').write_text(json.dumps(rec,ensure_ascii=False)+'\n');print(rec)
