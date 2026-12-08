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
    t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:500,xp:0,missionIndex:4,questRewards:['mission-0','mission-1','mission-2','mission-3'],peri165:null});
      state.cap106=km1106San(null,state);baseStats();state.player.hp=80;state.player.mp=40;
      if(!await km390Checkpoint())throw Error('fixture');km3165UI();}""")
    def read():
        return t.evaluate("""async()=>{let r=JSON.parse((await km328ReadIdb()).raw),c=JSON.parse(localStorage.getItem(SAVE_V32)),p=state.player;
        const row=w=>[w.level,w.peri165?.lv||0,w.peri165?.xp||0,w.player?.hp??w.hp,w.player?.mp??w.mp];return {native:row(r),cache:row(c),ram:row(state),stats:[p.maxHp,p.maxMp,p.attack,p.def],toast:$('toast').textContent,abort:window.periAborts||0,button:!!$('km3165Ascend')};}""")
    a=read()
    assert a['native']==a['cache']==a['ram']==[500,0,0,80,40],a
    assert t.locator('#km3165Ascend').is_enabled()
    t.evaluate("""()=>{window.periAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.restorePeriPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
      if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).peri165?.lv===1){window.periAborts++;this.transaction.abort();}return r;};}""")
    t.locator('#km3165Ascend').tap()
    t.wait_for_function("window.periAborts>0&&!km328Writing&&!km390Entering")
    b=read()
    assert b['native']==a['native'] and b['abort']>0 and not errors,(a,b,errors)
    t.screenshot(path=str(out/'after-abort.png'))
    passed=b['native']==b['cache']==b['ram']==a['native'] and b['stats']==a['stats'] and b['button'] and 'Sv500 korundu' in b['toast']
    result=dict(width=w,before=a,abort=b,passed=passed,errors=errors)
    if passed:
        assert t.locator('#km3165Ascend').is_enabled()
        t.evaluate("()=>{IDBObjectStore.prototype.put=window.restorePeriPut;}")
        pend=t.evaluate("""async()=>{const db=km328Db,tr=db.transaction;let release;
          db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
          try{$('km3165Ascend').click();db.transaction=tr;for(let i=0;i<120&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('native callback');
            const q={twice:await km3165Ascend(),peri:km3165San(state).lv,hp:state.player.hp,mp:state.player.mp,disabled:$('km3165Ascend').disabled};release();return q;
          }finally{db.transaction=tr;}}""")
        assert pend==dict(twice=False,peri=0,hp=80,mp=40,disabled=True),pend
        t.wait_for_function("!km390Entering&&!km328Writing&&state.peri165?.lv===1&&!$('km3165Ascend')")
        ack=read()
        assert ack['native']==ack['cache']==ack['ram']==[500,1,0,80,40] and ack['stats']==[x+y for x,y in zip(a['stats'],[25,8,4,2])],ack
        assert 'Peri dönüşümü tamamlandı' in ack['toast']
        t.screenshot(path=str(out/'accepted.png'))
        t.close();t=boot();t.evaluate("km3165UI()");re=read()
        assert re['native']==re['cache']==ack['native'] and re['ram'][:4]==ack['native'][:4] and re['ram'][4]>=ack['native'][4] and re['stats']==ack['stats'] and not re['button'] and not errors,re
        assert t.evaluate("async()=>await km3165Ascend()") is False
        result.update(pending=pend,confirmed=ack,reopened=re)
    (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
    browser.close();sys.exit(not passed)
