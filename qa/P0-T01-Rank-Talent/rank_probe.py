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
 t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:18,missionIndex:7,questRewards:Array.from({length:7},(_,i)=>'mission-'+i),master135:null});
 baseStats();state.player.hp=Math.floor(state.player.maxHp/2);state.player.mp=25;if(!await km390Checkpoint())throw Error('fixture');}""")
 def panel(t,k):
  t.evaluate("k=>km3135UI(k)",k)
 def read(t):
  return t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));const p=state.player;return {native:km3135San(n.master135,n),cache:km3135San(lc.master135,lc),ram:km3135San(state.master135,state),bonus:km3135Bonus(),free:km3135Free(),hp:p.hp,mp:p.mp,maxHp:p.maxHp,atk:p.attack,def:p.def,abort:window.rankAborts||0};}""")
 panel(t,'rank');a=read(t)
 assert a['native']==a['cache']==a['ram'] and a['ram']['rank']==0 and t.locator('#km3135Rank').is_enabled(),a
 t.screenshot(path=str(out/'before.png'))
 t.evaluate("""()=>{window.rankAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreRankPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
  if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).master135?.rank===1){window.rankAborts++;this.transaction.abort();}return r;};}""")
 t.locator('#km3135Rank').tap()
 t.wait_for_function("window.rankAborts>0&&!km328Writing&&!km390Entering")
 z=read(t);t.screenshot(path=str(out/'abort.png'))
 ok=all(z[k]==a[k] for k in a if k!='abort') and t.locator('#km3135Rank').is_enabled() and not errors
 d=dict(width=w,passed=ok,before=a,abort=z,errors=errors)
 if ok:
  t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreRankPut;}")
  pending=t.evaluate("""async()=>{const db=km328Db,tr=db.transaction;let release;
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{$('km3135Rank').click();db.transaction=tr;for(let i=0;i<120&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native completion');
      const x={rank:km3135San(state.master135,state).rank,dupe:await km3135Change('tal','def'),busy:$('app').inert};release();return x;
    }finally{db.transaction=tr;}}""")
  assert pending==dict(rank=0,dupe=False,busy=True),pending
  d['pending']=pending
  t.wait_for_function("!km390Entering&&km3135San(state.master135,state).rank===1")
  g=read(t);assert g['native']==g['cache']==g['ram'] and g['bonus']=={'atk':6,'def':4,'hp':30},g
  assert g['hp']==a['hp'] and g['mp']==a['mp'] and g['maxHp']==a['maxHp']+30 and g['atk']==a['atk']+6 and g['def']==a['def']+4,g
  assert t.evaluate("async()=>await km3135Change('rank')") is False
  t.screenshot(path=str(out/'accepted.png'))
  def abort_talent(v,action,expected):
   t.evaluate("""v=>{const p=IDBObjectStore.prototype,put=window.restoreRankPut;window.talentAborts=0;p.put=function(raw,k){const r=put.apply(this,arguments);if(k===SAVE_V32&&typeof raw==='string'&&JSON.parse(raw).master135?.tal?.atk===v){window.talentAborts++;this.transaction.abort();}return r;};}""",v)
   try:
    t.locator(action).tap()
    t.wait_for_function("window.talentAborts>0&&!km390Entering&&!km328Writing")
    z=read(t)
    assert z==expected,z
   finally:t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreRankPut;}")
   return z
  panel(t,'tal')
  d['talent_abort']=abort_talent(1,'[data-talent=atk]',g)
  t.locator('[data-talent=atk]').tap()
  t.wait_for_function("!km390Entering&&km3135San(state.master135,state).tal.atk===1")
  q=read(t);assert q['native']==q['cache']==q['ram'] and q['atk']==g['atk']+3 and q['free']==g['free']-1,q
  t.locator('#km3135Reset').tap();t.locator('#km3135No').tap()
  assert (read(t))['ram']==q['ram']
  t.locator('#km3135Reset').tap()
  d['reset_abort']=abort_talent(0,'#km3135Yes',q)
  t.locator('#km3135Yes').tap()
  t.wait_for_function("!km390Entering&&km3135San(state.master135,state).tal.atk===0")
  cl=read(t);assert cl['native']==cl['cache']==cl['ram']==g['ram'] and cl['atk']==g['atk'] and cl['free']==g['free'],cl
  t.locator('[data-talent=hp]').tap()
  t.wait_for_function("!km390Entering&&km3135San(state.master135,state).tal.hp===1")
  last=read(t);assert last['maxHp']==g['maxHp']+15 and last['hp']==a['hp']
  t.locator('#km3135Back').tap();assert not t.locator('#km3135Reset').count()
  t.close();t=boot();panel(t,'rank');re=read(t)
  assert re['native']==re['cache']==re['ram']==last['ram'] and re['bonus']==last['bonus'] and not errors,re
  d.update(confirmed=g,talent=q,reset=cl,reopened=re,back=True)
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close();sys.exit(not ok)
