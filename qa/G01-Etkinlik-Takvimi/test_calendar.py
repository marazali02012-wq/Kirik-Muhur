"""G01 Etkinlik takvimi in the real game (V22; baseline V21 for the RED).
Real taps: Etkinlik -> Takvim -> Git. Real fights: Hazine Mahzeni via its own Gir button, Kül Lordu via the game's start
(km388Start, the same call the boss menu makes); enemies held at 1 HP so auto battle wins (as the 11.1 tests).
Time: QA offset read live by Date.now (page-start script), so countdowns reaching zero are seen by the running page.
Synthetic profile (seed.json). usage: test_calendar.py <html> <seed> <width> <out> [baseline]"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
baseline = len(sys.argv) > 5 and sys.argv[5] == 'baseline'
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'baseline': baseline, 'steps': {}, 'errors': []}; S = R['steps']; A = []
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:900])
SHIFT = "(()=>{const n=Date.now.bind(Date);Date.now=()=>n()+Number(localStorage.getItem('__qaShift')||0)})()"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 915 if width == 412 else 568 if width == 320 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);localStorage.removeItem('__qaShift');sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    c.add_init_script(SHIFT)
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    def settle():
        for _ in range(40):
            t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(150)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
            if not t.evaluate('km325RewardQueue.length'): break
    t.evaluate("()=>{km3156Suspend();state.level=40;state.xp=0;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    def cal():
        t.evaluate("closeModal()"); t.locator('#km3124EventBtn').tap(); t.wait_for_timeout(250)
        t.locator('[data-km3131tab="1"]').tap(); t.wait_for_timeout(250)
        return t.evaluate("""()=>{const b=document.querySelector('#modalBody'),s=document.querySelector('.km3131screen');
          return {rows:Object.fromEntries([...b.querySelectorAll('.km205row')].map(a=>[a.dataset.km205,{g:a.dataset.group,text:a.querySelector('small').innerText,btn:a.querySelector('button')?.innerText||null,bh:a.querySelector('button')?.getBoundingClientRect().height||0,at:+(a.querySelector('[data-km205at]')?.dataset.km205at||0)}])),
           clock:document.querySelector('#km205Now')?.innerText||null,warn:!!b.querySelector('.km3131warn'),body:b.innerText,overflow:!s||s.scrollWidth>s.clientWidth+1}}""")
    def live():
        return t.evaluate("()=>Object.fromEntries([...document.querySelectorAll('.km205row')].map(a=>[a.dataset.km205,{g:a.dataset.group,text:a.querySelector('small').innerText}]))")
    def shift(ms): t.evaluate("ms=>localStorage.setItem('__qaShift',String(Number(localStorage.getItem('__qaShift')||0)+ms))", ms)
    def kill_loop(): t.evaluate("()=>{window.__qaKill=setInterval(()=>{if(!km388Run||km388Run.status!=='active')return clearInterval(window.__qaKill);for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);state.autoBattle=true;state.paused=false;state.player.hp=state.player.maxHp},150)}")
    def finish():
        t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=90000); t.wait_for_timeout(1500)
        st = t.evaluate("km388Run.status"); t.evaluate("km388Exit(true)"); t.wait_for_timeout(800); t.evaluate("closeModal()"); settle(); return st
    u0 = S['ui0'] = cal(); t.evaluate("document.querySelector('#km205cal,.km3131week')?.scrollIntoView({block:'start'})"); t.screenshot(path=f'{out}/takvim-0.jpg', quality=70)
    if baseline:
        check('V21 RED: calendar has no rights, timers or access ("Saatli canlı etkinlikler henüz uygulanmadı")', not u0['rows'] and 'henüz uygulanmadı' in u0['body'], u0['body'][-300:])
    else:
        rows = u0['rows']
        S['tsi'] = t.evaluate("(()=>{const d=new Date(Date.now()+3*3600000);return String(d.getUTCHours()).padStart(2,'0')+':'+String(d.getUTCMinutes()).padStart(2,'0')})()")
        check('Türkiye saati shown (UTC+3 from device clock), "henüz uygulanmadı" gone', u0['clock'] == S['tsi'] and 'henüz uygulanmadı' not in u0['body'] and 'sunucu saati yok' in u0['body'], [u0['clock'], S['tsi']])
        S['auth'] = t.evaluate("""(()=>{const o={};for(const d of [KM3132_XPA,KM3132_XPD,KM1101_RES,KM3167_GEAR,KM3102_ELITE,KM3104_WORLD]){const a=km3102Access(d);o[d.id]={locked:a.locked,rem:a.remaining,daily:d.daily,cd:a.cooldown}}o.tickets=km3103Wallet(state).tickets;o.hunt=km122Ledger(state).list.filter(x=>!x.c).length;return o})()""")
        a = S['auth']
        ok = all(rows[k]['g'] == 'active' and ('Kalan hak %d/%d' % (a[k]['rem'], a[k]['daily'])) in rows[k]['text'] for k in ['xp_arena', 'xp_dungeon', 'res_vault']) and rows['iron_vault']['g'] == 'locked' and a['iron_vault']['locked'] \
            and rows['seal_trial']['g'] == 'active' and ('Bilet %d/6' % a['tickets']) in rows['seal_trial']['text'] and rows['ash_elite']['g'] == 'active' and '60 dk' in rows['ash_elite']['text'] and '30 dk' in rows['world_colossus']['text'] \
            and rows['hunt']['g'] == 'active' and ('Kalan emir %d/3' % a['hunt']) in rows['hunt']['text']
        check('every row equals its own authority (rights, tickets, orders, lock)', ok, {'rows': rows, 'auth': a})
        reset = t.evaluate("(km3101Day(Date.now())+1)*86400000-3*3600000"); wreset = t.evaluate("(km3131Week(km3101Day(Date.now()))+7)*86400000-3*3600000")
        check('Yaklaşan: daily reset 00.00 TSİ and weekly Monday 00.00 with their real times', rows['dayreset']['g'] == 'soon' and rows['dayreset']['at'] == reset and rows['weekreset']['at'] == wreset, [rows['dayreset'], rows['weekreset'], reset, wreset])
        check('buttons at least 44 px, no horizontal overflow', all(r['bh'] >= 44 for r in rows.values() if r['btn']) and not u0['overflow'], u0['overflow'])
        # Git -> existing screens
        t.locator('[data-km205="xp_arena"] button').tap(); t.wait_for_timeout(400)
        S['goxp'] = t.evaluate("document.querySelector('#modalBody').innerText.slice(0,200)")
        check('Git (XP Arena) opens the existing XP Arena screen', 'XP ARENA' in S['goxp'].upper(), S['goxp'])
        cal(); t.locator('[data-km205="res_vault"] button').tap(); t.wait_for_timeout(400)
        check('Git (Hazine Mahzeni) opens its screen with the Gir button', t.locator('#km1101Enter').count() == 1, None)
        # real run 1: right spent -> 1/2
        t.locator('#km1101Enter').tap(); t.wait_for_function("km388Run?.def.kind==='resvault'&&km388Run.status==='active'&&state.enemies.length>0", timeout=20000); kill_loop()
        S['run1'] = finish(); u1 = cal()
        check('after a real Hazine Mahzeni win: row says Kalan hak 1/2', S['run1'] == 'won' and u1['rows']['res_vault']['g'] == 'active' and 'Kalan hak 1/2' in u1['rows']['res_vault']['text'], [S['run1'], u1['rows']['res_vault']])
        t.locator('[data-km205="res_vault"] button').tap(); t.wait_for_timeout(400); t.locator('#km1101Enter').tap()
        t.wait_for_function("km388Run?.def.kind==='resvault'&&km388Run.status==='active'&&state.enemies.length>0", timeout=20000); kill_loop(); S['run2'] = finish()
        u2 = S['ui2'] = cal()
        check('rights spent: Hazine Mahzeni moves to Bugün biten with the countdown to 00.00', u2['rows']['res_vault']['g'] == 'done' and u2['rows']['res_vault']['at'] == reset and u2['rows']['res_vault']['btn'] == 'İncele', u2['rows']['res_vault'])
        # real Kül Lordu win -> respawn countdown 60 min in Yaklaşan
        t.evaluate("closeModal()"); t.evaluate("(async()=>{await km388Start(KM3102_ELITE)})()")
        t.wait_for_function("km388Run?.def.kind==='elite'&&km388Run.status==='active'&&state.enemies.length>0", timeout=30000); kill_loop(); S['elite'] = finish()
        u3 = S['ui3'] = cal(); t.evaluate("document.querySelector('[data-group=soon]')?.scrollIntoView({block:'start'})"); t.screenshot(path=f'{out}/takvim-yaklasan.jpg', quality=70)
        cd = t.evaluate("km3102Access(KM3102_ELITE).cooldown")
        check('after a real Kül Lordu win: Yaklaşan with the real respawn countdown (~60 min)', S['elite'] == 'won' and u3['rows']['ash_elite']['g'] == 'soon' and 3500 <= cd <= 3600 and abs(u3['rows']['ash_elite']['at'] - t.evaluate("Date.now()") - cd * 1000) < 3000, [S['elite'], u3['rows']['ash_elite'], cd])
        # live: countdown reaches zero while the screen is open -> re-render from the authority
        shift(cd * 1000 + 1500); t.wait_for_timeout(2600); l4 = S['live4'] = live()
        check('live: respawn countdown hits zero on the open screen, Kül Lordu back in Aktif', l4['ash_elite']['g'] == 'active', l4['ash_elite'])
        # live: midnight passes -> rights back
        left = t.evaluate("(km3101Day(Date.now())+1)*86400000-3*3600000-Date.now()"); shift(left + 2000); t.wait_for_timeout(2600); l5 = S['live5'] = live()
        t.screenshot(path=f'{out}/takvim-gece-yarisi.jpg', quality=70)
        check('live: 00.00 TSİ passes on the open screen, Hazine Mahzeni Kalan hak 2/2 again', l5['res_vault']['g'] == 'active' and 'Kalan hak 2/2' in l5['res_vault']['text'], l5['res_vault'])
        # clock moved back
        shift(-3 * 86400000); u6 = S['ui6'] = cal()
        check('clock moved back: warning, rows marked, no Git buttons', u6['warn'] and all(u6['rows'][k]['g'] == 'clock' and u6['rows'][k]['btn'] is None for k in ['xp_arena', 'res_vault', 'hunt']), u6['rows'])
    check('no page errors', not R['errors'], R['errors'])
    br.close()
R['pass'] = sum(1 for _, ok in A if ok); R['total'] = len(A); R['results'] = [{'name': n, 'pass': ok} for n, ok in A]
json.dump(R, open(f'{out}/sonuc.json', 'w'), ensure_ascii=False, indent=1)
print('PASS' if R['pass'] == R['total'] else 'FAIL', R['pass'], '/', R['total'])
