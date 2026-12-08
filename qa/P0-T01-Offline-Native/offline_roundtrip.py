"""Real daily tab: preview, paid reward, neighboring card and reopened receipt."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
src, out = map(Path, sys.argv[1:3])
w = int(sys.argv[3])
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ['CHROMIUM'], args=['--no-sandbox'])
    c=browser.new_context(viewport={'width':w,'height':round(w*2.2)},has_touch=True,is_mobile=True)
    errors=[]
    def boot():
        t=c.new_page()
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.goto(src.resolve().as_uri(), wait_until='domcontentloaded')
        t.wait_for_function('km328Booted',timeout=60000)
        t.locator('#km3114Start').tap()
        for _ in range(4):
            t.wait_for_timeout(260)
            if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
        t.wait_for_function("state.mode==='game'&&!km328Writing")
        return t
    t=boot()
    t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:12,xp:0,missionIndex:4,questRewards:['mission-0','mission-1','mission-2','mission-3','lv335-5','lv335-10'],off121:{at:Date.now(),min:120},jade110:0});
       state.cap106=km1106San(null,state);baseStats();if(!await km390Checkpoint())throw Error('fixture');}""")
    def read():
        return t.evaluate("""async()=>{const a=JSON.parse((await km328ReadIdb()).raw), b=JSON.parse(localStorage.getItem(SAVE_V32));
          const pick=w=>[w.level,w.xp,w.off121.min,w.jade110??0];return {native:pick(a),cache:pick(b),ram:pick(state),r:document.querySelector('.km121done')?.innerText,abort:window.offAborts||0};}""")
    t.evaluate("km121UI()")
    a=read()
    assert a['native']==a['cache']==a['ram'] and a['native'][2]==120,a
    t.evaluate("""()=>{window.offAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreOffPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
     if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).off121?.min===0){window.offAborts++;this.transaction.abort();}return r;};}""")
    t.locator('#km121Claim').tap()
    t.wait_for_function("window.offAborts>0&&!km328Writing&&!km390Entering")
    b=read()
    assert a['native']==b['native'] and b['abort']>0 and not errors,(a,b,errors)
    passed=b['ram']==b['native']==b['cache'] and 'geri alındı' in (b.get('r') or '')
    assert passed,(a,b)
    t.screenshot(path=str(out/'rejected.png'))
    t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreOffPut;}")
    assert t.evaluate("async()=>await km121Claim(state.off121.at-1)") == {'ok':False,'why':'clock'}
    pending=t.evaluate("""async()=>{const db=km328Db,tr=db.transaction;let release;
      db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
      try{document.querySelector('#km121Claim').click();db.transaction=tr;for(let i=0;i<120&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('no native completion');
        const q={dupe:await km121Claim(),min:state.off121.min,xp:state.xp};release();return q;
      }finally{db.transaction=tr;}}""")
    assert pending==dict(dupe=dict(ok=False,why='busy'),min=120,xp=0),pending
    t.wait_for_function("!km390Entering&&!km328Writing&&state.off121.min===0")
    g=read()
    assert g['native']==g['cache']==g['ram'] and g['native'][:3]==[12,120,0] and g['native'][3]['frag']==2 and '+120 XP' in g['r'],g
    t.screenshot(path=str(out/'accepted.png'))
    t.close();t=boot();t.evaluate("km121UI()")
    re=read()
    assert re['native']==re['cache']==re['ram']==g['native'] and not errors,re
    assert t.evaluate("async()=>await km121Claim()")=={'ok':False,'why':'empty'}
    result=dict(width=w,before=a,after=b,pending=pending,confirmed=g,reopened=re,passed=passed,errors=errors)
    (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
    browser.close();sys.exit(not passed)
