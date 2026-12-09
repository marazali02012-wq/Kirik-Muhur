"""Disposable browser profile; real native transactions, controlled abort/callback delay."""
import os,sys,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
src=Path(sys.argv[1]).resolve(); width=int(sys.argv[2]); out=Path(sys.argv[3]); out.mkdir(parents=True,exist_ok=True)
R={'width':width,'source':hashlib.sha256(src.read_bytes()).hexdigest(),'errors':[],'checks':[]}
assert R['source']=='a0e23986ffbbaef865fb95532195668046a86688256bd9509dd62578d91b3350'
with sync_playwright() as play:
 b=play.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':{320:568,360:800,393:873,412:915}[width]},has_touch=True,is_mobile=True,offline=True)
 p=c.new_page();p.on('pageerror',lambda e:R['errors'].append(str(e)))
 try:
  p.goto(src.as_uri(),wait_until='load',timeout=160000)
  p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  p.locator('#km3114Start').tap()
  for _ in range(4):
   p.wait_for_timeout(300)
   if p.locator('#km329Next').is_visible():p.locator('#km329Next').tap()
  p.wait_for_function("state.mode==='game'",timeout=30000)
  p.evaluate("()=>{closeModal();state.paused=true;state.autoBattle=false;state.autoPath=false;save(false,null,true)}")
  p.wait_for_function("!km328Writing&&km328Db",timeout=20000)
  R['proof']=p.evaluate("""async()=>{const db=km328Db, original=db.transaction, checks=[];
    const check=(name,ok)=>{checks.push([name,!!ok]);if(!ok)throw Error(name)};
    const read=async()=>{const r=await km328ReadIdb();if(!r.ok||!r.raw)throw Error('native read failed');return r.raw};
    const base=await read(), prevBlock=km325SaveBlocked, localBefore=localStorage.getItem(SAVE_V32);
    const payload=n=>{const q=JSON.parse(base);q.coins+=n;return JSON.stringify(q)};
    km325SaveBlocked=true;
    let abortCount=0,lateNativeAt=null,lateCallbackAt=null,early=null;
    try {
      // Use actual transaction with put/delete staged, then abort instead of commit.
      db.transaction=function(...args){
        const tx=original.apply(this,args);
        if(args[1]==='readwrite'){
          if(typeof tx.commit!=='function')throw Error('commit unsupported');
          tx.addEventListener('abort',()=>abortCount++);
          Object.defineProperty(tx,'commit',{configurable:true,value:()=>tx.abort()});
        }
        return tx;
      };
      let rejected=kmWriteSnapshot(payload(11));db.transaction=original;
      check('native abort resolves false',(await rejected)===false&&abortCount===1);
      check('abort leaves previous disk bytes',(await read())===base);
      check('abort leaves local mirror',localStorage.getItem(SAVE_V32)===localBefore);
      // Delay only the JS delivery of a real native complete event beyond 1800ms.
      db.transaction=function(...args){
        const tx=original.apply(this,args);
        if(args[1]==='readwrite'){
          let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});
          tx.addEventListener('complete',()=>{
            lateNativeAt=performance.now();
            setTimeout(()=>{lateCallbackAt=performance.now();cb?.()},2300);
          });
        }
        return tx;
      };
      let settled=false;const delayed=kmWriteSnapshot(payload(22)).then(v=>{settled=true;return v});
      db.transaction=original;
      await new Promise(r=>setTimeout(r,2000));early=settled;
      check('no false timeout rejection before native callback',lateNativeAt!==null&&!early);
      check('late complete resolves true',(await delayed)===true&&lateCallbackAt-lateNativeAt>=2250);
      check('late commit native bytes correct',(await read())===payload(22));
      check('direct native test did not alter local mirror',localStorage.getItem(SAVE_V32)===localBefore);
      const first=kmWriteSnapshot(payload(33)),last=kmWriteSnapshot(payload(44));
      check('ordered strict writes both resolve true',(await first)===true&&(await last)===true);
      check('latest native snapshot wins',(await read())===payload(44));
      return {checks,abortCount,lateNativeAt,lateCallbackAt,early};
    } finally {
      db.transaction=original;
      const restored=await kmWriteSnapshot(base);
      const raw=await read();
      km325SaveBlocked=prevBlock;
      if(!restored||raw!==base)throw Error('disposable profile restoration failed');
    }
  }""")
  R['checks']=R['proof']['checks'];assert len(R['checks'])==9 and all(x[1] for x in R['checks']) and not R['errors']
  R['passed']=True;p.screenshot(path=str(out/'native-idb.png'))
 finally:
  (out/'native-idb.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
  print(json.dumps(R,ensure_ascii=False),flush=True)
  b.close()
