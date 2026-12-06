"""Offline Chromium; never point at a real player profile."""
import os
from prior import root,uri,record,init,compact,verify
if os.getenv('TEST_V4'): uri=(root/'v4.html').as_uri()
from close import gate,boot_condition
from playwright.sync_api import sync_playwright
import hashlib,os,sys,json
assert hashlib.sha256((root/'v2.html').read_bytes()).hexdigest()=='880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213'
v2=(root/'v2.html').as_uri()
width,case=int(sys.argv[1]),sys.argv[2]
out=root/('boundary-v4' if os.getenv('TEST_V4') else 'boundary')/f'{width}-{case}';out.mkdir(parents=True,exist_ok=True)
access="""(edit)=>new Promise((resolve,reject)=>{const q=indexedDB.open('kirikMuhurKayit',1);q.onerror=()=>reject(q.error);q.onsuccess=()=>{
const d=q.result,t=d.transaction('kayit',edit?'readwrite':'readonly'),o=t.objectStore('kayit'),k='kirikMuhurQuestFlowV324Test.resetIntent.v1';
if(edit){if(edit.kind==='null')o.put(null,k);if(edit.kind==='undefined')o.put(undefined,k);if(edit.kind==='version')o.put({version:2,expected:edit.record},k);if(edit.kind==='corrupt')o.put({version:1,expected:'{'},k)};
const value=o.get(k), n=o.count(k);
t.oncomplete=()=>{d.close();resolve({present:n.result===1,value:value.result??null})};t.onabort=()=>reject(t.error)
}})"""
r={'width':width,'case':case,'errors':[]}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':852 if width==393 else 800},has_touch=True,is_mobile=True,offline=True)
 c.add_init_script(init+';'+"""(()=>{const open=IDBFactory.prototype.open;window.lockOpens=0;IDBFactory.prototype.open=function(name,...args){if(name.endsWith('.session'))lockOpens++;return open.call(this,name,...args)}})()""")
 def pg(u,ready=True):
  t=c.new_page();t.on('pageerror',lambda e:r['errors'].append(str(e)));t.goto(u,wait_until='domcontentloaded')
  if ready:t.wait_for_function(boot_condition,timeout=25000)
  return t
 def disk(t):return compact(t.evaluate('records()'))
 def intent(t):return t.evaluate(access,None)
 def screen(t):return t.evaluate("()=>({blocked:km3177BootUnsafe,owner:kmCanWriteSave(),disabled:document.querySelector('#km3114Start').disabled,issue:km325LoadIssue})")
 try:
  a=pg(uri+'#onizleme');a.evaluate('x=>records(x)',record)
  if case in ('null','undefined','corrupt','version'): a.evaluate(access,{'kind':case,'record':record})
  a.close()
  if case=='pending-downgrade':
   a=pg(uri);a.locator('#km3114Start').tap()
   a.wait_for_function('async()=>{const x=await records();return x.local&&x.local===x.idb}')
   a.locator('.playerPortrait').tap();a.evaluate(gate,'success');a.once('dialog',lambda d:d.accept())
   a.locator('#restartBtn').tap();a.wait_for_function('resetGate.held')
   assert a.evaluate('resetGate.event')=='complete'
   t=pg(v2,False);t.wait_for_function("typeof kmCanWriteSave==='function'&&lockOpens>0&&!kmCanWriteSave()")
   r['waiting']=disk(t);r['pending']=intent(t)['present']
   assert r['pending'] and r['waiting']['idb'] is None
   a.close();t.wait_for_function(boot_condition,timeout=25000)
   r['v2']=disk(t);r['v2screen']=screen(t);r['intentRetained']=intent(t)['present']
   t.screenshot(path=out/'observed.jpg',quality=62)
   t.close()
   t=pg(uri);r['v3']=disk(t);r['v3screen']=screen(t);r['verdict']='RED: V2 reinstate' if (r['v2']['idb'] is not None and r['v3screen']['blocked']) else 'OTHER'
   assert r['verdict'].startswith('RED'),r
  elif case=='clean-downgrade':
   a=pg(uri);verify(disk(a));assert not intent(a)['present'];a.close()
   t=pg(v2);verify(disk(t));assert not screen(t)['blocked'] and not intent(t)['present']
   t.locator('#km3114Start').tap();assert not t.evaluate('deliverMissionAtNPC()') and not t.evaluate('deliverMissionAtNPC()')
   r['v2']=disk(t);verify(r['v2']);t.close()
   t=pg(uri);r['v3']=disk(t);verify(r['v3']);assert not screen(t)['blocked'];r['verdict']='PASS'
  else:
   t=pg(uri);r['screen']=screen(t);r['disk']=disk(t);r['intentPresent']=intent(t)['present']
   verify(r['disk']);assert r['intentPresent']
   assert r['disk']['local']['sha256']==r['disk']['idb']['sha256'],r
   if r['screen']['blocked']: assert not r['disk']['ops'] and r['disk']['local']['sha256']==hashlib.sha256(record.encode()).hexdigest(),r
   r['verdict']='PASS' if r['screen']['blocked'] and r['screen']['disabled'] else 'RED: malformed intent ignored'
   if case not in ('null','undefined') or os.getenv('TEST_V4'):assert r['verdict']=='PASS',r
  t.screenshot(path=out/('v3.jpg' if case=='pending-downgrade' else 'observed.jpg'),quality=61)
  assert not r['errors'],r
 finally:
  (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  b.close()
