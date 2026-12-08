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
    d=t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:500,xp:0,missionIndex:4,questRewards:['mission-0','mission-1','mission-2','mission-3'],off121:{at:Date.now(),min:120},jade110:null,peri165:{lv:99,xp:km3165Need(99)-1}});
       state.cap106=km1106San(null,state);baseStats();if(!await km390Checkpoint())throw Error('fixture');const rate=km121Rate(state);km121UI();return {rate,want:km3165Need(99)-1};}""")
    assert d['rate']>1
    t.locator('#km121Claim').tap()
    t.wait_for_function("!km390Entering&&!km328Writing&&state.peri165.lv===100")
    actual=t.evaluate("""async()=>{const r=JSON.parse((await km328ReadIdb()).raw);return {p:r.peri165,min:r.off121.min,j:r.jade110.frag,text:document.querySelector('.km121done').innerText,disabled:document.querySelector('#km121Claim').disabled};}""")
    assert actual['p']['lv']==100 and actual['p']['xp']==0 and actual['min']==0 and actual['j']==2 and actual['disabled'] and '+1 XP' in actual['text'] and not errors,actual
    t.evaluate("()=>{state.off121={at:Date.now(),min:60};km121UI();}")
    assert t.locator('#km121Claim').is_disabled()
    assert t.evaluate("async()=>await km121Claim()")=={'ok':False,'why':'cap'}
    assert t.evaluate("state.off121.min")==60
    data=dict(width=w,passed=True,rates=d,confirmed=actual,blockedMinutes=60,errors=errors)
    (out/'result.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));print(json.dumps(data,ensure_ascii=False))
    browser.close()
