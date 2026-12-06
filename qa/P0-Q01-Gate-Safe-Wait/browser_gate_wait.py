"""Controlled mission-13 reproduction in real Chromium, using isolated QA profiles.
Only initial position/progress is injected; subsequent movement, damage, portals and
rewards run normally. Natural-chain and physical-device tests remain separate.
"""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

old,new,out=map(Path,sys.argv[1:4])
out.mkdir(parents=True,exist_ok=True)
READ="""()=>({zone:state.zone,mode:state.mode,hp:state.player.hp,gate:km3130Gate(),
route:state.mapRoute&&{...state.mapRoute},battle:state.autoBattle,m:state.missionIndex,
rc:[...state.questRewards],gold:state.coins,pos:[state.player.x,state.player.y]})"""
rows=[]
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    for width in (360,412):
        for label,html in (('before',old),('after',new)):
            c=browser.new_context(viewport={'width':width,'height':800 if width==360 else 915},
                                  has_touch=True,is_mobile=True)
            t=c.new_page(); errors=[]
            t.on('pageerror',lambda e:errors.append(str(e)))
            row={'width':width,'variant':label,'errors':errors,'trace':[]}
            try:
                t.goto(html.resolve().as_uri())
                t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
                t.locator('#km3114Start').tap()
                for _ in range(4):
                    t.wait_for_timeout(300)
                    if t.locator('#km329Next').is_visible(): t.locator('#km329Next').tap()
                t.wait_for_function("state.mode==='game'",timeout=30000)
                t.evaluate("""()=>{closeModal();stopMissionMovement();state.level=9;
                    state.missionIndex=13;state.missionKills=0;state.questPhase='ready';
                    state.questRewards=Array.from({length:13},(_,i)=>'mission-'+i);
                    state.km3125Side=null;state.km3130Train=false;state.manual156=false;
                    state.paused=false;state.introRouting=false;state.player.hp=state.player.maxHp;
                    enterZone('ashpass',330,700);stopMissionMovement();}""")
                start=t.evaluate(READ); row['start']=start
                assert start['gate'] and start['gate']['kind']=='growth',start
                assert start['zone']=='ashpass' and start['m']==13,start
                deadline=time.monotonic()+(8 if label=='before' else 90)
                while time.monotonic()<deadline:
                    s=t.evaluate(READ);row['trace'].append(s)
                    if s['mode']=='dead' or s['zone']=='village':break
                    t.wait_for_timeout(400)
                s=t.evaluate(READ);row['end']=s
                row['observed_retreat']=any(v['route'] and v['route'].get('id')=='kmP0GateWait' for v in row['trace'])
                row['passed']=not errors and s['m']==13 and s['rc']==start['rc'] and (
                    (label=='before' and not any(v['route'] for v in row['trace']) and s['zone']!='village') or
                    (label=='after' and row['observed_retreat'] and s['zone']=='village' and s['mode']=='game' and s['hp']>0))
                t.screenshot(path=str(out/f'{label}-{width}.png'))
            except Exception as e:
                row['passed']=False;row['exception']=str(e)
                try:t.screenshot(path=str(out/f'{label}-{width}-error.png'))
                except Exception:pass
            finally:
                rows.append(row);c.close()
                (out/'gate-browser.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
                print(label,width,'PASS' if row['passed'] else 'FAIL',json.dumps(row.get('end',{}),ensure_ascii=False),flush=True)
    browser.close()
sys.exit(0 if len(rows)==4 and all(r['passed'] for r in rows) else 1)
