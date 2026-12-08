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
    t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:38,xp:0,missionIndex:12,questPhase:'ready',questRewards:Array.from({length:12},(_,i)=>'mission-'+i),trial166:null});
      state.cap106=km1106San(null,state);baseStats();if(!km3166Access().ready)throw Error(JSON.stringify(km3166Access()));
      if(!await km390Checkpoint())throw Error('fixture');km3166UI();}""")
    def read():
        return t.evaluate("""async()=>{const r=JSON.parse((await km328ReadIdb()).raw),c=JSON.parse(localStorage.getItem(SAVE_V32)),p=state.player;
           return {native:r.trial166?.cleared||0,cache:c.trial166?.cleared||0,ram:km3166San(state).cleared,stats:[p.maxHp,p.attack,p.def],toast:$('toast').textContent,abort:window.trialAborts||0};}""")
    a=read()
    assert a['native']==a['cache']==a['ram']==0 and t.locator('#km3166Claim').is_enabled(),a
    t.evaluate("""()=>{window.trialAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restoreTrialPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
      if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).trial166?.cleared===1){window.trialAborts++;this.transaction.abort();}return r;};}""")
    t.locator('#km3166Claim').tap()
    t.wait_for_function("window.trialAborts>0&&!km328Writing&&!km390Entering")
    b=read()
    assert b['native']==0 and b['abort']>0 and not errors,b
    passed=b['native']==b['cache']==b['ram']==0 and b['stats']==a['stats']
    result=dict(width=w,before=a,abort=b,passed=passed,errors=errors)
    t.screenshot(path=str(out/'rejected.png'))
    if passed:
        assert 'açılmadı' in b['toast'] and t.locator('#km3166Claim').is_enabled()
        t.evaluate("()=>{IDBObjectStore.prototype.put=window.restoreTrialPut;}")
        assert t.evaluate("async()=>await km3166Claim(1)") is False
        pend=t.evaluate("""async()=>{const db=km328Db,tr=db.transaction;let release;
          db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
          try{$('km3166Claim').click();db.transaction=tr;for(let i=0;i<120&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native callback');
            const q={twice:await km3166Claim(0),cleared:km3166San(state).cleared,disabled:$('km3166Claim').disabled};release();return q;
          }finally{db.transaction=tr;}}""")
        assert pend==dict(twice=False,cleared=0,disabled=True),pend
        t.wait_for_function("!km390Entering&&!km328Writing&&state.trial166?.cleared===1")
        g=read()
        assert g['native']==g['cache']==g['ram']==1 and g['stats']==[x+y for x,y in zip(a['stats'],[20,3,2])] and 'Taş Nefesi öğrenildi' in g['toast'],g
        assert t.evaluate("km3166Access().i===1&&!km3166Access().ready")
        t.screenshot(path=str(out/'accepted.png'))
        t.close();t=boot();t.evaluate("km3166UI()");re=read()
        assert re['native']==re['cache']==re['ram']==1 and re['stats']==g['stats'] and not errors,re
        assert t.evaluate("async()=>await km3166Claim(0)") is False
        result.update(pending=pend,confirmed=g,reopened=re)
    (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
    browser.close();sys.exit(not passed)
