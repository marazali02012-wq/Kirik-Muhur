import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);w=int(sys.argv[3]);out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 c=b.new_context(viewport={'width':w,'height':round(w*2.2)},is_mobile=True,has_touch=True)
 errors=[]
 def boot():
  t=c.new_page();t.on('pageerror',lambda e:errors.append(str(e)));t.goto(src.resolve().as_uri(),wait_until='domcontentloaded')
  t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(260)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'&&!km328Writing");return t
 case=sys.argv[4]; gem=case.startswith('g'); op=case[1:]
 selector={'gcraft':'[data-gcraft=atk1]','gmerge':'[data-gact=merge]','gequip':'[data-gact=equip]','gremove':'[data-gact=remove]','fequip':'#km3146Equip','fremove':'#km3146Remove','fup':'#km3146Up'}[case]
 t=boot()
 t.evaluate("""async op=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:60,missionIndex:36,questRewards:Array.from({length:36},(_,i)=>'mission-'+i),coins:3000,materials:200});
 const row={day:km3101Day(Date.now()),used:0,readyAt:0,lastAt:0,wins:1};
 state.bossLife=Object.fromEntries(KM3105_TOWER.slice(0,5).map(x=>[x.id,{...row}]));
 state.fate146={lv:[1,1,1,1,1,0],slots:[op==='fequip'?null:0,null,null]};
 const id=Object.keys(itemdefs).find(x=>itemdefs[x].slot==='weapon'&&km381Allowed(x,state.classId,state.level,[x]));
 if(!id)throw Error('weapon fixture');if(!state.inv.includes(id))state.inv.push(id);state.equipment.weapon=id;
 state.gem133={bag:{atk1:3},slots:op==='gremove'?{weapon:'atk1'}:{}};state.gemJournal217={seq:0,entries:[]};
 baseStats();if(!await km390Checkpoint())throw Error('fixture');}""",case)
 def panel(t):
  t.evaluate("g=>{if(g){km3133Selected='weapon';km3133Stone='atk1';km3133UI('gems')}else{km3146Slot=0;km3146Stone=0;km3146Fate()}}",gem)
 def read(t):
  return t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));const snap=w=>({f:km3146San(w),g:km3133San(w.gem133),j:km217Journal(w.gemJournal217),gold:w.coins,dust:w.materials});return {native:snap(n),cache:snap(lc),ram:snap(state),attack:state.player.attack,abort:window.fgAborts||0};}""")
 panel(t);a=read(t);assert a['native']==a['cache']==a['ram'],a
 t.locator(selector).scroll_into_view_if_needed();t.screenshot(path=str(out/'before.png'))
 assert t.locator(selector).is_enabled(),a
 t.evaluate("""d=>{const p=IDBObjectStore.prototype,put=p.put;window.fgAborts=0;window.restorePut=put;p.put=function(v,k){const r=put.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'){const x=JSON.parse(v),f=x.fate146;if(d.startsWith('g')?x.gemJournal217?.seq===1:d==='fup'?f?.lv?.[0]===2:d==='fequip'?f?.slots?.[0]===0:f?.slots?.[0]===null){window.fgAborts++;this.transaction.abort();}}return r;};}""",case)
 t.locator(selector).tap();t.wait_for_function("window.fgAborts>0&&!km328Writing&&!km390Entering",timeout=12000)
 z=read(t);ok=all(z[k]==a[k] for k in a if k!='abort') and not errors and t.locator(selector).is_enabled()
 d=dict(case=case,width=w,passed=ok,before=a,aborted=z,errors=errors)
 if ok:
  t.evaluate("()=>{IDBObjectStore.prototype.put=window.restorePut;}")
  if os.getenv('CHECK_PENDING'):
   pending=t.evaluate("""async({s,g})=>{const db=km328Db,tr=db.transaction;let release;
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{document.querySelector(s).click();db.transaction=tr;for(let i=0;i<250&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native completion');
      const x={gold:state.coins,dust:state.materials,seq:km217Journal(state.gemJournal217).seq,lv:km3146San().lv[0],dupe:g?await km3146Change('up',0,0):await km3133Change('craft','atk1'),busy:$('app').inert};release();return x;
    }finally{db.transaction=tr;}}""",dict(s=selector,g=gem))
   assert pending==dict(gold=3000,dust=200,seq=0,lv=1,dupe=False,busy=True),pending
   d['pending']=pending
  else:
   t.locator(selector).tap()
  t.wait_for_function("!km390Entering&&!km328Writing")
  g=read(t);assert g['native']==g['cache']==g['ram'],g
  x=g['ram'];y=a['ram']
  expected={'gcraft':({'atk1':4},None,60,6,0),'gmerge':({'atk2':1},None,0,0,0),'gequip':({'atk1':2},'atk1',0,0,2),'gremove':({'atk1':4},None,0,0,-2)}
  if gem:
   bag,stone,gold,dust,atk=expected[case]
   assert x['g']==dict(bag=bag,slots={'weapon':stone} if stone else {}) and x['f']==y['f'],x
   assert x['j']['seq']==1 and len(x['j']['entries'])==1 and x['j']['entries'][0]['action']==op,x
  else:
   gold,dust=(70,6) if op=='up' else (0,0)
   assert x['f']['slots']==([None,None,None] if op=='remove' else [0,None,None]) and x['f']['lv'][0]==(2 if op=='up' else 1),x
   assert x['g']==y['g'] and x['j']==y['j'],x
   atk=t.evaluate("op=>op==='up'?KM3146_STONES[0].step:op==='remove'?-KM3146_STONES[0].base:KM3146_STONES[0].base",op)
  assert x['gold']==y['gold']-gold and x['dust']==y['dust']-dust and g['attack']==a['attack']+atk,g
  t.screenshot(path=str(out/'accepted.png'));t.close();t=boot();panel(t);r=read(t)
  assert all(r['ram'][k]==x[k] for k in ['f','g','j']) and r['native']==r['cache']==r['ram'] and not errors,r
  d.update(confirmed=g,reopened=r)
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(case,w,ok);b.close();sys.exit(not ok)
