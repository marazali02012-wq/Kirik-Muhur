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
    result=dict(width=w,before=a,after=b,passed=passed,errors=errors)
    (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
    browser.close();sys.exit(not passed)
