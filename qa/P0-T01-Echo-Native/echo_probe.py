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
 def panel(t):
  t.evaluate("()=>{state.paused=true;$('modal').classList.remove('hidden');km333Screen($('modalBody'));}")
  t.locator('.km193BookNav').tap();t.locator('[data-book="echo"]').tap()
 def read(t):
  return t.evaluate("""async()=>{const n=JSON.parse((await km328ReadIdb()).raw),lc=JSON.parse(localStorage.getItem(SAVE_V32));return {native:n.book193===true,cache:lc.book193===true,ram:km193Learned(),other:km194San(),atk:state.player.attack,toast:$('toast').textContent,disabled:$('km193Learn')?.disabled,abort:window.bookAborts||0};}""")
 t=boot();t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:38,xp:0,missionIndex:16,questPhase:'ready',questRewards:Array.from({length:16},(_,i)=>'mission-'+i),trial166:{cleared:1},book193:false,book194:[]});
  state.cap106=km1106San(null,state);baseStats();if(!await km390Checkpoint())throw Error('fixture');}""")
 panel(t);a=read(t);assert a['native']==a['cache']==a['ram'] is False and not a['disabled'],a
 t.locator('[data-book="scroll2"]').tap();assert t.locator('#km193Learn').is_disabled()
 t.locator('[data-book="echo"]').tap()
 t.evaluate("""()=>{window.bookAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreBookPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
  if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).book193===true){window.bookAborts++;this.transaction.abort();}return r;};}""")
 t.locator('#km193Learn').tap();t.wait_for_function("window.bookAborts>0&&!km328Writing&&!km390Entering")
 z=read(t);assert z['native'] is False and not errors,z
 t.screenshot(path=str(out/'abort.png'))
 ok=z['cache']==z['ram'] is False and z['atk']==a['atk'] and not z['disabled'] and 'iptal' in z['toast']
 d=dict(width=w,passed=ok,before=a,abort=z,errors=errors)
 if ok:
  t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreBookPut;}")
  assert t.evaluate("""async()=>{const lv=state.level;state.level=29;try{return await km193Learn();}finally{state.level=lv}}""") is False
  assert t.evaluate("""async()=>{const q=state.questRewards;state.questRewards=q.filter(x=>x!=='mission-15');try{return await km193Learn()}finally{state.questRewards=q}}""") is False
  pending=t.evaluate("""async()=>{const db=km328Db,tr=db.transaction;let release;
    db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    try{$('km193Learn').click();db.transaction=tr;for(let i=0;i<120&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native completion');
      const x={learned:km193Learned(),dupe:await km193Learn(),disabled:$('km193Learn').disabled};release();return x;
    }finally{db.transaction=tr;}}""")
  assert pending==dict(learned=False,dupe=False,disabled=True),pending
  d.update(pending=pending)
  t.wait_for_function("!km390Entering&&!km328Writing&&km193Learned()&&$('km193Learn')?.textContent==='ÖĞRENİLDİ'")
  g=read(t);assert g['native']==g['cache']==g['ram'] is True and not g['other'] and g['atk']==a['atk'] and g['disabled'],g
  assert t.evaluate("async()=>await km193Learn()") is False
  t.screenshot(path=str(out/'accepted.png'))
  t.close();t=boot();panel(t);re=read(t)
  assert re['native']==re['cache']==re['ram'] is True and re['atk']==g['atk'] and re['disabled'] and not errors,re
  t.locator('#km193Back').tap();assert t.locator('.km193BookNav').is_visible()
  d.update(confirmed=g,reopened=re,back=True)
 (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close();sys.exit(not ok)
