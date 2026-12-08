"""Real UI with native IndexedDB abort; no production or personal data."""
import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);green=sys.argv[4]=='green'
out.mkdir(exist_ok=True); data=dict(width=width,green=green,errors=[])
with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
  c=b.new_context(viewport=dict(width=width,height=round(width*2.2)),has_touch=True,is_mobile=True)
  t=c.new_page(); t.on('pageerror',lambda e:data['errors'].append(str(e)))
  def boot():
    t.goto(src.resolve().as_uri(),wait_until='domcontentloaded')
    t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
    for _ in range(4):
      t.wait_for_timeout(280)
      if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
    t.wait_for_function("state.mode==='game'&&!km328Writing",timeout=30000)
  def read():
    return t.evaluate("""async()=>{const d=await km328ReadIdb(); if(!d.ok||!d.raw)throw Error('missing native');const pick=x=>[x.coins,x.materials,x.look134.costumes.traveler??false,x.look134.costume,x.look134.wings.feather??0,x.look134.wing,x.mat29.wing_essence];return {native:pick(JSON.parse(d.raw)),local:pick(JSON.parse(localStorage.getItem(SAVE_V32))),memory:pick(state),aborts:window.lookAborts||0,toast:$('toast').textContent,stats:[state.player.attack,state.player.def,state.player.maxHp,state.player.hp]}}""")
  def panel(k):
    t.evaluate('k=>km3134UI(k)',k)
  def op(name,fail=False,cond=None):
    t.evaluate("""cond=>{window.lookAborts=0; if(!window.lookPut)window.lookPut=IDBObjectStore.prototype.put;
      IDBObjectStore.prototype.put=cond ? function(v,k){const rq=window.lookPut.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'){const x=JSON.parse(v);if((new Function('x','return '+cond))(x)){window.lookAborts++;this.transaction.abort()}}return rq} : window.lookPut;}""",cond if fail else None)
    t.locator(f'[data-lookact="{name}"]').tap()
    if fail:t.wait_for_function('window.lookAborts>0&&!km390Entering&&!km328Writing')
    else:t.wait_for_function("!km390Entering&&!km328Writing&&$('toast').textContent.includes('Koleksiyon güncellendi')")
    return read()
  def same(r,x):assert r['memory']==r['local']==r['native']==x,r
  try:
    boot()
    t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:12,coins:2000,materials:100,missionIndex:10,questRewards:[...Array.from({length:10},(_,n)=>'mission-'+n),'lv335-5','lv335-10'],look134:km3134San(null),mat29:km29MatSan({wing_essence:2})});baseStats();if(!km207WingReady(state,'feather')||!await km390Checkpoint())throw Error('fixture');}""")
    before=read(); x=[2000,100,False,None,0,None,2]; same(before,x);data['fixture']=before
    panel('costume');r=op('unlock',True,'x.look134.costumes.traveler===true');data['costumeAbort']=r
    t.screenshot(path=str(out/'abort.png'))
    if not green:
      assert r['native']==x and r['memory']==r['local']==[1900,92,True,None,0,None,2] and 'Koleksiyon güncellendi' in r['toast'],r
    else:
      same(r,x);assert 'Koleksiyon güncellendi' not in r['toast']
      x=[1900,92,True,None,0,None,2];same(op('unlock'),x)
      x[3]='traveler';same(op('equip'),x)
      panel('wing'); x[0]-=160;x[1]-=15;x[4]=1;same(op('unlock'),x)
      y=op('equip',True,"x.look134.wing==='feather'");same(y,x)
      x[5]='feather';z=op('equip');same(z,x);assert all(a>b for a,b in zip(z['stats'][:3],y['stats'][:3])),(z,y)
      q=op('up',True,'x.look134.wings.feather===2');same(q,x);assert q['stats']==z['stats'],(q,z)
      data['wingUpgradeAbort']=q
      t.screenshot(path=str(out/'wing-abort.png'))
      pend=t.evaluate("""async()=>{IDBObjectStore.prototype.put=window.lookPut;const db=km328Db,tr=db.transaction;let release;
        db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){
          let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
        try{document.querySelector('[data-lookact=up]').click();db.transaction=tr;
         for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('missing terminal event');
         const r={busy:km390Entering,disabled:document.querySelector('[data-lookact=up]').disabled,repeat:await km3134Change('wing','up','feather'),coins:state.coins,level:state.look134.wings.feather};
         release();return r;}finally{db.transaction=tr;}}""")
      assert pend==dict(busy=True,disabled=True,repeat=False,coins=1740,level=1),pend
      data['pending']=pend
      x[0]-=60;x[4]=2;x[6]-=1
      t.wait_for_function("!km390Entering&&state.look134.wings.feather===2&&$('toast').textContent.includes('Koleksiyon güncellendi')")
      q=read();same(q,x);data['wingUpgrade']=q;t.screenshot(path=str(out/'wing-success.png'))
      r=op('remove',True,'x.look134.wing===null');same(r,x);assert r['stats']==q['stats']
      x[5]=None;q=op('remove');same(q,x);assert q['stats']==before['stats'],(q,before)
      t.close();t=c.new_page();boot();r=read();same(r,x);data['reload']=r
    assert not data['errors'],data['errors'];data['passed']=True
  except Exception as e:data.update(passed=False,exception=str(e))
  finally:
    (out/'result.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));print(json.dumps(data,ensure_ascii=False));c.close();b.close()
sys.exit(not data['passed'])
