"""09.1 / KFS-E07-E09 audit: pet, mount and wing screens show what the game really applies.

Real UI taps on the Gelişim > Pet / Binek / Kanatlar screens; the 'current -> next' values shown before
an upgrade must equal the measured player stats after it. Pet hits are measured through the real
game tick, mount speed through the real riding state. Synthetic profile (seed.json); no player save.
usage: test_companion_wing.py <html> <seed> <width> <out>"""
import json, os, re, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, info)
num = lambda x: float(re.sub(r'[^0-9,.-]', '', x).replace(',', '.'))
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    boot = lambda: t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.goto('file://' + os.path.abspath(html)); boot()
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    t.evaluate("""()=>{km3156Suspend();state.level=4;state.xp=0;state.coins=500000;state.materials=50000;state.petOpen=true;state.mountOpen=true;
      baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}""")
    stats = "({atk:state.player.attack,def:state.player.def,hp:state.player.maxHp,speed:state.player.speed,pet:state.petLv,mount:state.mountLv})"
    def screen(kind):
        t.evaluate(f"km3124Category('growth',{1 if kind=='pet' else 2})"); t.wait_for_timeout(300)
        rows = t.evaluate("[...document.querySelectorAll('.km3129stats>div')].map(d=>[d.querySelector('span').textContent,d.querySelector('b').textContent])")
        return {k: v for k, v in rows}
    def parse(v):
        cur, _, nxt = v.partition('→'); return num(cur), (num(nxt) if nxt else None)
    for kind in ['pet', 'mount']:
        for step in range(5):   # Sv1 -> Sv4 must stop at character level 4
            before = t.evaluate(stats); shown = screen(kind)
            t.screenshot(path=f'{out}/{kind}-sv{before[kind]}.jpg', quality=65)
            disabled = t.locator('#km3129Up').is_disabled(); why = t.locator('.km3129why').text_content()
            if disabled:
                S[f'{kind}-stop'] = {'lv': before[kind], 'why': why}; break
            t.locator('#km3129Up').tap(); t.wait_for_timeout(300)
            after = t.evaluate(stats)
            S[f'{kind}-{before[kind]}'] = {'shown': shown, 'before': before, 'after': after}
            check(f'{kind} level +1 at Sv{before[kind]}', after[kind] == before[kind] + 1)
            if kind == 'pet':
                a0, a1 = parse(shown['Kalıcı saldırı'])
                check(f'pet attack shown {a0}->{a1}', after['atk'] - before['atk'] == a1 - a0, (before, after))
                d0, d1 = parse(shown['Vuruş hasarı']); real = t.evaluate("km334PetDmg()")
                check(f'pet hit shown {d1} == real {real}', d1 == real)
            else:
                h0, h1 = parse(shown['Kalıcı can']); f0, f1 = parse(shown['Kalıcı savunma'])
                check(f'mount hp shown {h0}->{h1}', after['hp'] - before['hp'] == h1 - h0, (before, after))
                check(f'mount def shown {f0}->{f1}', after['def'] - before['def'] == f1 - f0, (before, after))
                sp = t.evaluate("Math.round((km334MountMul()-1)*100)"); s1 = parse(shown['Biniş hızı'])[1]
                check(f'mount speed shown %{s1} == real %{sp}', s1 == sp)
        check(f'{kind} capped by hero level', S.get(f'{kind}-stop', {}).get('lv') == 4 and 'Karakter seviyesi' in S[f'{kind}-stop']['why'], S.get(f'{kind}-stop'))
    t.evaluate("closeModal()")
    # pet damage through the real tick: one enemy beside the hero, the hero does not attack
    S['petCombat'] = t.evaluate("""async()=>{state.enemies=enemiesFor('forest');const e=state.enemies.find(x=>!x.dead&&!x.boss&&!KM326_CREATURES[x.type]?.story);
      state.enemies=[e];e.x=state.player.x+60;e.y=state.player.y;e.hp=e.maxHp=1e6;e.attack=0;e.speed=0;state.pet=true;state.petTimer=0;state.petHits=0;
      state.manual156=false;state.autoBattle=false;state.paused=false;const p=state.player;const hold=setInterval(()=>{p.cd=p.skillCd=p.skill2Cd=p.skill3Cd=999;e.x=p.x+60;e.y=p.y},50);
      const hp0=e.hp,want=km334PetDmg();await new Promise(r=>setTimeout(r,4500));clearInterval(hold);km3156Suspend(false);return {dmg:hp0-e.hp,hits:state.petHits,want,cd:km334PetCd()}}""")
    pc = S['petCombat']; check('pet hits in real tick', pc['hits'] >= 1 and pc['dmg'] >= pc['want'], pc)
    # mount: riding speed equals base speed x km334MountMul
    S['ride'] = t.evaluate("(()=>{state.enemies=[];state.mount=true;baseStats();const r=km336Riding(),s=state.player.speed;state.mount=false;baseStats();return {riding:r,ride:s,walk:state.player.speed,mul:km334MountMul()}})()")
    rd = S['ride']; check('mount riding speed', rd['riding'] and abs(rd['ride'] - rd['walk'] * rd['mul']) < 0.01, rd)
    # wings: unlock + upgrade through the real wing screen, bonus = 2n ATK, n DEF, 8n HP
    t.evaluate("state.level=10;baseStats();save(false,null,true)")
    t.evaluate("km3134UI('wing')"); t.wait_for_timeout(400)
    t.screenshot(path=f'{out}/kanat.jpg', quality=65)
    S['wingButtons'] = t.evaluate("[...document.querySelectorAll('.km3134screen button')].filter(b=>b.offsetParent).map(b=>[b.id,b.textContent.trim().slice(0,30),b.disabled])")
    w0 = t.evaluate(stats)
    S['wing'] = t.evaluate("""(()=>{const a=km3134Change('wing','unlock','feather'),b=km3134Change('wing','equip','feather'),u=km3134Change('wing','up','feather'),u2=km3134Change('wing','up','feather');
      return {a,b,u,u2,n:km3134San(state.look134).wings.feather,bonus:km3134Bonus(),shape:km3157Shape('feather','crest'),shapeSaved:km3134San(state.look134).wingShape.feather||null}})()""")
    w1 = t.evaluate(stats); wg = S['wing']; n = wg['n']
    check('wing unlock/equip/up', wg['a'] and wg['b'] and wg['u'] and n == 3, wg)
    check('wing bonus applied', (w1['atk'] - w0['atk'], w1['def'] - w0['def'], w1['hp'] - w0['hp']) == (2 * n, n, 8 * n), (w0, w1, wg))
    check('wing shape at 3 stars', wg['shape'] and wg['shapeSaved'] == 'crest', wg)
    snap = t.evaluate(stats + "&&{...(" + stats + "),look:JSON.stringify(km3134San(state.look134))}")
    t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    re_ = t.evaluate(stats + "&&{...(" + stats + "),look:JSON.stringify(km3134San(state.look134))}")
    S['reload'] = {'before': snap, 'after': re_}
    check('persist after reload', {k: snap[k] for k in ('pet', 'mount', 'look', 'atk', 'def', 'hp')} == {k: re_[k] for k in ('pet', 'mount', 'look', 'atk', 'def', 'hp')}, (snap, re_))
    # The synthetic Sv jump's level reward opens a moment after reload (km325RewardTick). The game blocks
    # menus while a reward is open (km196/km197: km325RewardOpen -> false), so close every reward with DEVAM
    # and continue only after 1.5 s with no open reward and an empty reward queue (09.1 race root cause).
    quiet = 0; S['rewardSettle'] = []
    for _ in range(60):
        st = t.evaluate("({open:km325RewardOpen,queue:km325RewardQueue.length,t:Math.round(performance.now())})")
        S['rewardSettle'].append(st)
        if st['open']:
            t.locator('#km325RewardOk').tap(); quiet = 0
        elif st['queue'] == 0:
            quiet += 1
            if quiet >= 5: break
        else:
            quiet = 0
        t.wait_for_timeout(300)
    check('reward window settled before menu check', quiet >= 5 and not t.evaluate('km325RewardOpen'))
    S['beforeOverflow'] = t.evaluate("({reward:km325RewardOpen,h1:document.querySelector('#modalBody h1')?.textContent||null,can:km3134Can(),mode:state.mode,hp:state.player.hp})")
    S['overflow'] = t.evaluate("(()=>{km3124Category('growth',1);const a=document.querySelector('.km3129screen');return a?a.scrollWidth>a.clientWidth+1:null})()")
    check('no horizontal overflow', S['overflow'] is False)
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
