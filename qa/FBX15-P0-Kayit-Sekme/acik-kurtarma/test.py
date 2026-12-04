"""Isolated real Chromium explicit recovery: fresh-game marker vs verified old IDB."""
import hashlib,json,pathlib,sys,os
from playwright.sync_api import sync_playwright
root=pathlib.Path(".").resolve(); html=root/"index.html"; uri=html.as_uri()
assert hashlib.sha256(html.read_bytes()).hexdigest()=="880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213"
assert hashlib.sha256((root/"seed.json").read_bytes()).hexdigest()=="d8de7b5679b011f09651147869be50a350fb6de836ff4f3197342a10cc274c16"
fixture=json.loads((root/"seed.json").read_text())
record=fixture["save"]
if not isinstance(record,str):record=json.dumps(record,ensure_ascii=False,separators=(",",":"))
INIT="""(()=>{
 const k='kirikMuhurQuestFlowV324Test',fresh='kirikMuhurV324Fresh', S=Storage.prototype, I=IDBObjectStore.prototype;
 const rawSet=S.setItem, rawRemove=S.removeItem, rawPut=I.put;
 window.attempts=[];window.denyPrimary=false;
 for(const f of ['setItem','removeItem']){const n=S[f];S[f]=function(key,...args){if(key===k||key===fresh){window.attempts.push(f+':'+(key===k?'local':'flag'));if(window.denyPrimary&&key===k)throw new DOMException('QA write denied','QuotaExceededError')}return n.call(this,key,...args);}}
 for(const f of ['put','delete']){const n=I[f];I[f]=function(...args){if(args[f==='put'?1:0]===k)window.attempts.push(f+':idb');return n.apply(this,args);}}
 window.records=(fixture)=>new Promise((resolve,reject)=>{
 const q=indexedDB.open('kirikMuhurKayit',1);q.onupgradeneeded=()=>q.result.createObjectStore('kayit');q.onerror=()=>reject(String(q.error));
 q.onsuccess=()=>{const d=q.result,t=d.transaction('kayit',fixture?'readwrite':'readonly'),s=t.objectStore('kayit');
 if(fixture){rawRemove.call(localStorage,k);rawSet.call(localStorage,fresh,'1');rawPut.call(s,fixture,k)}
 const g=s.get(k);t.onabort=()=>reject(String(t.error));t.oncomplete=()=>{d.close();resolve({local:localStorage.getItem(k),marker:localStorage.getItem(fresh),idb:g.result,ops:[...window.attempts]})};};
 });
})()"""
state="""()=>({unsafe:km3177BootUnsafe,blocked:km325SaveBlocked,owner:kmCanWriteSave(),mode:state.mode,gold:state.coins,mission:state.missionIndex,receipt:state.questRewards.filter(x=>x==='mission-4').length,disabled:$('km3114Start').disabled,screen:$('app').dataset.kmScreen,msg:$('km3114StartInfo').textContent,recover:!!$('km3178Recover'),newGame:!!$('km3115New')})"""
def digest(v):return hashlib.sha256(v.encode()).hexdigest() if v is not None else None
def compact(d):return {**d,"local":digest(d["local"]),"idb":digest(d["idb"])}
def run(w,case):
 out=root/'evidence'/f'{w}-{case}';out.mkdir(parents=True,exist_ok=True)
 ev={'width':w,'case':case,'pageErrors':[]}
 with sync_playwright() as p:
  c=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
  b=c.new_context(viewport={'width':w,'height':852 if w==393 else 800},has_touch=True,is_mobile=True,offline=True)
  b.add_init_script(INIT);t=b.new_page()
  t.on('pageerror',lambda e:ev['pageErrors'].append(str(e)))
  boot=lambda tab=None:(tab or t).wait_for_function("()=>typeof km328Booted!=='undefined'&&km328Booted",timeout=17000)
  read=lambda tab=None:(tab or t).evaluate("window.records()")
  def untouched(tab=t,ops=()):
   d=read(tab);assert [d["local"],d["marker"],d["idb"],d["ops"]]==[None,'1',record,list(ops)],compact(d);return compact(d)
  try:
   t.goto(uri+'#onizleme');boot();t.evaluate("d=>window.records(d)",record)
   t.goto('about:blank');t.goto(uri);boot()
   st=t.evaluate(state);assert st["unsafe"] and st["owner"] and st["blocked"] and st["disabled"] and st["recover"] and not st["newGame"],st
   ev["initial"]=untouched()
   rec=lambda: t.get_by_role("button",name="GÜVENLİ KAYDI KURTAR",exact=True)
   if case=="cancel":
    t.once("dialog",lambda d:d.dismiss());rec().tap()
    ev["cancel"]=untouched();assert t.evaluate(state)["disabled"]
    t.screenshot(path=out/"warning.jpg",quality=78)
    t.get_by_text("KAYDI TEKRAR KONTROL ET",exact=True).tap();boot()
    ev["retry"]=untouched()
   if case=="deny":
    t.evaluate("window.denyPrimary=true")
    t.once("dialog",lambda d:d.accept());rec().tap()
    ev["denied"]=untouched(ops=("setItem:local",))
    assert t.evaluate(state)["disabled"] and t.evaluate(state)["recover"]
    t.screenshot(path=out/"warning.jpg",quality=78);t.evaluate("window.denyPrimary=false")
   if case=="two":
    other=b.new_page();other.on('pageerror',lambda e:ev["pageErrors"].append(str(e)));other.goto(uri);boot(other)
    second=other.evaluate(state);old=t.evaluate(state)
    ev["handoff"]={"old":old,"new":second}
    assert second["owner"] and second["disabled"] and second["recover"] and not old["owner"],ev["handoff"]
    ev["second"]=untouched(other)
    ev["staleBefore"]=untouched()
    unexpected=[]
    t.once("dialog",lambda d:(unexpected.append(d.message),d.dismiss()))
    if old["recover"]:rec().tap()
    assert not unexpected,unexpected
    ev["staleAfter"]=untouched()
    assert ev["staleBefore"]==ev["staleAfter"]
    t.screenshot(path=out/"warning.jpg",quality=78);t.close();t=other
   t.once("dialog",lambda d:d.accept());rec().tap()
   t.wait_for_function("()=>!km3177BootUnsafe&&!$('km3114Start').disabled")
   t.locator("#km3114Start").tap()
   t.wait_for_function("document.querySelector('#app').dataset.kmScreen==='world'")
   t.wait_for_function("""async()=>{const r=await window.records();return !!r.local&&!r.marker&&JSON.parse(r.idb||"{}").missionIndex===16}""")
   for _ in range(2):assert not t.evaluate("deliverMissionAtNPC()")
   t.reload();boot();t.locator("#km3114Start").tap()
   latest=read()
   for name in ('local','idb'):
    k=json.loads(latest[name]);assert (k["missionIndex"],k["coins"],k["questRewards"].count("mission-4"))==(16,4509,1)
   assert latest["marker"] is None and not ev["pageErrors"],ev
   ev["final"]=compact(latest);ev["state"]=t.evaluate(state);ev["pass"]=True
   t.screenshot(path=out/"restored.jpg",quality=78)
  finally:
   (out/"result.json").write_text(json.dumps(ev,ensure_ascii=False,indent=2)+"\n");c.close()
if __name__=="__main__":run(int(sys.argv[1]),sys.argv[2])
