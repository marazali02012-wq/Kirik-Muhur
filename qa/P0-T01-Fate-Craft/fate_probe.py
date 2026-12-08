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
 t=boot()
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:30,missionIndex:12,questRewards:Array.from({length:12},(_,i)=>'mission-'+i)});
 const row=wins=>({day:km3101Day(Date.now()),used:0,readyAt:0,lastAt:0,wins});
 state.bossLife=Object.fromEntries(KM3105_TOWER.slice(0,5).map(x=>[x.id,row(1)]));
 state.bossLife.ash_elite=row(2);state.bossLife.world_colossus=row(2);
 state.fate146={lv:[1,1,1,1,1,0],slots:[0,null,null],craft:{melted:[0,0],fused:false,dailyDay:-1,dailyTotal:0}};
 baseStats();if(!await km390Checkpoint())throw Error('fixture');}""")
 def panel(t,k):
  t.evaluate("k=>km3158Screen(k)",k)
 def read(t):
  return t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));const snap=w=>({res:km3158Resources(w),d:km3146San(w)});return {native:snap(n),cache:snap(lc),ram:snap(state),attack:state.player.attack,def:state.player.def,abort:window.fateAborts||0};}""")
 def abort_action(fuse,selector):
  t.evaluate("""fuse=>{const p=IDBObjectStore.prototype,put=p.put;window.restoreFatePut=put;window.fateAborts=0;p.put=function(v,k){const r=put.apply(this,arguments);const d=k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).fate146?.craft;
   if(d&&(fuse?d.fused:d.melted[0]>0)){window.fateAborts++;this.transaction.abort();}return r;};}""",fuse)
  try:
   t.locator(selector).tap()
   t.wait_for_function("window.fateAborts>0&&!km328Writing&&!km390Entering")
   return read(t)
  finally:t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreFatePut;}")
 panel(t,'melt');a=read(t)
 assert a['native']==a['cache']==a['ram'] and a['ram']['res']==dict(stock=[2,2],essence=0,fused=False),a
 t.screenshot(path=str(out/'before.png'))
 z=abort_action(False,'[data-melt158="0"]')
 t.screenshot(path=str(out/'abort.png'))
 ok=all(z[k]==a[k] for k in a if k!='abort') and t.locator('[data-melt158="0"]').is_enabled() and not errors
 d=dict(width=w,passed=ok,before=a,abort=z,errors=errors)
 if ok:
  t.locator('[data-melt158="0"]').tap()
  t.wait_for_function("!km390Entering&&km3158Resources().essence===1")
  t.locator('[data-fate158=fuse]').tap()
  assert t.locator('#km3158Fuse').is_disabled()
  t.locator('[data-fate158=melt]').tap()
  t.locator('[data-melt158="1"]').tap()
  t.wait_for_function("!km390Entering&&km3158Resources().essence===2")
  t.locator('[data-fate158=fuse]').tap()
  q=read(t)
  assert q['native']==q['cache']==q['ram'] and q['ram']['res']==dict(stock=[1,1],essence=2,fused=False),q
  f=abort_action(True,'#km3158Fuse')
  assert all(f[k]==q[k] for k in q if k!='abort') and t.locator('#km3158Fuse').is_enabled(),f
  t.screenshot(path=str(out/'fuse-abort.png'))
  pending=t.evaluate("""async()=>{const db=km328Db,tr=db.transaction;let release;
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{$('km3158Fuse').click();db.transaction=tr;for(let i=0;i<120&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native completion');
      const x={res:km3158Resources(),dupe:await km3158Craft('fuse'),busy:$('app').inert};release();return x;
    }finally{db.transaction=tr;}}""")
  assert pending==dict(res=dict(stock=[1,1],essence=2,fused=False),dupe=False,busy=True),pending
  d['pending']=pending
  t.wait_for_function("!km390Entering&&$('km3158Fuse')?.textContent==='Üretildi'")
  g=read(t);assert g['native']==g['cache']==g['ram'] and g['ram']['res']==dict(stock=[0,0],essence=0,fused=True) and g['ram']['d']['lv'][5]==1,g
  assert g['ram']['d']['slots']==a['ram']['d']['slots'] and g['attack']==a['attack'] and g['def']==a['def'],g
  assert t.evaluate("async()=>[await km3158Craft('fuse'),await km3158Craft('melt',0)]")==[False,False]
  t.screenshot(path=str(out/'accepted.png'))
  t.locator('#km3158Tower').tap();assert t.locator('#km3159Claim').count()
  t.close();t=boot();panel(t,'fuse');re=read(t)
  assert re['native']==re['cache']==re['ram']==g['ram'] and t.locator('#km3158Fuse').is_disabled() and not errors,re
  d.update(melt=q,fuse_abort=f,confirmed=g,reopened=re,back=True)
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close();sys.exit(not ok)
