import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);w=int(sys.argv[3]);out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':w,'height':round(w*2.2)},is_mobile=True,has_touch=True)
 errors=[]
 def boot(before_start=None):
  t=c.new_page();t.on('pageerror',lambda e:errors.append(str(e)));t.goto(src.resolve().as_uri(),wait_until='domcontentloaded')
  t.wait_for_function('km328Booted',timeout=60000)
  if before_start is not None:
   reread=t.evaluate("""async()=>{const q=JSON.parse((await km328ReadIdb()).raw);return {inv:q.inv,gear:q.gear,seq:q.gearSeq,gold:q.coins,dust:q.materials};}""")
   assert reread==before_start,(reread,before_start)
  t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(260)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'&&!km328Writing");return t
 t=boot()
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:60,missionIndex:36,questRewards:Array.from({length:36},(_,i)=>'mission-'+i),coins:3000,materials:200});
 window.inputs=Array.from({length:5},()=>km332Make('weapon',5,5,2));state.inv.push(...inputs);
 if(!await km390Checkpoint())throw Error('fixture');
 km3162Slot='weapon';km3162Tier=5;km3162Rarity=7;km3162Selected=[];km3162UI();}""")
 def read(t):
  return t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));const snap=w=>({inv:w.inv,gear:w.gear,seq:w.gearSeq,gold:w.coins,dust:w.materials});return {native:snap(n),cache:snap(lc),ram:snap(state),defs:Object.fromEntries(Object.keys(itemdefs).filter(i=>/^g[0-9]+$/.test(i)).map(i=>[i,itemdefs[i]])),last:km3162Last,abort:window.fusionAborts||0};}""")
 for fid in t.evaluate('inputs'):
  t.locator(f'[data-f162pick={fid}]').tap()
 assert t.evaluate("""async()=>{const i=inputs, bad=km332Make('weapon',5,5,1);state.inv.push(bad);try{return (await km3162Fuse('weapon',5,7,[i[0],i[0],...i.slice(2)]))===null&&(await km3162Fuse('weapon',5,7,[bad,...i.slice(1)]))===null&&(await km3162Fuse('weapon',5,7,i.slice(1)))===null}finally{state.inv=state.inv.filter(k=>k!==bad);delete state.gear[bad];delete itemdefs[bad];state.gearSeq--;}}""")
 assert t.locator('#km3162Do').is_enabled(),t.locator('#km3162Do').text_content()
 a=read(t);assert a['native']==a['cache']==a['ram'],a
 t.screenshot(path=str(out/'before.png'))
 t.evaluate("""()=>{window.fusionAborts=0;const seq=state.gearSeq,p=IDBObjectStore.prototype,put=p.put;window.fRestore=put;p.put=function(v,k){const r=put.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).gearSeq>seq){window.fusionAborts++;this.transaction.abort();}return r;};}""")
 t.locator('#km3162Do').tap();t.wait_for_function("window.fusionAborts>0&&!km328Writing&&!km390Entering",timeout=12000)
 z=read(t);ok=all(z[k]==a[k] for k in a if k!='abort') and not errors
 result=dict(passed=ok,before=a,aborted=z,errors=errors)
 if ok:
  saved_inputs=t.evaluate('inputs')
  uid='g'+str(a['ram']['seq']+1)
  t.evaluate("()=>{IDBObjectStore.prototype.put=window.fRestore;}")
  pending=t.evaluate("""async()=>{const db=km328Db,tr=db.transaction;let release;
   db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
   try{$('km3162Do').click();db.transaction=tr;for(let i=0;i<180&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native completion');const x={held:inputs.every(id=>state.inv.includes(id)&&itemdefs[id]===state.gear[id]),gold:state.coins,dupe:await km3162Fuse('weapon',5,7,inputs),last:km3162Last};release();return x;}finally{db.transaction=tr;}}""")
  assert pending==dict(held=True,gold=3000,dupe=None,last=None),pending
  t.wait_for_function('!km390Entering&&!km328Writing&&!!km3162Last')
  g=read(t)
  assert g['native']==g['cache']==g['ram'] and g['last']==uid,g
  q=g['ram'];v=q['gear'][uid]
  assert q['inv'].count(uid)==1 and all(i not in q['inv'] and i not in q['gear'] and i not in g['defs'] for i in saved_inputs),g
  assert q['gold']==1600 and q['dust']==130 and v['tier']==5 and v['rarity']==5 and v['stars']==3 and v==g['defs'][uid],g
  t.screenshot(path=str(out/'accepted.png'));t.close();t=boot(q)
  r=read(t);assert r['native']==r['cache']==r['ram'] and r['ram']['inv'].count(uid)==1 and r['ram']['gear'][uid]==r['defs'][uid] and all(i not in r['defs'] for i in saved_inputs) and not errors,r
  result.update(pending=pending,confirmed=g,reopened=r,native_before_start_matches=True)
 (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 print('fusion',w,ok,'native/ram/cache gold',*(z[k]['gold'] for k in ['native','ram','cache']));b.close();sys.exit(not ok)
