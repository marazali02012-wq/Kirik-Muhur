"""Real same-origin two-tab handoff from the native collection candidate."""
import json,sys,os,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True);width=int(sys.argv[3]);mode=sys.argv[4]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(src.resolve().parent)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/{src.name}'
data=dict(width=width,mode=mode,errors=[],passed=False)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
 a=c.new_page(); d=c.new_page()
 for t in (a,d):t.on('pageerror',lambda e:data['errors'].append(str(e)))
 def start(t):
  t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(270)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'&&!km328Writing",timeout=18000)
 def result(t):return t.evaluate("""async()=>{const r=await km328ReadIdb();const raw=localStorage.getItem(SAVE_V32);const get=x=>[x.coins,x.materials,!!x.look134.costumes.traveler];return {owner:kmCanWriteSave(),game:state.mode,local:get(JSON.parse(raw)),native:r.raw?get(JSON.parse(r.raw)):null,memory:state.classId?get(state):null};}""")
 try:
  a.goto(url,wait_until='domcontentloaded');start(a)
  a.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:4,coins:2000,materials:100,missionIndex:3,questRewards:['mission-0','mission-1','mission-2'],look134:km3134San(null)});if(!await km390Checkpoint())throw Error('seed');km3134UI('costume');}""")
  a.evaluate("""mode=>{const db=km328Db,tr=db.transaction;let hold=false;const proto=IDBObjectStore.prototype,put=proto.put;let targetTx=null;
    if(mode==='abort')proto.put=function(...args){const r=put.apply(this,args);if(this.transaction===targetTx)this.transaction.abort();return r;};
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'&&!hold){hold=true;const attr=mode==='abort'?'onabort':'oncomplete',ev=mode==='abort'?'abort':'complete';let cb;Object.defineProperty(tx,attr,{configurable:true,set(f){cb=f},get(){return cb}});
      tx.addEventListener(ev,()=>{window.releaseLook=()=>cb?.()},{once:true});
      targetTx=tx;
    }return tx};
    document.querySelector('[data-lookact=unlock]').click();db.transaction=tr;proto.put=put;
  }""",mode)
  a.wait_for_function("!!window.releaseLook&&km390Entering")
  d.goto(url,wait_until='domcontentloaded');d.wait_for_function("typeof kmCanWriteSave==='function'")
  gate=a.evaluate("({owner:kmCanWriteSave(),pending:km390Entering,costume:!!state.look134.costumes.traveler,coins:state.coins})")
  data['gate']=gate;assert gate==dict(owner=True,pending=True,costume=False,coins=2000),gate
  assert not d.evaluate('kmCanWriteSave()')
  a.evaluate('window.releaseLook()');start(d)
  a.wait_for_function("!kmCanWriteSave()&&km325SaveBlocked")
  last=result(d);data['newOwner']=last;data['oldOwner']=result(a)
  expected=[1900,92,True] if mode=='commit' else [2000,100,False]
  assert last['owner'] and last['native']==last['local']==last['memory']==expected,last
  assert a.evaluate("async()=>await km3134Change('costume','unlock','traveler')") is False
  assert not data['oldOwner']['owner'] and result(d)==last
  d.evaluate("km3134UI('costume')");d.screenshot(path=str(out/'new-owner.png'))
  assert not data['errors'];data['passed']=True
 except Exception as e:data['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));print(json.dumps(data,ensure_ascii=False)); c.close();b.close()
srv.shutdown()
sys.exit(not data['passed'])
