"""12.2 daily hunt orders in the real game (V13).
Real taps: Etkinlik -> Günlük -> av emri kartı (Haritada / Al). Kills go through the game's killEnemy
on live enemies of the zone, plus one natural auto-battle kill. Time travel as in 12.1 (QA offset).
RED TEAM: wrong zone does not count, save failure at claim (full rollback), double claim, reload,
device clock moved back (no counting, claim refused), next day resets, corrupt field, locked state.
Synthetic profile (seed.json). usage: test_daily_hunt.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
DAY = 86400000
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:900])
DENY = "(()=>{const s=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k===%s&&window.__denySave)throw new DOMException('QA write denied','QuotaExceededError');return s.call(this,k,v)}})()" % json.dumps(K)
SHIFT = "(()=>{try{const q=Number(localStorage.getItem('__qaNext')||0);if(q){localStorage.setItem('__qaShift',String(Number(localStorage.getItem('__qaShift')||0)+q));localStorage.removeItem('__qaNext')}}catch(e){}const n=Date.now.bind(Date);Date.now=()=>n()+Number(localStorage.getItem('__qaShift')||0)})()"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    c.add_init_script(DENY); c.add_init_script(SHIFT)
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    def boot():
        t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    def reload():
        t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.wait_for_timeout(300)
    def away(ms):
        t.evaluate("ms=>localStorage.setItem('__qaNext',String(ms))", ms); reload()
    def settle():
        for _ in range(40):
            t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(200)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
            if not t.evaluate('km325RewardQueue.length'): break
    def ui():
        t.evaluate("closeModal()"); t.locator('#km3124EventBtn').tap(); t.wait_for_timeout(300)
        return t.evaluate("""()=>({cards:[...document.querySelectorAll('.km122card')].map(a=>({text:a.innerText.replace(/\\n/g,' '),btn:a.querySelector('button')?.innerText,dis:a.querySelector('button')?.disabled,claim:a.querySelector('[data-km122claim]')?.dataset.km122claim??null,go:a.querySelector('[data-km122go]')?.dataset.km122go??null})),
          body:document.querySelector('#modalBody').innerText,
          overflow:(()=>{const s=document.querySelector('.km3131screen');return !s||s.scrollWidth>s.clientWidth+1})()})""")
    def led(): return t.evaluate("JSON.parse(JSON.stringify(km122Ledger()))")
    def stat(): return t.evaluate("({lv:state.level,xp:state.xp,coins:state.coins,mat:state.materials,h:JSON.parse(JSON.stringify(state.hunt122))})")
    def kill(tp): return t.evaluate("tp=>{const e=state.enemies.find(e=>!e.dead&&e.type===tp);if(!e)return false;killEnemy(e);return true}", tp)
    def go(z):
        t.evaluate("z=>{closeModal();const g=KM326_GATES[z][0];enterZone(z,g.ax,g.ay);state.paused=false;state.autoBattle=false}", z); t.wait_for_timeout(300)
    t.goto('file://' + os.path.abspath(html)); boot()
    # locked before the first main mission, pool follows real spawns (pure rule on copies)
    S['rules'] = t.evaluate("""(()=>{const w0={classId:state.classId,level:1,missionIndex:0,questRewards:[]};return {open0:km122Open(w0),pool0:km122Pool(w0).map(p=>p.t),pool16:km122Pool(state).map(p=>p.t),
       bad:km122San({day:5,lastAt:1,list:[{t:'boss',z:'arena',n:3}]}),neg:km122San({day:5,lastAt:1,list:[{t:'shade',z:'forest',n:-4,c:true}]})}})()""")
    r = S['rules']
    check('locked before mission 1; pool = real spawns', r['open0'] is False and r['pool0'] == ['shade'] and r['pool16'] == ['shade', 'sentinel', 'thorn', 'wisp'], r)
    check('corrupt field sanitized (story boss dropped, negative count, fake claim)', r['bad']['list'] == [] and r['neg']['list'][0]['n'] == 0 and r['neg']['list'][0]['c'] is False, r)
    t.evaluate("()=>{km3156Suspend();state.level=35;state.xp=0;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    d0 = S['day0'] = led(); day = d0['day']
    pool = ['shade', 'sentinel', 'thorn', 'wisp']
    check('3 orders, rotation by day, needs 6/8/10', [o['t'] for o in d0['list']] == [pool[(day + i) % 4] for i in range(3)] and [o['need'] for o in d0['list']] == [6, 8, 10], d0)
    u0 = S['ui0'] = ui(); t.evaluate("document.querySelector('.km122card')?.scrollIntoView({block:'start'})"); t.screenshot(path=f'{out}/emirler.jpg', quality=70)
    check('Etkinlik > Günlük shows 3 real orders with Avla, no "henüz uygulanmadı"', len(u0['cards']) == 3 and all(x['btn'] == 'Avla' and x['dis'] is False for x in u0['cards']) and '0/6 av' in u0['cards'][0]['text'] and 'henüz uygulanmadı' not in u0['body'], u0)
    check('no horizontal overflow', not u0['overflow'], u0)
    rule = S['rule'] = t.evaluate("(()=>{const r=km196Rule('daily');return {ready:r.ready,detail:r.detail}})()")
    check('menu rule daily is real', rule['ready'] is True and 'Av emirleri 0/3' in rule['detail'], rule)
    o0 = d0['list'][0]; tp = o0['t']
    # RED TEAM wrong zone: same creature type counted only in its zone
    other = 'ashpass' if o0['z'] != 'ashpass' else 'forest'
    t.evaluate("z=>{closeModal();const g=KM326_GATES[z][0];enterZone(z,g.ax,g.ay)}", other)
    t.evaluate("tp=>{km122Kill(tp)}", tp); S['wrong'] = led()['list'][0]['n']
    check('kill in another zone does not count', S['wrong'] == 0, S['wrong'])
    # real tap: Avla on order 1, then the quest button stops it (manual mode, no hunt left)
    ui(); t.locator('[data-km122hunt="1"]').tap(); t.wait_for_timeout(400)
    S['start1'] = t.evaluate("({go:km122Go,status:$('questStatus').textContent,btn:$('trackBtn').textContent,modal:!$('modal').classList.contains('hidden')})")
    check('Avla closes the screen, HUD shows the order', S['start1']['go'] == 1 and 'AV EMR' in S['start1']['status'] and 'DURDUR' in S['start1']['btn'] and not S['start1']['modal'], S['start1'])
    t.locator('#trackBtn').tap(); t.wait_for_timeout(400)
    S['stop1'] = t.evaluate("({go:km122Go,manual:km3156Manual(),route:state.mapRoute})")
    check('quest button stops the hunt', S['stop1']['go'] is None and S['stop1']['manual'] is True and not (S['stop1']['route'] or {}).get('id') == 'km122Hunt', S['stop1'])
    # real tap: Avla on order 0 from another zone -> walks there, auto battle fills the order, stops by itself
    ui(); t.locator('[data-km122hunt="0"]').tap(); t.wait_for_timeout(300)
    try:
        t.wait_for_function("state.zone===%s" % json.dumps(o0['z']), timeout=90000); walked = True
    except Exception: walked = False
    t.wait_for_timeout(7500); t.screenshot(path=f'{out}/av-suruyor.jpg', quality=70)
    S['hud'] = t.evaluate("$('questStatus').textContent")
    try:
        t.wait_for_function("km122Ledger().list[0].n>=km122Ledger().list[0].need&&km122Go===null", timeout=180000); done = True
    except Exception: done = False
    S['full'] = led()['list'][0]; S['afterGo'] = t.evaluate("km122Go")
    check('hero walked to the order zone by itself', walked, S['hud'])
    check('natural auto battle filled the order and the hunt stopped', done and S['full']['n'] == o0['need'] and S['full']['c'] is False and S['afterGo'] is None, (S['full'], S['afterGo']))
    t.evaluate("z=>{state.zone=z}", o0['z']); t.evaluate("tp=>{km122Kill(tp)}", tp)
    check('no count past need', led()['list'][0]['n'] == o0['need'])
    t.evaluate("()=>{km3156Suspend(false)}")
    t.evaluate("save(false,null,true)")
    u1 = S['ui1'] = ui(); t.evaluate("document.querySelector('.km122card')?.scrollIntoView({block:'start'})"); t.screenshot(path=f'{out}/hazir.jpg', quality=70)
    check('card ready: Al enabled', u1['cards'][0]['btn'] == 'Al' and u1['cards'][0]['dis'] is False and u1['cards'][0]['claim'] == '0', u1['cards'][0])
    exp = S['expect'] = t.evaluate("km122Reward(km122Ledger().list[0],0)")
    check('reward formula', exp == {'gold': {'shade': 6, 'sentinel': 10, 'thorn': 8, 'wisp': 9}[tp] * 12, 'dust': 2, 'xp': 35 * 95 * 10 // 100 + {'shade': 15, 'sentinel': 24, 'thorn': 20, 'wisp': 22}[tp] * 6}, exp)
    s1 = stat(); xp_total = lambda s: sum(l * 95 for l in range(1, s['lv'])) + s['xp']
    t.evaluate("window.__denySave=true"); t.locator('[data-km122claim="0"]').tap(); t.wait_for_timeout(300); t.evaluate("window.__denySave=false")
    s2 = S['denied'] = stat()
    check('save failure: gold, dust, XP, order all rolled back', (s2['coins'], s2['mat'], s2['lv'], s2['xp']) == (s1['coins'], s1['mat'], s1['lv'], s1['xp']) and led()['list'][0]['c'] is False, (s1, s2))
    t.locator('[data-km122claim="0"]').tap(); t.wait_for_timeout(400); s3 = S['claimed'] = stat()
    t.evaluate("document.querySelector('.km122card')?.scrollIntoView({block:'start'})"); t.screenshot(path=f'{out}/alindi.jpg', quality=70)
    check('claim pays exactly once', s3['coins'] - s1['coins'] == exp['gold'] and s3['mat'] - s1['mat'] == exp['dust'] and xp_total(s3) - xp_total(s1) == exp['xp'] and led()['list'][0]['c'] is True, (exp, s1, s3))
    second = S['second'] = t.evaluate("km122Claim(0)")
    u2 = ui(); check('second claim refused, card says Alındı', second == {'ok': False, 'why': 'locked'} and u2['cards'][0]['btn'] == 'Alındı' and u2['cards'][0]['dis'] is True, (second, u2['cards'][0]))
    reload(); s4 = S['reload'] = stat()
    check('reload: claim kept, no new payout', s4['coins'] == s3['coins'] and s4['h']['list'][0]['c'] is True and t.evaluate("km122Claim(0).ok") is False, s4)
    # RED TEAM clock moved back 2 days: no counting, no claim
    t.evaluate("closeModal()"); away(-2 * DAY)
    o1 = led()['list'][1]
    S['back'] = t.evaluate("o=>{const before=JSON.parse(JSON.stringify(state.hunt122));state.zone=o.z;km122Kill(o.t);return {blocked:km122Blocked(),same:JSON.stringify(before)===JSON.stringify(state.hunt122)}}", o1)
    check('clock back: blocked, kill not counted', S['back']['blocked'] and S['back']['same'], S['back'])
    t.evaluate("o=>{state.hunt122.list[1].n=o.need}", o1)
    S['backClaim'] = t.evaluate("km122Claim(1)")
    check('clock back: claim refused', S['backClaim'] == {'ok': False, 'why': 'clock'}, S['backClaim'])
    t.evaluate("o=>{state.hunt122.list[1].n=0}", o1)
    # next real day: new orders, rotation shifted, counts reset
    t.evaluate("closeModal()"); away(3 * DAY)
    d5 = S['next'] = led()
    check('next day: new rotated orders, reset', d5['day'] == day + 1 and [o['t'] for o in d5['list']] == [pool[(day + 1 + i) % 4] for i in range(3)] and all(o['n'] == 0 and not o['c'] for o in d5['list']), d5)
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
