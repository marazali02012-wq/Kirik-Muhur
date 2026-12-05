"""Offline only: a different new local record appears after native completion."""
import json,os,sys
from playwright.sync_api import sync_playwright
from prior import root,uri,record,init,compact,verify
from close import gate
width=int(sys.argv[1]); out=root/'evidence-conflict'/str(width);out.mkdir(parents=True,exist_ok=True)
r={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':800 if width==360 else 852},has_touch=True,is_mobile=True,offline=True)
 c.add_init_script(init)
 def boot(t):t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=22000)
 try:
  a=c.new_page();a.goto(uri+'#onizleme');boot(a);a.evaluate('data=>records(data)',record);a.goto(uri);boot(a);a.locator('#km3114Start').tap()
  a.wait_for_function('async()=>{const r=await records();return r.local&&r.local===r.idb}')
  a.locator('.playerPortrait').tap();a.evaluate(gate,'success');a.once('dialog',lambda d:d.accept());a.locator('#restartBtn').tap()
  a.wait_for_function('resetGate.held');assert a.evaluate('resetGate.event')=='complete'
  incoming=c.new_page();incoming.goto(uri+'#onizleme');boot(incoming)
  pending=incoming.evaluate("()=>km328Open().then(db=>{return new Promise((resolve,reject)=>{const tx=db.transaction('kayit','readonly'),q=tx.objectStore('kayit').get(KM328_RESET_INTENT);tx.onabort=reject;tx.oncomplete=()=>{db.close();resolve(q.result?.expected===localStorage.getItem(SAVE_V32));};});})")
  assert pending
  incoming.evaluate("""()=>{const x=JSON.parse(localStorage.getItem(SAVE_V32));x.coins=7777;x.savedAt+=10000;localStorage.setItem(SAVE_V32,JSON.stringify(x));}""")
  incoming.close();a.close()
  t=c.new_page();t.goto(uri);boot(t);state=t.evaluate("()=>({blocked:km3177BootUnsafe,owner:kmCanWriteSave(),problem:km325LoadIssue})")
  disk=compact(t.evaluate("records()"))
  intent=t.evaluate("async()=>{const r=await km328ReadIdb();const a=r.intent;return {valid:r.ok&&km328IntentValid(a),storedCoins:a?JSON.parse(a.expected).coins:null};}")
  assert state['owner'] and state['blocked'] and disk['local']['gold']==7777 and disk['idb'] is None
  assert intent=={'valid':True,'storedCoins':4509}
  assert t.locator('#km3114Start').is_disabled()
  t.screenshot(path=out/'blocked.jpg',quality=64)
  r={'width':width,'passed':True,'state':state,'disk':disk,'intent':intent}
 finally:
  (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  b.close()
