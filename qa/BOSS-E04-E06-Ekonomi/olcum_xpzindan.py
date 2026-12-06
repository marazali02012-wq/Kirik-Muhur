"""E05/E06 ölçüm: V26 XP Zindanı (150 sn sürekli dalga, öldürme başına XP) doğal savaşta kaç öldürme ve kaç seviye-payı verir.
11.1-XP-Denge-Olcumu-V24/balance_matrix.py'den uyarlandı: oyunun kendi girişi (km388Start), otomatik savaş, can/hasar kısayolu yok.
Ekipman: low = her yuvada seviyeye uygun sıradan eşya +0; v14 = nadirlik 3 + demirci +5. Günlük seviye sınırı ölçümü bozmasın diye
karakter 60 günlük (cap106.born) yapılır; XP ödülü oyunun kendi sonucu (run.reward.xp), kırpılmışsa 'capped' işaretlenir.
usage: olcum_xpzindan.py <v26.html> <seed.json> <out.json>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, outp = sys.argv[1:4]
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']; res = []
CASES = [('low', 0, 10), ('low', 1, 50), ('low', 2, 110), ('low', 3, 150), ('low', 3, 300), ('low', 3, 480),
         ('v14', 1, 50), ('v14', 2, 110), ('v14', 3, 150), ('v14', 3, 300), ('v14', 3, 480)]
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for gear, diff, lv in CASES:
        RAR, EN = {'low': (1, 0), 'v14': (3, 5)}[gear]
        c = br.new_context(viewport={'width': 393, 'height': 852}, has_touch=True, is_mobile=True)
        c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
        t = c.new_page(); errs = []; t.on('pageerror', lambda e: errs.append(str(e)))
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=120000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
        hero = t.evaluate(f"""()=>{{km3156Suspend();state.level={lv};state.xp=0;state.cap106={{born:km3101Day(Date.now())-60,bank:0}};state.missionIndex=Math.max(state.missionIndex,46);
          for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();
          const tier=km3163Tier({lv});for(const k of KM332_SLOT_ORDER){{const id=km332Make(k,tier,{RAR});state.inv.push(id);state.equipment[k]=id;state.slotEn[k]={EN};}}
          baseStats();state.player.hp=state.player.maxHp;state.player.mp=state.player.maxMp;if(!save(false,null,true))throw Error('save');
          return {{tier,atk:state.player.attack,def:state.player.def,hp:state.player.maxHp,power:km324Power()}}}}""")
        t.evaluate("()=>{km1102Set(KM3132_XPD,%d);closeModal();state.paused=false}" % diff)
        ok = t.evaluate("(async()=>!!(await km388Start(KM3132_XPD)))()")
        r = {'gear': gear, 'diff': diff, 'level': lv, 'hero': hero, 'entered': ok}
        if ok:
            t.wait_for_function("km388Run?.status==='active'&&state.enemies.length>0", timeout=30000)
            t.evaluate("()=>{state.autoBattle=true;state.manual156=false;state.paused=false}")
            t.wait_for_function("!km388Run||km388Run.status!=='active'", timeout=400000, polling=250)
            t.wait_for_timeout(500)
            r.update(t.evaluate(f"""()=>{{const R=km388Run;return {{status:R?.status,wave:R?.wave,kills:R?.reward?.kills??km1106Kills(R),xp:R?.reward?.xp??0,capped:!!R?.reward?.capped,
               perKill:km1106PerKill(KM3132_XPD,{lv},{diff}),hpLeft:Math.round(state.player.hp),levelNeed:{lv}*95}}}}"""))
            r['levelShare'] = round((r['kills'] or 0) * r['perKill'] / r['levelNeed'], 3)
        r['errors'] = errs
        print(json.dumps(r, ensure_ascii=False), flush=True); res.append(r); c.close()
    br.close()
json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
