"""Hard-stop only the subprocess started by this run with its disposable test profile."""
import functools,json,os,signal,subprocess,sys,tempfile,threading,time
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True);width=int(sys.argv[3]);mode=sys.argv[4];commit=mode=='commit';pending=mode=='pending'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(src.resolve().parent)))
threading.Thread(target=srv.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{srv.server_port}/{src.name}'
d=dict(width=width,mode=mode,commit=commit,passed=False,errors=[])
def hard_stop(proc):
 if proc is not None and proc.poll() is None:
  os.killpg(proc.pid,signal.SIGKILL);proc.wait(timeout=10)
def launch(p,profile):
 portfile=profile/'DevToolsActivePort'
 portfile.unlink(missing_ok=True)
 proc=subprocess.Popen([os.environ['CHROMIUM'],'--no-sandbox','--disable-dev-shm-usage','--remote-debugging-port=0',f'--user-data-dir={profile}','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
 try:
  deadline=time.monotonic()+15
  while not portfile.exists() and time.monotonic()<deadline and proc.poll() is None:time.sleep(.05)
  port=portfile.read_text().splitlines()[0]
  return proc,p.chromium.connect_over_cdp('http://127.0.0.1:'+port)
 except:
  hard_stop(proc);raise
def open_game(b):
 page=b.contexts[0].new_page();page.on('pageerror',lambda e:d['errors'].append(str(e)))
 page.set_viewport_size({'width':width,'height':round(width*2.2)})
 page.goto(url,wait_until='domcontentloaded');page.wait_for_function('km328Booted',timeout=40000)
 assert page.evaluate('kmCanWriteSave()') and not page.evaluate('km325SaveBlocked')
 page.locator('#km3114Start').click()
 for _ in range(4):
  page.wait_for_timeout(260)
  if page.locator('#km329Next').is_visible():page.locator('#km329Next').click()
 page.wait_for_function("state.mode==='game'&&!km328Writing")
 return page
def read(t):
 return t.evaluate("""async()=>{const n=await km328ReadIdb();const k=x=>[x.coins,x.materials,!!x.look134.costumes.traveler];return {native:k(JSON.parse(n.raw)),local:k(JSON.parse(localStorage.getItem(SAVE_V32))),memory:k(state)};}""")
try:
 with tempfile.TemporaryDirectory(prefix='km-c03-disposable-') as temp,sync_playwright() as p:
  one=None;two=None
  try:
   profile=Path(temp)
   one,b=launch(p,profile);t=open_game(b)
   t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:4,coins:2000,materials:100,missionIndex:3,questRewards:['mission-0','mission-1','mission-2'],look134:km3134San(null)});if(!await km390Checkpoint())throw Error('seed');km3134UI('costume');}""")
   if pending:
    d['initial']=read(t)
    t.evaluate("""()=>{window.blockPulse=0;window.purchasePutAck=false;
     const db=km328Db, blocker=db.transaction(KM328_STORE,'readwrite'), store=blocker.objectStore(KM328_STORE);
     const keep=()=>{const req=store.get(SAVE_V32);req.onsuccess=()=>{window.blockPulse++;keep();};};keep();
     const p=IDBObjectStore.prototype,put=p.put;p.put=function(...args){const r=put.apply(this,args);r.addEventListener('success',()=>{window.purchasePutAck=true;},{once:true});return r;};
     document.querySelector('[data-lookact=unlock]').click();p.put=put;}""")
    t.wait_for_function("window.blockPulse>3&&km390Entering")
    t.wait_for_timeout(240)
    d['beforeKill']=t.evaluate("""()=>({local:(x=>[x.coins,x.materials,!!x.look134.costumes.traveler])(JSON.parse(localStorage.getItem(SAVE_V32))),memory:[state.coins,state.materials,!!state.look134.costumes.traveler],putAck:window.purchasePutAck,blockPulses:window.blockPulse})""")
    expected=[2000,100,False]
    assert d['initial']['native']==expected and d['beforeKill']['local']==d['beforeKill']['memory']==expected and not d['beforeKill']['putAck'] and d['beforeKill']['blockPulses']>3,d
   else:
    t.evaluate("""want=>{const db=km328Db,tr=db.transaction,p=IDBObjectStore.prototype,put=p.put;let target;
     if(!want)p.put=function(...args){const r=put.apply(this,args);if(this.transaction===target)this.transaction.abort();return r;};
     db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'&&!target){
       target=tx;const event=want?'complete':'abort';let cb;Object.defineProperty(tx,'on'+event,{configurable:true,set(f){cb=f},get(){return cb}});
       tx.addEventListener(event,()=>{window.nativeOutcome=event;},{once:true});}return tx;};
     document.querySelector('[data-lookact=unlock]').click();db.transaction=tr;p.put=put;}""",commit)
    t.wait_for_function('!!window.nativeOutcome&&km390Entering')
    d['beforeKill']=read(t);d['terminal']=t.evaluate('window.nativeOutcome')
    expected=[1900,92,True] if commit else [2000,100,False]
    assert d['beforeKill']==dict(native=expected,local=[2000,100,False],memory=[2000,100,False]),d
   hard_stop(one);d['exitCode']=one.returncode;assert one.returncode==-signal.SIGKILL
   two,b=launch(p,profile);t=open_game(b);d['afterReopen']=read(t)
   assert d['afterReopen']['local']==d['afterReopen']['memory']==d['afterReopen']['native']==expected,d
   if commit:assert t.evaluate("async()=>await km3134Change('costume','unlock','traveler')") is False
   assert not d['errors'];d['passed']=True
   b.close()
  finally:
   hard_stop(one);hard_stop(two)
except Exception as e:d['exception']=str(e)
finally:
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));srv.shutdown()
sys.exit(not d['passed'])
