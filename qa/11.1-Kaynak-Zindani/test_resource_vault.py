"""11.1 resource dungeon (Hazine Mahzeni) in the real game (V12).
Real taps: ZİNDAN -> Kaynak zindanı (Hazine Mahzeni) -> MÜCADELEYE GİR. Victory by the real game tick (the guardian's HP
is held at 1, the hero's own attacks finish it); defeat by the real death path. RED TEAM: level gate, forced entry
without right, defeat gives nothing and spends the right, no equipment, reload persistence.
Synthetic profile (seed.json); no player save. usage: test_resource_vault.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:700])
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    def boot():
        t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    def settle():
        calm = 0
        for _ in range(80):
            t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(250)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); calm = 0; continue
            calm = calm + 1 if not t.evaluate('km325RewardQueue.length') else 0
            if calm >= 3: break
        t.evaluate("closeModal()")
    def menu():
        t.evaluate("closeModal()"); t.locator('#km3106DungeonBtn').tap(); t.wait_for_timeout(300)
        item = t.locator('[data-km3124-id="resdungeon"]:visible'); txt = item.inner_text().replace('\n', ' ')
        item.tap(); t.wait_for_timeout(300)
        return t.evaluate("""s=>({item:s,title:document.querySelector('.km1101 h1')?.innerText,rights:$('km1101Rights')?.innerText,enter:$('km1101Enter')?.disabled,
          tiles:[...document.querySelectorAll('.km1101 .km3107loot')].map(x=>x.innerText.replace(/\\n/g,' ')),req:document.querySelector('.km1101 .km3166req')?.innerText.replace(/\\n/g,' '),state:$('km1101State')?.innerText,
          overflow:(()=>{const s=document.querySelector('.km1101');return !s||s.scrollWidth>s.clientWidth+1})()})""", txt)
    def w(): return t.evaluate("({c:state.coins,m:state.materials,inv:state.inv.length,mail:(state.mail200||[]).length,wins:km3101San(state.bossLife).res_vault?.wins||0,left:km3102Access(KM1101_RES).remaining})")
    t.goto('file://' + os.path.abspath(html)); boot()
    t.evaluate("()=>{km3156Suspend();state.level=20;state.xp=0;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    m0 = S['locked'] = menu(); t.screenshot(path=f'{out}/kilitli.jpg', quality=70)
    check('Sv20: entry locked, Sv 25 shown, button disabled', 'Kilitli' in m0['item'] and 'Sv 25' in m0['item'] and m0['enter'] is True and '20 / 25' in m0['req'] and m0['state'] == 'Gerekli: Sv 25', m0)
    S['forcedLow'] = t.evaluate("(async()=>{const ok=await km388Start(KM1101_RES);const r=!!km388Run;if(km388Run)km388Exit(true);return {ok:!!ok,r}})()")
    check('Sv20: forced start refused', not S['forcedLow']['ok'] and not S['forcedLow']['r'], S['forcedLow'])
    t.evaluate("()=>{closeModal();state.level=40;state.xp=0;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    m1 = S['open'] = menu(); t.screenshot(path=f'{out}/acik.jpg', quality=70)
    check('menu entry real: Hazine Mahzeni open, 2/2 rights', 'Açık' in m1['item'] and m1['title'] == 'HAZİNE MAHZENİ' and '2/2' in m1['rights'] and m1['enter'] is False, m1)
    check('shown reward: 470 gold + 22 dust at Sv40, no equipment tile', len(m1['tiles']) == 2 and '470' in m1['tiles'][0] and '22' in m1['tiles'][1], m1['tiles'])
    check('no horizontal overflow', not m1['overflow'], m1)
    b0 = S['before'] = w()
    t.locator('#km1101Enter').tap()
    t.wait_for_function("km388Run?.def.kind==='resvault'&&km388Run.status==='active'&&state.enemies.length>0", timeout=20000)
    S['run'] = t.evaluate("({name:state.enemies[0].name,lvl:state.enemies[0].lvl,hp:state.enemies[0].maxHp,left:km3102Access(KM1101_RES,km388Run.snapshot).remaining})")
    check('run started: Hazine Bekçisi, right spent on entry', S['run']['name'] == 'Hazine Bekçisi' and S['run']['left'] == 1, S['run'])
    t.evaluate("()=>{window.__qaKill=setInterval(()=>{if(!km388Run||km388Run.status!=='active')return clearInterval(window.__qaKill);for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);state.autoBattle=true;state.paused=false;state.player.hp=state.player.maxHp},150)}")
    t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=60000); t.wait_for_timeout(2500)
    S['won'] = t.evaluate("({status:km388Run.status,reward:km388Run.reward&&{gold:km388Run.reward.gold,dust:km388Run.reward.dust,item:km388Run.reward.item},c:km388Run.snapshot.coins,m:km388Run.snapshot.materials,inv:km388Run.snapshot.inv.length,text:$('modalBody').innerText})")
    t.screenshot(path=f'{out}/zafer.jpg', quality=70)
    r = S['won']
    check('victory pays exactly 470 gold + 22 dust, no item', r['status'] == 'won' and r['reward'] == {'gold': 470, 'dust': 22, 'item': None} and r['c'] == b0['c'] + 470 and r['m'] == b0['m'] + 22 and r['inv'] == b0['inv'], (b0, r))
    t.evaluate("km388Exit(true)"); t.wait_for_timeout(600); t.evaluate("closeModal()")
    a1 = S['after'] = w()
    check('world keeps reward, 1 win, 1 right left, no mail item', a1['c'] == b0['c'] + 470 and a1['m'] == b0['m'] + 22 and a1['wins'] == 1 and a1['left'] == 1 and a1['mail'] == b0['mail'], a1)
    # defeat: the real death path
    menu(); t.locator('#km1101Enter').tap()
    t.wait_for_function("km388Run?.def.kind==='resvault'&&km388Run.status==='active'", timeout=20000)
    # the guardian's own hits kill the hero (HP 1, attack raised): the game's real death path ends the run
    t.evaluate("()=>{state.player.hp=1;for(const e of state.enemies)e.attack=99999;state.autoBattle=true;state.paused=false}")
    t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=30000); t.wait_for_timeout(800)
    S['lost'] = t.evaluate("({status:km388Run.status,reward:km388Run.reward||null,c:km388Run.snapshot.coins,m:km388Run.snapshot.materials})")
    t.screenshot(path=f'{out}/yenilgi.jpg', quality=70)
    check('defeat: no gold, no dust', S['lost']['status'] == 'lost' and not S['lost']['reward'] and S['lost']['c'] == a1['c'] and S['lost']['m'] == a1['m'], S['lost'])
    t.evaluate("km388Exit(true)"); t.wait_for_timeout(600); settle()
    m2 = S['spent'] = menu()
    check('both rights used: 0/2, button closed', '0/2' in m2['rights'] and m2['enter'] is True, m2)
    S['forced'] = t.evaluate("(async()=>{const ok=await km388Start(KM1101_RES);const r=!!km388Run;if(km388Run)km388Exit(true);return {ok:!!ok,r}})()")
    check('forced 3rd entry refused', not S['forced']['ok'] and not S['forced']['r'], S['forced'])
    snap = w(); t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.wait_for_timeout(400); after = w()
    S['reload'] = {'before': snap, 'after': after}
    check('reload: gold, dust, wins and rights persist', snap == after, S['reload'])
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
