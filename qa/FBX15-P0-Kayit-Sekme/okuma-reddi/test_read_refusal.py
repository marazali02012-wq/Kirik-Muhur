"""Real Chromium interlock when an existing save cannot be read at startup."""
import argparse,hashlib,json,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

SHA='880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213'
PROBE="""(kind)=>{
 const key='kirikMuhurQuestFlowV324Test', dbName='kirikMuhurKayit';
 const get=Storage.prototype.getItem,set=Storage.prototype.setItem,remove=Storage.prototype.removeItem;
 const getIdb=IDBObjectStore.prototype.get,put=IDBObjectStore.prototype.put,del=IDBObjectStore.prototype.delete;
 const active=()=>window.name!=='qa-read-recovered';
 window.__qaCount={local:0,idb:0,writes:0,deletes:0};
 Storage.prototype.getItem=function(k){if(active()&&kind==='local'&&this===localStorage&&k===key){window.__qaCount.local++;throw new DOMException('QA read denied','SecurityError');}return get.call(this,k);};
 IDBObjectStore.prototype.get=function(k){if(active()&&kind==='idb'&&this.transaction.db.name===dbName&&k===key){window.__qaCount.idb++;throw new DOMException('QA read denied','InvalidStateError');}return getIdb.call(this,k);};
 Storage.prototype.setItem=function(k,...a){if(this===localStorage&&k===key)window.__qaCount.writes++;return set.call(this,k,...a);};
 Storage.prototype.removeItem=function(k,...a){if(this===localStorage&&k===key)window.__qaCount.deletes++;return remove.call(this,k,...a);};
 IDBObjectStore.prototype.put=function(v,k){if(this.transaction.db.name===dbName&&k===key)window.__qaCount.writes++;return put.call(this,v,k);};
 IDBObjectStore.prototype.delete=function(k){if(this.transaction.db.name===dbName&&k===key)window.__qaCount.deletes++;return del.call(this,k);};
 window.__qaRaw=()=>new Promise((resolve,reject)=>{
   const l=get.call(localStorage,key),req=indexedDB.open(dbName,1);req.onerror=reject;
   req.onsuccess=()=>{const db=req.result,tx=db.transaction('kayit'),r=getIdb.call(tx.objectStore('kayit'),key);
    tx.oncomplete=()=>{db.close();resolve([l,r.result]);};tx.onabort=()=>{db.close();reject('probe aborted');};};
 });
}"""
READ="""()=>({mode:state.mode,unsafe:km3177BootUnsafe,blocked:km325SaveBlocked,msg:km325LoadIssue,
 disabled:$('km3114Start').disabled,gold:state.coins,mission:state.missionIndex,
 manual:km3156Manual(),receipt:state.questRewards.filter(x=>x==='mission-4').length,counters:window.__qaCount})"""
def brief(raw):
 return {k:{"bytes":len(s.encode()),"sha":hashlib.sha256(s.encode()).hexdigest(),"mission":x['missionIndex'],
            "gold":x['coins'],"receipt":x['questRewards'].count('mission-4'),"manual":x['manual156']}
          for k,s in zip(['local','idb'],raw) for x in [json.loads(s)]}
def run(a):
 assert hashlib.sha256(a.html.read_bytes()).hexdigest()==SHA
 a.out.mkdir(parents=True,exist_ok=True);shutil.copytree(a.seed,a.profile)
 ev={'width':a.width,'method':a.store,'errors':[]}
 with sync_playwright() as g:
  c=g.chromium.launch_persistent_context(a.profile.resolve(),executable_path=str(a.chromium),args=['--no-sandbox'],
    viewport={'width':a.width,'height':800 if a.width==360 else 852},has_touch=True,is_mobile=True,offline=True)
  c.add_init_script('('+PROBE+')('+json.dumps(a.store)+');')
  p=c.pages[0];p.on('pageerror',lambda e:ev['errors'].append(str(e)))
  wait=lambda:p.wait_for_function("()=>typeof km328Booted!=='undefined'&&km328Booted",timeout=20000)
  try:
   p.goto(a.html.resolve().as_uri());wait()
   ev['blocked']=p.evaluate(READ);b=ev['blocked']
   assert b['mode']=='select' and b['unsafe'] and b['blocked'] and b['disabled'] and b['counters'][a.store]>0,b
   assert b['counters']['writes']==b['counters']['deletes']==0,b
   old=p.evaluate('window.__qaRaw()');ev['before']=brief(old)
   for v in ev['before'].values():assert (v['mission'],v['gold'],v['receipt'],v['manual'])==(5,691,1,True),ev
   p.screenshot(path=a.out/'01-blocked.jpg',quality=84)
   p.get_by_text('KAYDI TEKRAR KONTROL ET',exact=True).tap();wait()
   ev['retryStillDenied']=p.evaluate(READ);r=ev['retryStillDenied']
   assert r['unsafe'] and r['blocked'] and r['counters'][a.store]>0 and r['counters']['writes']==r['counters']['deletes']==0,r
   assert p.evaluate('window.__qaRaw()')==old,ev
   p.evaluate("window.name='qa-read-recovered'")
   p.get_by_text('KAYDI TEKRAR KONTROL ET',exact=True).tap();wait()
   ev['recovered']=p.evaluate(READ);assert not ev['recovered']['unsafe'] and not ev['recovered']['disabled'],ev
   p.locator('#km3114Start').tap();p.wait_for_function("state.mode==='game'")
   s=p.evaluate(READ);ev['active']=s
   assert (s['mission'],s['gold'],s['receipt'],s['manual'])==(5,691,1,True),ev
   p.screenshot(path=a.out/'02-reopened.jpg',quality=84)
   for _ in range(2):assert not p.evaluate('deliverMissionAtNPC()')
   final=brief(p.evaluate('window.__qaRaw()'));ev['final']=final
   assert all((z['mission'],z['gold'],z['receipt'],z['manual'])==(5,691,1,True) for z in final.values()) and not ev['errors'],ev
   ev['duplicatesRejected']=2;ev['pass']=True
  finally:
   (a.out/'kanit.json').write_text(json.dumps(ev,ensure_ascii=False,indent=2)+'\n')
   c.close()
 print(a.width,a.store,b['msg'],s['gold'])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('html','chromium','seed','profile','out'):p.add_argument(k,type=Path)
 p.add_argument('--width',required=True,type=int);p.add_argument('--store',required=True,choices=('local','idb'))
 run(p.parse_args())
