"""Actual Chromium reward mailbox claim under native IndexedDB abort.
Generated test item, no user records. Scope: mail -> bag; not all wallet mutations."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
proof={'width':width,'errors':[],'passed':False};candidate=len(sys.argv)>4 and sys.argv[4]=='candidate'
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
 t=c.new_page();t.on('pageerror',lambda e:proof['errors'].append(str(e)))
 def boot():
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(300)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'",timeout=30000)
 def read():
  return t.evaluate("""async()=>{const d=await km328ReadIdb();
   if(!d.ok||!d.raw)throw Error('missing native record');
   const take=x=>({inv:x.inv,mail:x.mail200,gear:x.gear,coins:x.coins,xp:x.xp,receipts:x.questRewards});
   return {native:take(JSON.parse(d.raw)),local:take(JSON.parse(localStorage.getItem(SAVE_V32))),memory:take(state),aborts:window.__mailAborts||0,source:String(km200Claim)};
  }""")
 try:
  t.goto(html.resolve().as_uri());boot()
  item=t.evaluate("""async()=>{closeModal();stopMissionMovement();state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=true;
   if(!km3134Can()||km332Count()>=km200Cap())throw Error('invalid fixture');
   const id=km332Make('gloves',1,1);km200Mail().push(id);
   if(!await km390Checkpoint())throw Error('fixture save failed');return id;
  }""")
  proof['item']=item;proof['before']=read();prior=proof['before']['native']
  assert prior==proof['before']['local']==proof['before']['memory']
  assert prior['mail'].count(item)==1 and item not in prior['inv']
  t.evaluate("""id=>{window.__mailAborts=0;const put=IDBObjectStore.prototype.put;window.__mailPut=put;IDBObjectStore.prototype.put=function(v,k){const z=put.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'){const x=JSON.parse(v);if(x.inv?.includes(id)&&!x.mail200?.includes(id)){window.__mailAborts++;this.transaction.abort()}}return z;};}""",item)
  proof['returned']=t.evaluate("async id=>await km200Claim(id)",item)
  t.wait_for_timeout(1000)
  a=read();proof['after']=a
  assert a['aborts']>0 and a['native']==prior,a
  proof['safe']=proof['returned'] is False and a['memory']==prior and a['local']==prior
  if candidate:
   assert proof['safe'],proof
   t.evaluate("()=>{IDBObjectStore.prototype.put=window.__mailPut;return true;}")
   pending=t.evaluate("""async id=>{const db=km328Db,orig=db.transaction;let release=null;
    db.transaction=function(...args){const tx=orig.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{window.__mailPromise=km200Claim(id);db.transaction=orig;
     for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));
     if(!release)throw Error('missing completion');
     const pending={duplicate:await km200Claim(id),save:!!save(),inMail:km200Mail().includes(id),inBag:state.inv.includes(id),guard:km390Entering};
     release();return pending;
    }finally{db.transaction=orig;}
   }""",item)
   assert pending=={'duplicate':False,'save':False,'inMail':True,'inBag':False,'guard':True},pending
   assert t.evaluate("async()=>await window.__mailPromise")
   proof['confirmed']=read()
   target={**prior,'inv':prior['inv']+[item],'mail':[x for x in prior['mail'] if x!=item]}
   for i in range(2):
    t.reload(wait_until='domcontentloaded');boot()
    t.wait_for_function("!km328Writing",timeout=15000)
    q=read();proof['reload'+str(i)]=q
    assert q['native']==q['local']==q['memory']==target,q
    assert not t.evaluate("async id=>await km200Claim(id)",item)
   proof['retry_passed']=True
  proof['passed']=proof['safe'] and (not candidate or proof.get('retry_passed')) and not proof['errors']
  t.screenshot(path=str(out/'mail-abort.png'))
 except Exception as e:proof['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
  print(json.dumps(proof,ensure_ascii=False),flush=True)
  c.close();b.close()
sys.exit(0 if proof['passed'] else 1)
