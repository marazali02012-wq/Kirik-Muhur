"""11.1 XP Arena balance probe: full real fights (no HP shortcuts) at each difficulty's gate level.
Hero gets one level-appropriate rarity-3 item per slot (km3163Tier), forge +5, no gems; auto battle.
usage: balance_probe.py <html> <seed> <out.json> [bare]  (bare: no gear at all)"""
import json, os, sys, time
from playwright.sync_api import sync_playwright
html, seed, outp = sys.argv[1:4]; bare = len(sys.argv) > 4 and sys.argv[4] == "bare"
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']; res = []
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    for diff, lv in [(1, 30), (2, 80), (3, 150), (0, 30)]:
        c = br.new_context(viewport={'width': 393, 'height': 852}, has_touch=True, is_mobile=True)
        c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
        t = c.new_page(); t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
        hero = t.evaluate(f"""()=>{{km3156Suspend();state.level={lv};state.xp=0;state.coins=9e6;state.materials=9e5;baseStats();
          const tier=km3163Tier({lv});for(const k of {'[]' if bare else 'KM332_SLOT_ORDER'}){{const id=km332Make(k,tier,3);state.inv.push(id);state.equipment[k]=id;state.slotEn[k]=5;}}
          baseStats();state.player.hp=state.player.maxHp;state.player.mp=state.player.maxMp;save(false,null,true);
          return {{tier,atk:state.player.attack,def:state.player.def,hp:state.player.maxHp,power:km324Power()}}}}""")
        t.evaluate(f"km1102Diff={diff}")
        ok = t.evaluate("(async()=>!!(await km388Start(KM3132_XPA)))()")
        t0 = time.time()
        t.evaluate("()=>{state.autoBattle=true;state.manual156=false;state.paused=false}")
        t.wait_for_function("!km388Run||km388Run.status!=='active'", timeout=200000, polling=500)
        r = t.evaluate("({status:km388Run?.status,wave:km388Run?.wave,left:km388Run?.left,diff:km388Run?.diff,hp:km388Run?Math.round(state.player.hp):null})")
        r.update({'level': lv, 'hero': hero, 'entered': ok, 'seconds': round(time.time() - t0, 1)})
        print(r); res.append(r); c.close()
    br.close()
json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
