"""Inject malformed bytes into a cloned Chromium save, then exercise real startup and quarantine."""
import argparse,hashlib,json,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
SHA='880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213'
BAD='{"qa_deliberately_truncated_record":'
PROBE="""()=>{
 const key='kirikMuhurQuestFlowV324Test',dbName='kirikMuhurKayit',set=Storage.prototype.setItem;
 window.__quarantineFails=0;
 Storage.prototype.setItem=function(k,...a){if(window.name==='deny-quarantine'&&this===localStorage&&typeof k==='string'&&k.startsWith(key)&&k.includes('bozukYedek')||window.name==='deny-quarantine'&&this===localStorage&&typeof k==='string'&&k.startsWith(key)&&k.includes('idbBozukYedek')){window.__quarantineFails++;throw new DOMException('QA quarantine full','QuotaExceededError');}return set.call(this,k,...a);};
 window.__qaStorage=(mode,bad)=>new Promise((resolve,reject)=>{
   const k=key,req=indexedDB.open(dbName,1);
   req.onerror=reject;req.onsuccess=()=>{
    const db=req.result,tx=db.transaction('kayit',mode==='idb'?'readwrite':'readonly'),os=tx.objectStore('kayit'),get=mode==='idb'?null:os.get(k);
    if(mode==='local')set.call(localStorage,k,bad);
    if(mode==='idb')os.put(bad,k);
    tx.oncomplete=()=>{db.close();resolve({local:localStorage.getItem(k),idb:get?.result??bad,
      localBak:localStorage.getItem(k+'_bozukYedek'),idbBak:localStorage.getItem(k+'_idbBozukYedek')});};
    tx.onabort=()=>{db.close();reject('probe aborted');};
   };
 });
}"""
READ="""()=>({mode:state.mode,unsafe:km3177BootUnsafe,blocked:km325SaveBlocked,msg:km325LoadIssue,
 disabled:$('km3114Start').disabled,gold:state.coins,mission:state.missionIndex,manual:km3156Manual(),
 receipt:state.questRewards.filter(x=>x==='mission-4').length,quarantineFails:window.__quarantineFails})"""
def record(s):
 if s is None:return None
 d={'bytes':len(s.encode()),'sha':hashlib.sha256(s.encode()).hexdigest(),'isInjectedBytes':s==BAD}
 if s!=BAD:
  f=json.loads(s);d.update(mission=f['missionIndex'],gold=f['coins'],receipt=f['questRewards'].count('mission-4'),manual=f['manual156'])
 return d
def slim(o):return {k:record(v) for k,v in o.items()}
def check(s):
 v=record(s)
 assert (v['mission'],v['gold'],v['receipt'],v['manual'])==(5,691,1,True),v
def run(a):
 assert hashlib.sha256(a.html.read_bytes()).hexdigest()==SHA
 a.out.mkdir(parents=True,exist_ok=True);shutil.copytree(a.seed,a.profile)
 ev={'width':a.width,'side':a.side,'denyQuarantine':a.deny,'errors':[]}
 with sync_playwright() as g:
  c=g.chromium.launch_persistent_context(a.profile.resolve(),executable_path=str(a.chromium),args=['--no-sandbox'],
    viewport={'width':a.width,'height':800 if a.width==360 else 852},has_touch=True,is_mobile=True,offline=True)
  c.add_init_script('('+PROBE+')();')
  p=c.pages[0];p.on('pageerror',lambda e:ev['errors'].append(str(e)))
  uri=a.html.resolve().as_uri()
  def boot():p.wait_for_function("()=>typeof km328Booted!=='undefined'&&km328Booted",timeout=18000)
  read=lambda:p.evaluate("window.__qaStorage('read')")
  try:
   p.goto(uri+'#onizleme');boot()
   orig=read();ev['before']=slim(orig)
   for k in ('local','idb'):check(orig[k])
   p.evaluate("a=>window.__qaStorage(a[0],a[1])",[a.side,BAD])
   injected=read();ev['injected']=slim(injected)
   assert injected[a.side]==BAD and injected['idb' if a.side=='local' else 'local']==orig['idb' if a.side=='local' else 'local'],ev
   p.evaluate("deny=>{window.name=deny?'deny-quarantine':''}",a.deny)
   p.goto('about:blank');p.goto(uri);boot()
   r=p.evaluate(READ);ev['afterBoot']=r
   if a.deny:
    assert r['unsafe'] and r['blocked'] and r['disabled'] and r['quarantineFails']>0,r
    assert read()==injected,ev
    p.screenshot(path=a.out/'01-warning.jpg',quality=83)
    p.evaluate("window.name=''")
    p.get_by_text('KAYDI TEKRAR KONTROL ET',exact=True).tap();boot()
   assert not p.evaluate('km3177BootUnsafe'),ev
   p.locator('#km3114Start').tap();p.wait_for_function("state.mode==='game'")
   after=p.evaluate(READ);ev['active']=after
   assert (after['mission'],after['gold'],after['receipt'],after['manual'])==(5,691,1,True),after
   p.wait_for_function("async()=>{const m=await window.__qaStorage('read');try{return JSON.parse(m.local).missionIndex===5&&JSON.parse(m.idb).missionIndex===5}catch(e){return false}}",timeout=10000)
   restored=read();ev['restored']=slim(restored)
   for k in ('local','idb'):check(restored[k])
   assert restored['localBak' if a.side=='local' else 'idbBak']==BAD,ev
   p.screenshot(path=a.out/'02-restored.jpg',quality=85)
   for _ in range(2):assert not p.evaluate('deliverMissionAtNPC()')
   p.reload();boot();p.locator('#km3114Start').tap()
   final=read();ev['reopen']=slim(final)
   for k in ('local','idb'):check(final[k])
   assert final['localBak' if a.side=='local' else 'idbBak']==BAD and not ev['errors'],ev
   ev['pass']=True
  finally:
   (a.out/'kanit.json').write_text(json.dumps(ev,ensure_ascii=False,indent=2)+'\n');c.close()
 print(a.width,a.side,a.deny,after['gold'],ev['pass'])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('html','chromium','seed','profile','out'):p.add_argument(k,type=Path)
 p.add_argument('--width',required=True,type=int);p.add_argument('--side',required=True,choices=('local','idb'))
 p.add_argument('--deny',action='store_true')
 run(p.parse_args())
