"""Natural fight probe for Hazine Mahzeni (no HP assist): the synthetic hero at a given level with the
level-appropriate gear the game itself generates (km332Make, Epic +0, every slot), auto battle only.
usage: balance_probe.py <html> <seed> <level> -> JSON line"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, lv = sys.argv[1], sys.argv[2], int(sys.argv[3])
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': 393, 'height': 852}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); t.goto('file://' + os.path.abspath(html))
    t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000); t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    t.evaluate("""lv=>{km3156Suspend();km335CheckLevelRewards=()=>{};state.level=lv;state.xp=0;const tier=km3163Tier(lv);for(const s of KM332_SLOT_ORDER){try{const id=km332Make(s,tier,4,0);state.inv.push(id);if(km381Allowed(id,state.classId,state.level,state.inv))state.equipment[s]=id;}catch(e){}}baseStats();state.player.hp=state.player.maxHp;state.player.mp=state.player.maxMp;syncUI();save(false,null,true)}""", lv)
    t.evaluate("closeModal()")
    t.evaluate("(async()=>{await km388Start(KM1101_RES)})()"); t.wait_for_function("km388Run?.status==='active'", timeout=20000)
    info = t.evaluate("({hp:state.player.maxHp,atk:state.player.attack,def:state.player.def,boss:{hp:state.enemies[0].maxHp,atk:state.enemies[0].attack,def:state.enemies[0].def},power:km3159Power()})")
    t.evaluate("()=>{state.autoBattle=true;state.paused=false;window.__t0=performance.now()}")
    t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=200000, polling=500)
    res = t.evaluate("({status:km388Run.status,sec:Math.round((performance.now()-window.__t0)/100)/10,hpLeft:Math.round(km388Run.status==='won'?state.player.hp:0)})")
    print(json.dumps({'level': lv, **info, **res}, ensure_ascii=False)); br.close()
