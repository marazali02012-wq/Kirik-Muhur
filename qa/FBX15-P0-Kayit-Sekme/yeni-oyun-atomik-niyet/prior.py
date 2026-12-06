"""P0 reset transaction fault injection; only an offline synthetic profile."""
import hashlib,json,os,pathlib,sys
from playwright.sync_api import sync_playwright
root=pathlib.Path(".").resolve()
HTML_OK={"880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213":"V2 (eski)","c22315f49290b4cc4a61b90e4e4118f9fbbfe7c91689b1b98e4abbcc0bef1cef":"V3 atomik niyet","82b30d82b68bd84c8029afe12dd0de5359371313b4e81ce778e5add1683061f3":"V5 PvE HUD + gecit kenari"}
HTML_SHA=hashlib.sha256((root/"index.html").read_bytes()).hexdigest();assert HTML_SHA in HTML_OK,HTML_SHA
raw=(root/"seed.json").read_bytes()
assert hashlib.sha256(raw).hexdigest() in {"d8de7b5679b011f09651147869be50a350fb6de836ff4f3197342a10cc274c16","6d43170196a02b5e8d397f3445b1013b4f4a99640931dca321bb512bb75c2c33"}
record=json.loads(raw)["save"]
if not isinstance(record,str):record=json.dumps(record,ensure_ascii=False,separators=(",",":"))
uri=(root/"index.html").as_uri()
init="""(()=>{
const k='kirikMuhurQuestFlowV324Test', marker='kirikMuhurV324Fresh', s=Storage.prototype, i=IDBObjectStore.prototype;
const set=s.setItem, rem=s.removeItem, put=i.put, del=i.delete;window.attempts=[];window.deny='';
s.setItem=function(key,v){if(key===marker||key===k){attempts.push(['set',key===k?'local':'marker']);if((key===marker&&deny==='marker')||(key===k&&deny==='dual'))throw new DOMException('QA marker denied','QuotaExceededError');}return set.call(this,key,v)};
s.removeItem=function(key){if(key===marker||key===k){attempts.push(['remove',key===k?'local':'marker']);if(key===k&&(deny==='remove'||deny==='dual'))throw new DOMException('QA removal denied','SecurityError');}return rem.call(this,key)};
i.delete=function(key){if(key===k){attempts.push(['delete','idb']);if(deny==='idb'){const r=del.call(this,key);this.transaction.abort();return r;}}return del.call(this,key)};
i.put=function(v,key){if(key===k)attempts.push(['put','idb']);return put.call(this,v,key)};
window.records=(sample)=>new Promise((resolve,reject)=>{let q=indexedDB.open('kirikMuhurKayit',1);
 q.onupgradeneeded=()=>q.result.createObjectStore('kayit');q.onerror=()=>reject(String(q.error));
 q.onsuccess=()=>{let d=q.result,t=d.transaction('kayit',sample?'readwrite':'readonly'),o=t.objectStore('kayit');
 if(sample){set.call(localStorage,k,sample);rem.call(localStorage,marker);put.call(o,sample,k);}
 const r=o.get(k);t.onabort=()=>reject(String(t.error));t.oncomplete=()=>{d.close();resolve({local:localStorage.getItem(k),marker:localStorage.getItem(marker),idb:r.result??null,ops:[...attempts]});};
 };});
})()"""
def compact(d):
 out={}
 for k,v in d.items():
  if k in {"local","idb"} and v:
   a=json.loads(v);out[k]={"sha256":hashlib.sha256(v.encode()).hexdigest(),"mission":a["missionIndex"],"gold":a["coins"],"receipt":a["questRewards"].count("mission-4")}
  else:out[k]=v
 return out
def verify(d):
 for k in ("local","idb"):
  z=d[k]; assert z and (z["mission"],z["gold"],z["receipt"])==(16,4509,1),d
def run(width,case):
 dest=root/"evidence"/f"{width}-{case}";dest.mkdir(parents=True,exist_ok=True)
 e={"width":width,"case":case,"errors":[]}
 with sync_playwright() as p:
  c=p.chromium.launch(executable_path=os.environ["CHROME"],args=['--no-sandbox'])
  b=c.new_context(viewport={"width":width,"height":852 if width==393 else 800},has_touch=True,is_mobile=True,offline=True)
  b.add_init_script(init);t=b.new_page()
  def observe(page):page.on("pageerror", lambda x:e["errors"].append(str(x)))
  observe(t)
  def boot():t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted")
  def read():return compact(t.evaluate("records()"))
  try:
   t.goto(uri+"#onizleme");boot();t.evaluate("(data)=>records(data)",record)
   t.goto("about:blank");t.goto(uri);boot()
   t.locator("#km3114Start").tap()
   t.wait_for_function("async()=>{let r=await records();return r.local===r.idb&&r.local!==null;}")
   t.locator(".playerPortrait").tap();t.locator("#restartBtn").wait_for()
   t.evaluate("(c)=>{window.deny=c;attempts.length=0}",case)
   e["before"]=read();verify(e["before"])
   t.screenshot(path=dest/"before.jpg",quality=68)
   def accept(d):e["warning"]=d.message;d.accept()
   t.once("dialog",accept)
   if case=="success":
    with t.expect_navigation(wait_until="domcontentloaded"):
     t.locator("#restartBtn").tap()
    boot()
    t.wait_for_function("async()=>{let r=await records();return typeof km328Booted!=='undefined'&&km328Booted&&r.local===null&&r.idb===null&&r.marker==='1'}")
    e["after"]=read()
   else:
    t.locator("#restartBtn").tap()
    t.wait_for_function("()=>!km3178Resetting&&attempts.some(x=>x[0]==='delete')&&attempts.some(x=>x[0]==='remove'&&x[1]==='local')",timeout=12000)
    e["after"]=read()
   t.screenshot(path=dest/"reset.jpg",quality=68)
   t.close();t=b.new_page();observe(t);t.goto(uri);boot()
   if case!="success":
    e["reopen"]=read()
    e["start_disabled"]=t.locator("#km3114Start").is_disabled()
    e["recovered_both"]=all(e["reopen"].get(k) and e["reopen"][k]["mission"]==16 and e["reopen"][k]["receipt"]==1 for k in ("local","idb"))
    if e["recovered_both"] and not e["start_disabled"]:
     t.locator("#km3114Start").tap()
     assert not t.evaluate("deliverMissionAtNPC()")
     assert not t.evaluate("deliverMissionAtNPC()")
    t.screenshot(path=dest/"reopen.jpg",quality=68)
   else:
    e["reopen"]=read();assert (e["reopen"]["local"],e["reopen"]["idb"],e["reopen"]["marker"])==(None,None,"1")
   assert not e["errors"], e
   e["passed"]=True
  finally:
   (dest/"result.json").write_text(json.dumps(e,ensure_ascii=False,indent=2)+"\n");c.close()
if __name__=="__main__":run(int(sys.argv[1]),sys.argv[2])
