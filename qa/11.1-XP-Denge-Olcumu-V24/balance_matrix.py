"""11.1 XP Arenası / XP Zindanı denge ölçümü (V24) — yalnız ölçüm, oyun değeri değiştirmez.
Gerçek savaş: oyunun kendi girişi (km388Start), otomatik savaş, can/hasar kısayolu yok. Süre oyun içi saniyedir (def.time - run.left).
Ekipman düzeyleri: bare = hiç ekipman; low = her yuvada seviyeye uygun sıradan (nadirlik 1) eşya +0; v14 = V14 ölçümündeki
nadirlik 3 + demirci +5 (mücevher yok). XP ödülü oyunun kendi formülünden (km3132DiffPrize) ve seviye ihtiyacı (seviye×95).
usage: balance_matrix.py <html> <seed> <xp_arena|xp_dungeon> <bare|low|v14> <out.json>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, content, gear, outp = sys.argv[1:6]
DEF = {'xp_arena': 'KM3132_XPA', 'xp_dungeon': 'KM3132_XPD'}[content]
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']; res = []
CASES = [(0, 10), (0, 30), (1, 30), (1, 50), (2, 80), (2, 110), (3, 150), (3, 200)]
SLOTS = {'bare': '[]', 'low': 'KM332_SLOT_ORDER', 'v14': 'KM332_SLOT_ORDER'}[gear]
RAR, EN = {'bare': (1, 0), 'low': (1, 0), 'v14': (3, 5)}[gear]
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    for diff, lv in CASES:
        c = br.new_context(viewport={'width': 393, 'height': 852}, has_touch=True, is_mobile=True)
        c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
        t = c.new_page(); errs = []; t.on('pageerror', lambda e: errs.append(str(e)))
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
        hero = t.evaluate(f"""()=>{{km3156Suspend();state.level={lv};state.xp=0;state.missionIndex=Math.max(state.missionIndex,46);
          for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();
          const tier=km3163Tier({lv});for(const k of {SLOTS}){{const id=km332Make(k,tier,{RAR});state.inv.push(id);state.equipment[k]=id;state.slotEn[k]={EN};}}
          baseStats();state.player.hp=state.player.maxHp;state.player.mp=state.player.maxMp;if(!save(false,null,true))throw Error('save');
          return {{tier,atk:state.player.attack,def:state.player.def,hp:state.player.maxHp,power:km324Power()}}}}""")
        t.evaluate(f"()=>{{km1102Set({DEF},{diff});closeModal();state.paused=false}}")
        ok = t.evaluate(f"(async()=>!!(await km388Start({DEF})))()")
        r = {'content': content, 'gear': gear, 'diff': diff, 'level': lv, 'hero': hero, 'entered': ok, 'errors': errs}
        if ok:
            t.wait_for_function("km388Run?.status==='active'&&state.enemies.length>0", timeout=30000)
            r['enemies'] = t.evaluate("state.enemies.map(e=>({hp:e.maxHp,atk:e.attack,def:e.def}))")
            t.evaluate("()=>{state.autoBattle=true;state.manual156=false;state.paused=false}")
            t.wait_for_function("!km388Run||km388Run.status!=='active'", timeout=400000, polling=250)
            r.update(t.evaluate(f"""()=>{{const R=km388Run,d={DEF};return {{status:R?.status,wave:R?.wave,diffRun:R?.diff,gameSec:R?Math.round((d.time-R.left)*10)/10:null,
               hpLeft:Math.round(state.player.hp),xpPrize:km3132DiffPrize(d,{lv},{diff}),levelNeed:{lv}*95}}}}"""))
            r['levelShare'] = round(r['xpPrize'] / r['levelNeed'], 2)
        print(json.dumps(r, ensure_ascii=False)); res.append(r); c.close()
    br.close()
json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
