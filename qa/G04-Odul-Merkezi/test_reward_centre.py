"""G04 Ödül merkezi in the real game (V20, baseline V19 for the RED).
Real taps: Etkinlik -> Ödüller -> HEPSİNİ AL. Progress through the game's own counter km3131Count (the same call that
kills, quest hand-ins and boss wins make). Time travel: QA day offset applied at page start (as 12.1/12.2).
RED TEAM: save denied (full rollback), double claim, clock moved back, expired never claimable, corrupt expired field,
week rollover, reload persistence. Synthetic profile (seed.json).
usage: test_reward_centre.py <html> <seed> <width> <out> [baseline]"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
baseline = len(sys.argv) > 5 and sys.argv[5] == 'baseline'
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'baseline': baseline, 'steps': {}, 'errors': []}; S = R['steps']; A = []
DAY = 86400000
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:900])
DENY = "(()=>{const s=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k===%s&&window.__denySave)throw new DOMException('QA write denied','QuotaExceededError');return s.call(this,k,v)}})()" % json.dumps(K)
SHIFT = "(()=>{try{const q=Number(localStorage.getItem('__qaNext')||0);if(q){localStorage.setItem('__qaShift',String(Number(localStorage.getItem('__qaShift')||0)+q));localStorage.removeItem('__qaNext')}}catch(e){}const n=Date.now.bind(Date);Date.now=()=>n()+Number(localStorage.getItem('__qaShift')||0)})()"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 915 if width == 412 else 568 if width == 320 else 800}, has_touch=True, is_mobile=True)
    # Start on the next Tuesday 10.00 TSİ: the three single-day steps then stay inside one Monday-based week.
    # Without this the run failed 15/18 on Sundays (the "next day" step crossed into a new week). Found 06.12.2026.
    import time, datetime
    _now = int(time.time() * 1000); _tday = (_now + 3 * 3600000) // DAY
    _dow = datetime.datetime.utcfromtimestamp(_tday * 86400).weekday()  # 0 = Monday
    _tue = _tday + ((1 - _dow) % 7 or 7)
    START = _tue * DAY - 3 * 3600000 + 10 * 3600000 - _now
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaShift','%d');sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save']), START))
    c.add_init_script(DENY); c.add_init_script(SHIFT)
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    def boot():
        t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    def reload():
        t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.wait_for_timeout(300)
    def away(ms):
        t.evaluate("ms=>localStorage.setItem('__qaNext',String(ms))", ms); reload(); settle()
    def settle():
        for _ in range(40):
            t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(150)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
            if not t.evaluate('km325RewardQueue.length'): break
    def tab():
        t.evaluate("closeModal()"); t.locator('#km3124EventBtn').tap(); t.wait_for_timeout(250)
        t.locator('[data-km3131tab="2"]').tap(); t.wait_for_timeout(250)
        return t.evaluate("""()=>{const b=document.querySelector('#modalBody'),all=document.querySelector('#km204All'),s=document.querySelector('.km3131screen');
          return {all:all?{text:all.innerText,dis:all.disabled,h:all.getBoundingClientRect().height}:null,
           sum:[...b.querySelectorAll('.km204sum span')].map(x=>x.innerText.replace(/\\n/g,' ')),
           exp:[...b.querySelectorAll('.km204exp')].map(a=>({text:a.innerText.replace(/\\n/g,' '),dis:a.querySelector('button').disabled})),
           body:b.innerText,overflow:!s||s.scrollWidth>s.clientWidth+1}}""")
    def led(): return t.evaluate("JSON.parse(JSON.stringify(km3131Ledger()))")
    def disk(): return t.evaluate("(()=>{const s=JSON.parse(localStorage.getItem(%s));return {coins:s.coins,mat:s.materials,fly:s.fly1010,ev:s.event131}})()" % json.dumps(K))
    def wallet(): return t.evaluate("({coins:state.coins,mat:state.materials,fly:km1010Count()})")
    def fill(): t.evaluate("()=>{for(const [k,n] of [['hunt',12],['quest',2],['boss',1]])for(let i=0;i<n;i++)km3131Count(state,k);if(!save(false,null,true))throw Error('save')}")
    t.goto('file://' + os.path.abspath(html)); boot()
    t.evaluate("()=>{km3156Suspend();state.level=35;state.xp=0;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    if baseline:
        fill(); u = S['ui'] = tab(); t.screenshot(path=f'{out}/odul-v19.jpg', quality=70)
        check('V19 RED: no claim-all, no expired list', u['all'] is None and not u['sum'] and 'Süresi geçen' not in u['body'], u)
        away(DAY); u2 = S['ui2'] = tab(); l2 = led()
        check('V19 RED: yesterday unclaimed rewards vanish without record', 'expired' not in l2 and 'Süresi geçti' not in u2['body'], {'led': l2})
    else:
        # Records already expired at boot belong to the seed's own day (its login was never claimed); the game is right to
        # list them on any later day. Keep them as the baseline, so the checks below see exactly what this run creates.
        E0 = sorted((x['id'], x['day']) for x in led()['expired']); S['expiredAtBoot'] = E0
        u0 = S['ui0'] = tab(); t.screenshot(path=f'{out}/odul-0.jpg', quality=70)
        check('summary: only login ready, button shows count', u0['all'] and u0['all']['text'] == 'HEPSİNİ AL (1)' and not u0['all']['dis'] and u0['sum'][0] == 'Hazır 1' and u0['all']['h'] >= 44, u0)
        check('no horizontal overflow', not u0['overflow'], u0)
        fill(); w0 = wallet(); u1 = S['ui1'] = tab()
        check('7 real rewards ready after daily progress', u1['all']['text'] == 'HEPSİNİ AL (7)', u1)
        t.evaluate("document.querySelector('.km204sum').scrollIntoView({block:'start'})"); t.screenshot(path=f'{out}/odul-hazir.jpg', quality=70)
        # RED: save denied -> nothing given, nothing marked
        t.evaluate("window.__denySave=true"); t.locator('#km204All').tap(); t.wait_for_timeout(300); t.evaluate("window.__denySave=false")
        S['denied'] = {'w': wallet(), 'led': led()}
        check('save denied: wallet, claims and login day rolled back', S['denied']['w'] == w0 and S['denied']['led']['claimed'] == [] and S['denied']['led']['loginDays'] == [], S['denied'])
        t.locator('#km204All').tap(); t.wait_for_timeout(400)
        w1 = S['w1'] = wallet(); l1 = S['l1'] = led(); dk = S['disk1'] = disk(); u2 = S['ui2'] = tab()
        check('claim all: +400 altın +40 ruh tozu (+1 Uçan Ayakkabı up to cap)', w1['coins'] - w0['coins'] == 400 and w1['mat'] - w0['mat'] == 40 and w1['fly'] - w0['fly'] == min(1, t.evaluate('KM1010.cap') - w0['fly']), [w0, w1])
        check('all 7 marked claimed, on disk too', sorted(l1['claimed']) == sorted(['hunt', 'quest', 'boss', 'login', 'd40', 'd80', 'd100']) and sorted(dk['ev']['claimed']) == sorted(l1['claimed']) and dk['coins'] == w1['coins'], dk)
        check('after claim: button disabled, Alındı 7', u2['all']['dis'] and u2['all']['text'] == 'HAZIR ÖDÜL YOK' and u2['sum'][1] == 'Alındı 7', u2)
        S['again'] = t.evaluate("km204ClaimAll()"); S['single'] = t.evaluate("km3131Claim('d100')")
        check('double claim refused (claim all and single)', S['again'] == {'ok': False, 'why': 'none'} and S['single'] is False and wallet() == w1, S)
        # day 2: progress one task, leave it and login unclaimed -> expire at day 3
        away(DAY); d2 = led()
        check('next day resets daily claims, keeps login day in week', d2['claimed'] == [] and len(d2['loginDays']) == 1 and sorted((x['id'], x['day']) for x in d2['expired']) == E0, d2)
        t.evaluate("()=>{for(let i=0;i<12;i++)km3131Count(state,'hunt');if(!save(false,null,true))throw Error('save')}")
        day2 = d2['day']; w2 = wallet()
        away(DAY); d3 = S['d3'] = led(); u3 = S['ui3'] = tab()
        t.evaluate("document.querySelector('.km204exp')?.scrollIntoView({block:'center'})"); t.screenshot(path=f'{out}/odul-suresi-gecti.jpg', quality=70)
        exp_ids = sorted((x['id'], x['day']) for x in d3['expired'])
        check('rollover records ready-but-unclaimed as expired (Günlük av, its 40 puan, Günlük giriş)', sorted(set(exp_ids) - set(E0)) == sorted([('hunt', day2), ('d40', day2), ('login', day2)]) and set(E0) <= set(exp_ids) and len(exp_ids) == len(E0) + 3, d3['expired'])
        check('expired cards shown, button disabled "Süresi geçti"', len(u3['exp']) == 3 + len(E0) and all(e['dis'] and 'Süresi geçti' in e['text'] for e in u3['exp']) and u3['sum'][2] == 'Süresi geçti %d' % (3 + len(E0)), u3)
        check('expired never claimable, wallet unchanged', t.evaluate("km3131Claim('hunt')") is False and wallet()['coins'] == w2['coins'] and led()['counts']['hunt'] == 0, wallet())
        # persists through a save and reload
        t.evaluate("()=>{if(!save(false,null,true))throw Error('save')}"); reload()
        S['disk3'] = disk()
        check('expired list persisted on disk and after reload', sorted((x['id'], x['day']) for x in S['disk3']['ev']['expired']) == exp_ids and sorted((x['id'], x['day']) for x in led()['expired']) == exp_ids, S['disk3']['ev'])
        # week rollover: weekly reward ready but unclaimed expires with w:1
        t.evaluate("()=>{const d=km3131Ledger();d.loginDays=[d.week,d.week+1,d.week+2].filter(x=>x<=d.day);d.weekPoints=240;state.event131=d;if(!save(false,null,true))throw Error('save')}")
        wk = led(); ready_w = [r for r in ['w3', 'w240'] if t.evaluate("id=>km3131Status(id,km3131Ledger())", r) == 'ready']
        away(7 * DAY); dw = S['dw'] = led()
        got_w = sorted(x['id'] for x in dw['expired'] if x['w'] == 1)
        check('week rollover: ready weekly rewards expire as week entries', ready_w and got_w == sorted(ready_w) and all(x['day'] == wk['week'] for x in dw['expired'] if x['w'] == 1), {'ready': ready_w, 'exp': dw['expired']})
        # corrupt field
        S['san'] = t.evaluate("km204ExpSan([{id:'fake',day:3},{id:'hunt',day:-1},{id:'d40',day:2.5},null,{id:'login',day:5},{id:'login',day:5},...Array.from({length:20},(_,i)=>({id:'d80',day:100+i}))])")
        check('corrupt expired field sanitized, capped at 12, no duplicates', len(S['san']) == 12 and all(x['id'] in ('login', 'd80') for x in S['san']) and S['san'][-1] == {'id': 'd80', 'day': 119, 'w': 0}, S['san'])
        # clock moved back
        t.evaluate("ms=>localStorage.setItem('__qaNext',String(ms))", -2 * DAY); reload()
        uc = S['uic'] = tab(); S['clock'] = t.evaluate("km204ClaimAll()")
        check('clock moved back: button "SAAT HATASI" disabled, claim refused', uc['all']['dis'] and uc['all']['text'] == 'SAAT HATASI' and S['clock']['why'] == 'clock', {'ui': uc['all'], 'r': S['clock']})
        S['rule'] = t.evaluate("({r:km3126Status(km3124Entries().find(e=>e.id==='rewards')),rd:km3124Entries().find(e=>e.id==='rewards').detail,c:km3126Status(km3124Entries().find(e=>e.id==='calendar'))})")
        check('menu entries no longer "Mekanik hazırlanıyor"', S['rule']['r'] == 'Açık · İncele' and S['rule']['c'] == 'Açık · İncele' and 'süresi geçti' in S['rule']['rd'], S['rule'])
    check('no page errors', not R['errors'], R['errors'])
    br.close()
R['pass'] = sum(1 for _, ok in A if ok); R['total'] = len(A); R['results'] = [{'name': n, 'pass': ok} for n, ok in A]
json.dump(R, open(f'{out}/sonuc.json', 'w'), ensure_ascii=False, indent=1)
print('PASS' if R['pass'] == R['total'] else 'FAIL', R['pass'], '/', R['total'])
