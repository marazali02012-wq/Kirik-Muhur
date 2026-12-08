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
 case=sys.argv[4]
 spirit=case in ['upgrade','equip']
 selector={'upgrade':'#km3151Up','equip':'#km3151Equip','shape':'[data-shape157=crest]','hide':'#km3144Hide'}[case]
 t=boot()
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:60,missionIndex:36,questRewards:Array.from({length:36},(_,i)=>'mission-'+i),coins:3000,materials:200});
 const row=wins=>({day:km3101Day(Date.now()),used:0,readyAt:0,lastAt:0,wins});
 state.bossLife={ash_elite:row(4),world_colossus:row(4)};
 state.spirit151={wins:{ash_elite:4,world_colossus:4},lv:[1,1,1,1],worn:[false,false,false,false]};
 state.look134={wing:'feather',wings:{feather:3,crystal:2},wingHidden:false,wingShape:{}};
 baseStats();state.player.hp=334;state.player.mp=76;if(!await km390Checkpoint())throw Error('fixture');}""")
 def panel(t):
  t.evaluate("s=>{if(s)km3151UI(0,'growth');else{km3134Pick.wing='feather';km3134UI('wing')}}",spirit)
 def read(t):
  return t.evaluate("""async s=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));const snap=w=>{const l=km3134San(w.look134),d=km3151San(w);return {lv:d.lv[0],worn:d.worn[0],fragments:km3151Fragments(d),shape:l.wingShape.feather||'base',hidden:l.wingHidden,wing:l.wing,gold:w.coins,dust:w.materials}};const p=state.player,b=document.querySelector(s);return {native:snap(n),cache:snap(lc),ram:snap(state),atk:p.attack,def:p.def,maxHp:p.maxHp,hp:p.hp,mp:p.mp,label:b.textContent,aria:b.getAttribute('aria-pressed'),abort:window.lookAborts||0};}""",selector)
 panel(t);a=read(t);assert a['native']==a['cache']==a['ram']==dict(lv=1,worn=False,fragments=8,shape='base',hidden=False,wing='feather',gold=3000,dust=200),a
 assert t.locator(selector).is_enabled()
 t.locator(selector).scroll_into_view_if_needed();t.screenshot(path=str(out/'before.png'))
 t.evaluate("""d=>{window.lookAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreLookPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
  if(k===SAVE_V32&&typeof v==='string'){const x=JSON.parse(v),a={upgrade:x.spirit151?.lv?.[0]===2,equip:x.spirit151?.worn?.[0]===true,shape:x.look134?.wingShape?.feather==='crest',hide:x.look134?.wingHidden===true};if(a[d]){window.lookAborts++;this.transaction.abort();}}return r;};}""",case)
 t.locator(selector).tap()
 t.wait_for_function("window.lookAborts>0&&!km328Writing&&!km390Entering")
 z=read(t);t.screenshot(path=str(out/'abort.png'))
 ok=all(z[k]==a[k] for k in a if k!='abort') and t.locator(selector).is_enabled() and not errors
 d=dict(case=case,width=w,passed=ok,before=a,abort=z,errors=errors)
 if ok:
  t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreLookPut;}")
  pending=t.evaluate("""async({s,d})=>{const db=km328Db,tr=db.transaction;let release;
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{document.querySelector(s).click();db.transaction=tr;for(let i=0;i<120&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native completion');
      const x={lv:km3151San().lv[0],worn:km3151San().worn[0],shape:km3134San(state.look134).wingShape.feather||'base',hidden:km3134San(state.look134).wingHidden,dupe:d==='hide'?await km3157Shape('feather','crest'):await km3144Hidden(),busy:$('app').inert};release();return x;
    }finally{db.transaction=tr;}}""",dict(s=selector,d=case))
  assert pending==dict(lv=1,worn=False,shape='base',hidden=False,dupe=False,busy=True),pending
  t.wait_for_function("!km390Entering&&!km328Writing")
  g=read(t);x=a['native'].copy()
  x.update({'upgrade':dict(lv=2,fragments=7,gold=2900,dust=195),'equip':dict(worn=True),'shape':dict(shape='crest'),'hide':dict(hidden=True)}[case])
  assert g['native']==g['cache']==g['ram']==x,g
  assert (g['atk']-a['atk'],g['def']-a['def'],g['maxHp']-a['maxHp'])==((8,0,0) if case=='equip' else (0,0,0)),g
  assert g['hp']==a['hp'] and g['mp']==a['mp'],g
  t.locator(selector).scroll_into_view_if_needed();t.screenshot(path=str(out/'accepted.png'))
  if case=='shape':
   t.locator('[data-shape157=base]').tap();t.wait_for_function("!km390Entering&&document.querySelector('[data-shape157=base]').getAttribute('aria-pressed')==='true'")
   inv=read(t);assert inv['native']==inv['cache']==inv['ram']==a['ram'],inv
   t.locator(selector).tap();t.wait_for_function("!km390Entering&&document.querySelector('[data-shape157=crest]').getAttribute('aria-pressed')==='true'")
  if case=='hide':
   t.locator(selector).tap();t.wait_for_function("!km390Entering&&$('km3144Hide').textContent==='Gizle'")
   inv=read(t);assert inv['native']==inv['cache']==inv['ram']==a['ram'],inv
   t.locator(selector).tap();t.wait_for_function("!km390Entering&&$('km3144Hide').textContent==='Göster'")
  if case=='equip':
   t.locator(selector).tap();t.wait_for_function("!km390Entering&&$('km3151Equip').textContent==='KUŞAN'")
   inv=read(t);assert inv['native']==inv['cache']==inv['ram']==a['ram'],inv
   t.locator(selector).tap();t.wait_for_function("!km390Entering&&$('km3151Equip').textContent==='ÇIKAR'")
  t.close();t=boot();panel(t);re=read(t)
  assert re['native']==re['cache']==re['ram'] and all(re['ram'][k]==x[k] for k in ['lv','worn','fragments','shape','hidden','wing']) and not errors,re
  d.update(pending=pending,confirmed=g,reopened=re)
  if case in ['shape','hide','equip']:d['reverse']=inv
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close();sys.exit(not ok)
