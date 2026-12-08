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
    def panel(t):
        t.evaluate("km3124Category('event',0)")
        q=t.locator('[data-km122order="0"]')
        q.wait_for()
        return q
    t=boot()
    t.evaluate("""async()=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,level:4,coins:1000,materials:10,missionIndex:3,questRewards:['mission-0','mission-1','mission-2','lv335-5'],hunt122:null});
      state.xp=km29Need(4)-1; state.cap106=km1106San(null,state);baseStats();
      const d=km122Ledger(state); d.list[0].n=d.list[0].need; state.hunt122=d;
      if(!await km390Checkpoint())throw Error('fixture');}""")
    q=panel(t)
    before=q.inner_text()
    assert '182 XP' in before,before
    t.locator('[data-km122claim="0"]').tap()
    t.wait_for_function("!km390Entering&&!km328Writing&&state.hunt122.list[0].c&&state.level===5")
    q=panel(t)
    after=q.inner_text()
    if t.locator('[data-km122order="1"]').count():
        neighbor=t.locator('[data-km122order="1"]').inner_text()
        assert ' XP' in neighbor,neighbor
    else: neighbor=None
    def saved(t):
        return t.evaluate("""async()=>{const x=JSON.parse((await km328ReadIdb()).raw);return [x.level,x.xp,x.coins,x.materials,x.hunt122.list[0].c];}""")
    confirmed=saved(t)
    assert confirmed==[5,181,1120,12,True],confirmed
    q.screenshot(path=str(out/'card.png'))
    t.close();t=boot()
    reopened=panel(t).inner_text()
    assert saved(t)==confirmed and after==reopened and not errors,(confirmed,reopened,errors)
    assert t.evaluate("async()=>await km122Claim(0)")=={'ok':False,'why':'locked'}
    passed='Ödül alındı' in after and ' XP' not in after
    result=dict(width=w,passed=passed,before=before,after=after,reopened=reopened,saved=confirmed,neighbor=neighbor,errors=errors)
    (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False)); browser.close()
    sys.exit(0 if passed else 1)
