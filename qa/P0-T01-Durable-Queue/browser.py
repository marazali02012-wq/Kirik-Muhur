"""Real IDB, artificially delay ONLY the previous JS completion callback; no simulated disk failure."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
old,new,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
rows=[]
with sync_playwright() as w:
 b=w.chromium.launch(args=['--no-sandbox'])
 for width,height in [(360,800),(412,915)]:
  for variant,html in [('before',old),('after',new)]:
   c=b.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
   p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
   row={'width':width,'variant':variant,'errors':errors}
   try:
    p.goto(html.resolve().as_uri());p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
    p.locator('#km3114Start').tap()
    for _ in range(4):
     p.wait_for_timeout(300)
     if p.locator('#km329Next').is_visible():p.locator('#km329Next').tap()
    p.wait_for_function("state.mode==='game'",timeout=30000)
    p.evaluate("()=>{closeModal();state.paused=true;state.autoBattle=false;state.autoPath=false;}")
    p.wait_for_function("!km328Writing&&km328Db",timeout=15000)
    row['proof']=p.evaluate("""async()=>{const db=km328Db,orig=db.transaction, calls=[];let release=null;
     db.transaction=function(...args){const tx=orig.apply(this,args);calls.push({mode:args[1],durability:args[2]?.durability??null});if(calls.length===1){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()});}return tx;};
     const before=state.coins;let first,second,pending;
     try{first=!!save();state.coins+=137;second=!!save(false,null,true);pending=km3180Status();}finally{db.transaction=orig;}
     const submitted=calls.length;const got=await km328ReadIdb();const coins=got.ok&&got.raw?JSON.parse(got.raw).coins:null;
     const local=JSON.parse(localStorage.getItem(SAVE_V32)).coins;
     if(release)release();
     return {before,first,second,pending,submitted,calls,coins,local,expected:before+137};}""")
    q=row['proof'];row['passed']=not errors and q['first'] and q['second'] and q['local']==q['expected'] and ((variant=='before' and q['submitted']==1 and q['coins']==q['before']) or (variant=='after' and q['submitted']==2 and q['calls'][1]['durability']=='strict' and q['coins']==q['expected'] and q['pending']))
    p.screenshot(path=str(out/f'{variant}-{width}.png'))
   except Exception as e:row['passed']=False;row['exception']=str(e)
   finally:
    rows.append(row);c.close();(out/'durable-browser.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False));print(json.dumps(row,ensure_ascii=False),flush=True)
 b.close()
sys.exit(0 if len(rows)==4 and all(r['passed'] for r in rows) else 1)
