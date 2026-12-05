"""12.1 offline training in the real game (V10).
Time travel: Date.now is shifted by a QA offset kept in localStorage (not the game key), so a real
reload sees real boot accrual. Real taps: Etkinlik -> Günlük -> Çevrim dışı eğitim -> EĞİTİMİ TOPLA.
RED TEAM: online time does not accrue, 20 h cap, device clock moved back (no accrual, claim refused),
save failure at claim (full rollback), no double claim after reload, old save without the field gets
no retroactive grant, below Sv 10 nothing accrues.
Synthetic profile (seed.json); no player save. usage: test_offline_training.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
MIN = 60000
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:700])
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
    def shift(ms): t.evaluate("ms=>localStorage.setItem('__qaShift',String(Number(localStorage.getItem('__qaShift')||0)+ms))", ms)
    def away(ms):   # the clock moves while the game is closed: the old page's pagehide save still sees the old time
        t.evaluate("ms=>localStorage.setItem('__qaNext',String(ms))", ms); reload()
    def reload():
        t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.wait_for_timeout(300)
    def settle():
        for _ in range(40):
            t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(200)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
            if not t.evaluate('km325RewardQueue.length'): break
    def ui():
        t.evaluate("closeModal()"); t.locator('#km3124EventBtn').tap(); t.wait_for_timeout(300)
        item = t.locator('[data-km3124-id="offline"]:visible')
        st = t.locator('.km121card').inner_text().replace('\n', ' ')
        item.tap(); t.wait_for_timeout(300)
        return t.evaluate("""s=>({item:s,pending:document.querySelector('#km121Pending')?.innerText,gain:document.querySelector('#km121Gain')?.innerText,
          hero:document.querySelector('.km121screen .km3126arenaHero em')?.innerText,claim:document.querySelector('#km121Claim')?.disabled,
          done:document.querySelector('.km121done')?.innerText||'',facts:document.querySelector('.km121screen .km3126facts')?.innerText,
          overflow:(()=>{const s=document.querySelector('.km121screen');return !s||s.scrollWidth>s.clientWidth+1})()})""", st)
    def stat(): return t.evaluate("({lv:state.level,xp:state.xp,off:{...state.off121},rate:km121Rate(state)})")
    t.goto('file://' + os.path.abspath(html)); boot()
    # below Sv 10 nothing accrues (pure rule on a copy, same function the game uses)
    S['low'] = t.evaluate("(()=>{const w={level:5,off121:{at:Date.now()-3*3600000,min:0}};return km121Accrue(w)})()")
    check('below Sv 10 no accrual', S['low'] == 0, S['low'])
    t.evaluate("()=>{km3156Suspend();state.level=35;state.xp=0;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    u0 = S['ui0'] = ui(); t.screenshot(path=f'{out}/bos.jpg', quality=70)
    check('Etkinlik > Günlük card is real (0:00/20:00, rule text)', '0:00 / 20:00' in u0['item'] and 'en çok 20 saat' in u0['item'] and 'henüz kapalı' not in t.evaluate("document.body.innerText"), u0)
    check('empty: 0:00 / 20:00, claim disabled', u0['pending'].startswith('0:00') and '20:00' in u0['pending'] and u0['claim'] is True, u0)
    check('no horizontal overflow', not u0['overflow'], u0)
    # online time: a 3-minute heartbeat gap is play time, not offline
    shift(3 * MIN); t.evaluate("km121Tick()"); S['online'] = stat()
    check('online 3 min does not accrue', S['online']['off']['min'] == 0, S['online'])
    # offline 2 h: close, wait, open
    t.evaluate("closeModal();save(false,null,true)"); away(120 * MIN)
    s1 = S['after2h'] = stat(); toast = t.evaluate("document.querySelector('#toast')?.innerText||''")
    check('2 h closed accrues 120 min at boot', s1['off']['min'] == 120, s1)
    u1 = S['ui1'] = ui(); t.screenshot(path=f'{out}/iki-saat.jpg', quality=70)
    want = s1['rate'] * 120
    check('screen shows 2:00 and exact XP', u1['pending'].startswith('2:00') and f'{want} XP' in u1['gain'] and u1['claim'] is False, (want, u1))
    check('rate = floor(Sv*95/800)', s1['rate'] == max(1, 35 * 95 // 800), s1)
    # RED TEAM: save failure at claim rolls back everything
    t.evaluate("window.__denySave=true"); t.locator('#km121Claim').tap(); t.wait_for_timeout(300)
    t.evaluate("window.__denySave=false"); s2 = S['denied'] = stat(); d2 = t.evaluate("document.querySelector('.km121done')?.innerText||''")
    check('save failure: XP/level unchanged, 120 min kept', s2['lv'] == s1['lv'] and s2['xp'] == s1['xp'] and s2['off']['min'] == 120 and 'geri alındı' in d2, (s1, s2, d2))
    xp_total = lambda s: sum(l * 95 for l in range(1, s['lv'])) + s['xp']
    t.locator('#km121Claim').tap(); t.wait_for_timeout(400); s3 = S['claimed'] = stat()
    t.screenshot(path=f'{out}/toplandi.jpg', quality=70)
    d3 = t.evaluate("document.querySelector('.km121done')?.innerText||''")
    check('claim grants exactly rate*min XP and clears time', xp_total(s3) - xp_total(s1) == want and s3['off']['min'] == 0 and f'+{want} XP' in d3, (want, s1, s3, d3))
    check('second tap has nothing to claim', t.evaluate("document.querySelector('#km121Claim').disabled") is True)
    reload(); s4 = S['reload'] = stat()
    check('reload: XP kept, no second claim', xp_total(s4) == xp_total(s3) and s4['off']['min'] == 0, (s3, s4))
    # cap: 30 h closed -> 20 h
    away(30 * 60 * MIN); s5 = S['cap'] = stat()
    check('30 h closed is capped at 20 h', s5['off']['min'] == 1200, s5)
    # RED TEAM: device clock moved back 10 h
    anchor = s5['off']['at']
    away(-10 * 60 * MIN); s6 = S['clockBack'] = stat(); now6 = t.evaluate("Date.now()")
    u6 = S['ui6'] = ui(); t.screenshot(path=f'{out}/saat-geri.jpg', quality=70)
    forced = S['forcedClaim'] = t.evaluate("km121Claim()")
    check('clock back: no accrual, anchor kept in the future', s6['off']['min'] == 1200 and s6['off']['at'] >= anchor and s6['off']['at'] > now6, (anchor, now6, s6))
    check('clock back: claim disabled and refused', u6['claim'] is True and 'saat' in u6['hero'].lower() and forced == {'ok': False, 'why': 'clock'}, (u6, forced))
    t.evaluate("closeModal()"); away(10 * 60 * MIN + 20 * MIN); s7 = S['clockFwd'] = stat()
    check('clock restored: anchor resumes, cap still 20 h', s7['off']['min'] == 1200 and s7['off']['at'] > anchor, s7)
    xp7 = xp_total(s7); u7 = ui(); t.locator('#km121Claim').tap(); t.wait_for_timeout(400); s8 = stat()
    check('capped claim grants rate*1200', xp_total(s8) - xp7 == s7['rate'] * 1200 and s8['off']['min'] == 0, (s7, s8))
    # old save without off121: no retroactive grant
    t.evaluate("closeModal()")
    t.evaluate("k=>{save(false,null,true);const v=JSON.parse(localStorage.getItem(k));delete v.off121;const j=JSON.stringify(v);localStorage.setItem(k,j);}", K)
    t.evaluate("()=>new Promise(r=>{const q=indexedDB.open('kirikMuhurKayit');q.onsuccess=()=>{const db=q.result;const names=[...db.objectStoreNames];if(!names.length){db.close();return r()}const tx=db.transaction(names,'readwrite');for(const n of names)tx.objectStore(n).clear();tx.oncomplete=()=>{db.close();r()};tx.onerror=()=>{db.close();r()}};q.onerror=()=>r()})")
    # the old version closed with this save: no later write from this page (pagehide save and IDB mirror are blocked)
    t.evaluate("()=>{window.__denySave=true;window.km328Mirror=()=>{};window.save=()=>null}")
    away(5 * 60 * MIN); s9 = S['oldSave'] = stat()
    check('old save without field: no retroactive grant', s9['off']['min'] == 0 and s9['lv'] == s8['lv'], s9)
    # heartbeat gap (background/stalled timers) of 6 min accrues, like a closed app
    shift(6 * MIN); t.evaluate("km121Tick()"); s10 = S['background'] = stat()
    check('6 min heartbeat gap accrues 6 min', s10['off']['min'] == 6, s10)
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
