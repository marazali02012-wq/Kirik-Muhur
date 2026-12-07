"""Real Chromium native checkpoint, actual save serialization and IDB transaction abort.
Controlled coins marker instead of playing dungeon. No process kill, no Android claim."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
old,new,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
rows=[]
with sync_playwright() as w:
 b=w.chromium.launch(args=['--no-sandbox'])
 for width,height in [(360,800),(412,915)]:
  for variant,html in [('before',old),('after',new)]:
   c=b.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
   page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   row={'width':width,'variant':variant,'errors':errors}
   try:
    page.goto(html.resolve().as_uri());page.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
    page.locator('#km3114Start').tap()
    for _ in range(4):
     page.wait_for_timeout(300)
     if page.locator('#km329Next').is_visible():page.locator('#km329Next').tap()
    page.wait_for_function("state.mode==='game'",timeout=30000)
    page.evaluate("()=>{closeModal();stopMissionMovement();state.paused=true;state.autoPath=false;state.autoBattle=false;state.manual156=true;save(false,null,true);}")
    page.wait_for_function("!km328Writing&&km328Db&&km3180Idb",timeout=15000)
    row['proof']=page.evaluate("""async()=>{const read=async()=>{const r=await km328ReadIdb();return {local:JSON.parse(localStorage.getItem(SAVE_V32)).coins,idb:r.ok&&r.raw?JSON.parse(r.raw).coins:null}};
     const original=await read(),put=IDBObjectStore.prototype.put;let aborts=0;
     km390Entering=true;state.coins+=137;
     IDBObjectStore.prototype.put=function(v,k){const r=put.call(this,v,k);if(k===SAVE_V32){aborts++;this.transaction.abort();}return r};
     let rejected;
     try{rejected=await km390Checkpoint()}finally{IDBObjectStore.prototype.put=put}
     const failed=await read();
     const write=Storage.prototype.setItem;let quotas=0;
     Storage.prototype.setItem=function(k,v){if(k===SAVE_V32){quotas++;throw new DOMException('QA quota','QuotaExceededError')}return write.call(this,k,v)};
     let accepted;
     try{accepted=await km390Checkpoint()}finally{Storage.prototype.setItem=write;km390Entering=false;}
     const success=await read();
     return {original,failed,success,rejected,accepted,aborts,quotas,expected:original.local+137};}""")
    q=row['proof'];o=q['original'];f=q['failed'];s=q['success'];v=q['expected']
    common=not errors and o['idb']==o['local'] and q['aborts']==1 and q['quotas']==1 and q['accepted'] is True and f['idb']==o['idb'] and s['idb']==v
    row['passed']=bool(common and ((variant=='before' and q['rejected'] is True and f['local']==v) or (variant=='after' and q['rejected'] is False and f['local']==o['local'] and s['local']==o['local'])))
    page.screenshot(path=str(out/f'{variant}-{width}.png'))
   except Exception as e:row['passed']=False;row['exception']=str(e)
   finally:
    rows.append(row);c.close();(out/'checkpoint.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False));print(json.dumps(row,ensure_ascii=False),flush=True)
 b.close()
sys.exit(0 if len(rows)==4 and all(r['passed'] for r in rows) else 1)
