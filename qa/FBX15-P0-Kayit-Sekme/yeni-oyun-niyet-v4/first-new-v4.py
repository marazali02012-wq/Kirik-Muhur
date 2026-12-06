"""Positive follow-up: a completed reset admits and persists a real new-hero state."""
import json,os,sys
from playwright.sync_api import sync_playwright
from prior import root,uri,record,init
width=int(sys.argv[1]); out=root/'evidence-newhero'/str(width);out.mkdir(parents=True,exist_ok=True)
r={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':800 if width==360 else 852},has_touch=True,is_mobile=True,offline=True);c.add_init_script(init)
 def boot(t):t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted")
 try:
  t=c.new_page();t.goto(uri+'#onizleme');boot(t);t.evaluate('data=>records(data)',record);t.goto(uri);boot(t);t.locator('#km3114Start').tap()
  t.wait_for_function('async()=>{const r=await records();return r.local&&r.local===r.idb}')
  t.locator('.playerPortrait').tap();t.once('dialog',lambda d:d.accept())
  with t.expect_navigation(wait_until='domcontentloaded'):t.locator('#restartBtn').tap()
  boot(t)
  assert t.evaluate("async()=>{const r=await km328ReadIdb();return r.raw===null&&r.intentPresent===false&&localStorage.getItem(KM328_FRESH)==='1'}")
  t.evaluate("()=>{applyClass('guardian');}")
  t.wait_for_function("""async()=>{const r=await records();return r.local&&r.local===r.idb&&r.marker===null&&JSON.parse(r.idb).coins===45}""")
  t.close();t=c.new_page();t.goto(uri);boot(t)
  r=t.evaluate("()=>({owner:kmCanWriteSave(),blocked:km3177BootUnsafe,mission:state.missionIndex,gold:state.coins,receipts:state.questRewards.length})")
  assert r=={'owner':True,'blocked':False,'mission':0,'gold':45,'receipts':0}
  r['passed']=True;r['width']=width
 finally:
  (out/'result.json').write_text(json.dumps(r,ensure_ascii=False)+'\n')
  b.close()
