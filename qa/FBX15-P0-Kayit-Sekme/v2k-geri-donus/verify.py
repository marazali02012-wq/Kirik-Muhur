"""Local Playwright tests: never connect to a player profile or live services."""
import hashlib,json,os,sys
from playwright.sync_api import sync_playwright
from prior import root,uri,record,init,compact,verify
from close import gate,boot_condition
rollback=(root/'rollback.html').as_uri()
assert hashlib.sha256((root/'rollback.html').read_bytes()).hexdigest()=='d0ffe573dd99781dae62d6c885a38c9930c41dc4b9c354e5b63ccaefe48f91d9'
w,kind=int(sys.argv[1]),sys.argv[2]
d=root/'results'/f'{w}-{kind}';d.mkdir(parents=True,exist_ok=True);res={'w':w,'case':kind,'errors':[]}
extra="""(()=>{
 const open=IDBFactory.prototype.open,key=IDBObjectStore.prototype.getKey;
 window.lockOpens=0;
 IDBFactory.prototype.open=function(name,...a){if(name.endsWith('.session'))lockOpens++;return open.call(this,name,...a)};
 IDBObjectStore.prototype.getKey=function(k){if(location.pathname.endsWith('rollback.html')&&location.hash==='#key-fault'&&String(k).endsWith('.resetIntent.v1'))throw new DOMException('QA read fault','InvalidStateError');return key.call(this,k)}
})()"""
access="""(edit)=>new Promise((yes,no)=>{const q=indexedDB.open('kirikMuhurKayit',1);q.onerror=()=>no(q.error);q.onsuccess=()=>{
const db=q.result,tx=db.transaction('kayit',edit?'readwrite':'readonly'),o=tx.objectStore('kayit'),k='kirikMuhurQuestFlowV324Test.resetIntent.v1';
if(edit)o.put(null,k);
const v=o.get(k), n=o.count(k);
tx.oncomplete=()=>{db.close();yes({has:n.result===1,value:v.result??null})};tx.onabort=()=>no(tx.error)
}})"""
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True,offline=True)
 c.add_init_script(init+';'+extra)
 def boot(t):t.wait_for_function(boot_condition,timeout=24000)
 def start(u,waiting=False,deny=None):
  t=c.new_page();t.on('pageerror',lambda e:res['errors'].append(str(e)))
  if deny:t.add_init_script(f"window.deny='{deny}'")
  t.goto(u,wait_until='domcontentloaded')
  if not waiting:boot(t)
  return t
 def state(t):return t.evaluate("""()=>({blocked:km3177BootUnsafe,owner:kmCanWriteSave(),disabled:document.querySelector('#km3114Start').disabled,issue:km325LoadIssue})""")
 def disk(t):return t.evaluate('records()')
 def same(x,y):return all(x[k]==y[k] for k in ('local','idb','marker'))
 def no_writes(t):
  t.evaluate("()=>{attempts.length=0;save();km328Mirror('QA-NOT-A-SAVE');km3178RecoverAmbiguous()}")
  assert not disk(t)['ops']
 def prove_play(t):
  assert state(t)['owner'] and not state(t)['blocked']
  t.locator('#km3114Start').tap()
  assert not t.evaluate('deliverMissionAtNPC()')
  assert not t.evaluate('deliverMissionAtNPC()')
  t.wait_for_function("async()=>{const r=await records();return r.local&&r.local===r.idb}")
  verify(compact(disk(t)))
 try:
  a=start(uri+'#onizleme');a.evaluate('x=>records(x)',record)
  if kind=='null':a.evaluate(access,True)
  a.close()
  if kind in ('pending','abort','remove-denied'):
   a=start(uri);a.locator('#km3114Start').tap()
   a.wait_for_function("async()=>{const r=await records();return r.local&&r.local===r.idb}")
   a.locator('.playerPortrait').tap();a.evaluate(gate,'abort' if kind=='abort' else 'success')
   a.once('dialog',lambda z:z.accept());a.locator('#restartBtn').tap();a.wait_for_function('resetGate.held')
   assert a.evaluate('resetGate.event')==('abort' if kind=='abort' else 'complete')
   t=start(rollback,True);t.wait_for_function("typeof kmCanWriteSave==='function'&&lockOpens>0&&!kmCanWriteSave()")
   assert a.evaluate('kmCanWriteSave()')
   before=disk(t); intent=t.evaluate(access,None)
   res['waiting']=compact(before)
   assert intent['has']==(kind!='abort')
   if intent['has']:assert intent['value']['expected']==before['local'] and before['idb'] is None
   else:verify(compact(before))
   a.close();boot(t);res['old']=state(t)
   if kind=='abort':
    prove_play(t);t.screenshot(path=d/'old.jpg',quality=60);res['after']=compact(disk(t))
   else:
    assert res['old']['blocked'] and res['old']['owner'] and res['old']['disabled']
    assert 'sıfırlama bekliyor' in res['old']['issue']
    assert same(before,disk(t)) and not disk(t)['ops'] and t.evaluate(access,None)==intent
    t.screenshot(path=d/'old.jpg',quality=64)
    no_writes(t);assert same(before,disk(t))
    t.close()
    t=start(uri,deny='remove' if kind=='remove-denied' else None)
    ra=disk(t);res['new']=state(t);res['after']=compact(ra)
    assert res['new']['owner'] and not t.evaluate(access,None)['has']
    if kind=='pending':
     assert (ra['local'],ra['idb'],ra['marker'])==(None,None,'1') and not res['new']['blocked']
    else:
     verify(compact(ra));assert ra['local']==ra['idb']==before['local'] and ra['marker'] is None and res['new']['blocked']
     t.close();t=start(rollback);prove_play(t);res['reopened']=compact(disk(t))
   t.screenshot(path=d/'final.jpg',quality=64)
  elif kind in ('null','key-fault'):
   t=start(rollback+('#key-fault' if kind=='key-fault' else ''));res['old']=state(t)
   assert res['old']['blocked'] and res['old']['disabled']
   ra=disk(t);assert ra['local']==ra['idb']==record and not ra['ops']
   assert t.evaluate(access,None)['has']==(kind=='null')
   no_writes(t)
   t.screenshot(path=d/'old.jpg',quality=60)
   res['after']=compact(disk(t))
  elif kind=='clean':
   t=start(rollback);prove_play(t)
   old=disk(t);assert not t.evaluate(access,None)['has']
   assert t.evaluate('km328Reset()') is False
   assert same(old,disk(t))
   t.close();t=start(uri);prove_play(t)
   res['after']=compact(disk(t))
   t.screenshot(path=d/'final.jpg',quality=60)
  else:raise ValueError(kind)
  assert not res['errors'],res
  res['passed']=True
 finally:
  (d/'result.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');b.close()
