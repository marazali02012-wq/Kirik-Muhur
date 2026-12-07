"""Real IDB commit, delay only JS completion notification beyond 1800ms. No device-kill claim."""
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
    row['proof']=page.evaluate("""async()=>{const original=JSON.parse(localStorage.getItem(SAVE_V32));const marker=JSON.stringify({...original,coins:original.coins+137});const db=km328Db,orig=db.transaction;let native=false,delivered=false,answer='pending',elapsed=null;const start=performance.now();
     db.transaction=function(...args){const tx=orig.apply(this,args);let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{native=true;setTimeout(()=>{delivered=true;cb?.()},2400)});return tx;};
     let promise;try{promise=kmWriteSnapshot(marker).then(v=>{answer=v;elapsed=Math.round(performance.now()-start)})}finally{db.transaction=orig;}
     await new Promise(r=>setTimeout(r,2050));const interim={native,delivered,answer};await promise;await new Promise(r=>setTimeout(r,600));const disk=await km328ReadIdb();return {interim,answer,elapsed,native,delivered,coins:disk.ok&&disk.raw?JSON.parse(disk.raw).coins:null,expected:original.coins+137};}""")
    q=row['proof'];row['passed']=bool(not errors and q['native'] and q['delivered'] and q['coins']==q['expected'] and q['interim']['native'] and not q['interim']['delivered'] and ((variant=='before' and q['interim']['answer'] is False and q['answer'] is False) or (variant=='after' and q['interim']['answer']=='pending' and q['answer'] is True)))
    page.screenshot(path=str(out/f'{variant}-{width}.png'))
   except Exception as e:row['passed']=False;row['exception']=str(e)
   finally:
    rows.append(row);c.close();(out/'timeout.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False));print(json.dumps(row,ensure_ascii=False),flush=True)
 b.close()
sys.exit(0 if len(rows)==4 and all(r['passed'] for r in rows) else 1)
