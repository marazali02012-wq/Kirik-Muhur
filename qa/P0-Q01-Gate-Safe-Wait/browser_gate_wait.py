"""Controlled mission-13 reproduction in real Chromium, using isolated QA profiles.
Only initial position/progress is injected; subsequent movement, damage, portals and
rewards run normally. The actual level-5 reward is checked exactly once, not ignored.
Arrival means the route has completed at the village NPC, not merely crossing a portal. Natural-chain and physical-device tests remain separate.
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
    for width in (320,360,393,412):
        for label,html in (('before',old),('after',new)):
            c=browser.new_context(viewport={'width':width,'height':{320:568,360:800,393:852,412:915}[width]},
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
                # At injected level 9, the real game grants level 5 once (150 gold).
                # Do not permit other receipts, duplicate rewards, or arbitrary currency changes.
                reward=t.evaluate("()=>KM335_LVREW.find(r=>r.lv===5)")
                assert reward['coin']==150,reward
                expected_rc=start['rc']+([] if 'lv335-5' in start['rc'] else ['lv335-5'])
                expected_gold=start['gold']+(0 if 'lv335-5' in start['rc'] else reward['coin'])
                npc=t.evaluate("()=>KM326_NPCS.village.find(n=>n.id==='elder')")
                def arrived(s):
                    return s['zone']=='village' and s['route'] is None and ((s['pos'][0]-npc['x'])**2+(s['pos'][1]-npc['y'])**2)**0.5<48
                deadline=time.monotonic()+(8 if label=='before' else 90)
                while time.monotonic()<deadline:
                    s=t.evaluate(READ);row['trace'].append(s)
                    if s['mode']=='dead' or (label=='after' and arrived(s)):break
                    t.wait_for_timeout(400)
                s=t.evaluate(READ);row['end']=s
                row['observed_retreat']=any(v['route'] and v['route'].get('id')=='kmP0GateWait' for v in row['trace'])
                row['reward_ok']=s['rc']==expected_rc and s['rc'].count('lv335-5')==1 and s['gold']==expected_gold
                row['arrived_npc']=arrived(s)
                row['passed']=not errors and s['m']==13 and row['reward_ok'] and (
                    (label=='before' and not any(v['route'] for v in row['trace']) and s['zone']!='village') or
                    (label=='after' and row['observed_retreat'] and row['arrived_npc'] and s['mode']=='game' and s['hp']>0))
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
sys.exit(0 if len(rows)==8 and all(r['passed'] for r in rows) else 1)
