"""11.1 XP dungeon difficulties in the real game (V9).
Real taps: Zindan menu -> XP Zindanı -> difficulty -> MÜCADELEYE GİR; waves are finished by the real
game tick (enemy HP lowered to 1 each wave, the hero's own attacks kill). RED TEAM: locked choice,
save failure at victory (bonus and flag must roll back), shared daily right, reload persistence.
Synthetic profile (seed.json); no player save. usage: test_xp_difficulty.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:700])
DENY = "(()=>{const s=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k===%s&&window.__denySave)throw new DOMException('QA write denied','QuotaExceededError');return s.call(this,k,v)}})()" % json.dumps(K)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    c.add_init_script(DENY)
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    boot = lambda: t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.goto('file://' + os.path.abspath(html)); boot()
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    t.evaluate("()=>{km3156Suspend();state.level=35;state.xp=0;state.coins=1000;state.materials=100;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    for _ in range(40):   # pay the synthetic Sv jump's level rewards through the game itself
        t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(200)
        if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
        if not t.evaluate('km325RewardQueue.length'): break
    S['table'] = t.evaluate("km213Resource('gold').source+' | '+km213Resource('dust').source")
    check('material table names dungeon first win', S['table'].count('Zindan ilk zaferi') == 2, S['table'])
    def open_detail():
        t.evaluate("closeModal()"); t.locator('#km3106DungeonBtn').tap(); t.wait_for_timeout(300)
        t.locator('[data-km3124-id="xpdungeon"]:visible').tap(); t.wait_for_timeout(300)
    def detail():
        return t.evaluate("""({buttons:[...document.querySelectorAll('[data-km3132-diff]')].map(b=>({i:+b.dataset.km3132Diff,on:b.getAttribute('aria-checked'),dis:b.disabled,t:b.innerText.replace(/\\n/g,' ')})),
          facts:document.querySelector('.km3126facts')?.innerText,enter:document.querySelector('#km3132Enter')?.disabled,note:document.querySelector('.km3126note')?.innerText,
          overflow:(()=>{const s=document.querySelector('.km3126screen');return s.scrollWidth>s.clientWidth+1})()})""")
    open_detail(); d0 = S['detail0'] = detail()
    t.screenshot(path=f'{out}/zorluk-secim.jpg', quality=70)
    check('4 difficulties; Sv35 opens Normal+Zor only', [b['dis'] for b in d0['buttons']] == [False, False, True, True] and 'Sv 80' in d0['buttons'][2]['t'] and 'Sv 150' in d0['buttons'][3]['t'], d0)
    check('shared daily right is stated', 'aynı günlük hakkı' in d0['note'], d0)
    t.locator('[data-km3132-diff="2"]').tap(force=True); t.wait_for_timeout(200)
    check('locked Kâbus cannot be chosen', t.evaluate('km3132Diff') == 0)
    t.locator('[data-km3132-diff="1"]').tap(); t.wait_for_timeout(250); d1 = S['detail1'] = detail()
    t.screenshot(path=f'{out}/zor-secili.jpg', quality=70)
    want = t.evaluate("Math.floor(Math.floor(35*95*.8)*1.25)")
    check('Zor selected, prize x1.25 and first-win line shown', d1['buttons'][1]['on'] == 'true' and f'{want} XP' in d1['facts'] and 'İlk zafer' in d1['facts'] and '+400 altın' in d1['facts'], (want, d1))
    check('no horizontal overflow', not d0['overflow'] and not d1['overflow'], d1)
    def run(deny=False):
        t.locator('#km3132Enter').tap()
        t.wait_for_function("km388Run?.def.kind==='xpdungeon'&&km388Run.status==='active'&&state.enemies.length>0", timeout=20000)
        info = t.evaluate("({diff:km388Run.diff,hp:state.enemies.map(e=>e.maxHp),atk:state.enemies.map(e=>e.attack),lv:km388Run.startLevel})")
        if deny: t.evaluate("window.__denySave=true")
        t.evaluate("()=>{window.__qaKill=setInterval(()=>{if(!km388Run||km388Run.status!=='active')return clearInterval(window.__qaKill);for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);state.autoBattle=true;state.paused=false;state.player.hp=state.player.maxHp},150)}")
        t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=60000); t.wait_for_timeout(700)
        res = t.evaluate("({status:km388Run.status,reward:km388Run.reward,coins:km388Run.snapshot.coins,mat:km388Run.snapshot.materials,first:km3132FirstDone(1,km388Run.snapshot),left:km3102Access(KM3132_XPD,km388Run.snapshot).remaining,text:document.querySelector('#modalBody section')?.innerText||''})")
        t.evaluate("window.__denySave=false")
        return info, res
    base = t.evaluate("({c:state.coins,m:state.materials,xp:state.xp,lv:state.level,left:km3102Access(KM3132_XPD).remaining})")
    info1, r1 = run(deny=True); S['run1'] = {'info': info1, 'res': r1, 'base': base}
    hp_want = t.evaluate("(()=>[Math.round((55+19+35*13)*1.6),Math.round((55+19+35*13)*1.6)])()")
    check('run fixed at Zor; wave-1 enemies HP x1.6', info1['diff'] == 1 and info1['hp'] == hp_want, (info1, hp_want))
    check('save failure at victory: no XP, no bonus, no first flag', r1['status'] == 'won' and r1['reward'].get('failed') and r1['coins'] == base['c'] and r1['mat'] == base['m'] and not r1['first'], (base, r1))
    t.locator('#km3132Exit').tap(); t.wait_for_timeout(500); open_detail()
    check('first-win still pending after rollback', 'İlk zafer' in detail()['facts'])
    t.locator('[data-km3132-diff="1"]').tap(); t.wait_for_timeout(200)
    info2, r2 = run(); S['run2'] = {'info': info2, 'res': r2}
    t.screenshot(path=f'{out}/zor-zafer.jpg', quality=70)
    check('Zor win: XP x1.25 and one-time 400 gold + 30 dust', r2['reward']['xp'] == want and r2['reward']['first'] == {'gold': 400, 'dust': 30} and r2['coins'] == base['c'] + 400 and r2['mat'] == base['m'] + 30 and r2['first'], (want, r2))
    check('result screen names difficulty and bonus', 'Zor' in r2['text'] and 'İlk Zor zaferi' in r2['text'], r2['text'])
    check('two entries used from one shared right', r2['left'] == 0, r2)
    import re as _re
    # game prints h:mm:ss, and mm:ss in the last hour before 00.00 (km3102Time); the check used to fail every day 23:00-24:00
    check('reset countdown reads h:mm:ss (mm:ss in the last hour)', bool(_re.search(r'\b(\d{1,2}:[0-5]\d:[0-5]\d|[0-5]?\d:[0-5]\d)\b', r2['text'])) and not _re.search(r'\b\d{3,}:\d\d\b', r2['text']), r2['text'])
    t.locator('#km3132Exit').tap(); t.wait_for_timeout(500); open_detail(); d3 = S['detail3'] = detail()
    check('no third entry on any difficulty', d3['enter'] is True, d3)
    check('Zor no longer offers the first win', 'İlk zafer' not in (d3['facts'] or '') and 'XP ×1,25' in d3['buttons'][1]['t'], d3)
    # RED TEAM: locked difficulty forced in memory still starts as Normal; a forced 3rd entry is refused
    S['forced'] = t.evaluate("(async()=>{km3132Diff=3;const ok=await km388Start(KM3132_XPD);return {ok:!!ok,run:!!km388Run}})()")
    check('forced entry without right is refused', not S['forced']['ok'] and not S['forced']['run'], S['forced'])
    snap = t.evaluate("({c:state.coins,m:state.materials,first:km3132FirstDone(1),lv:state.level,xp:state.xp})")
    t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    after = t.evaluate("({c:state.coins,m:state.materials,first:km3132FirstDone(1),lv:state.level,xp:state.xp})")
    S['reload'] = {'before': snap, 'after': after}
    check('persist after reload (first flag, wallet, XP)', snap == after and after['first'], S['reload'])
    # locked-choice fallback needs a fresh right: next local day through the same ledger rule
    S['fallback'] = t.evaluate("""(async()=>{const l=km3101San(state.bossLife),r=l[KM3132_XPD.id];if(r){r.day=0;r.used=0;state.bossLife=l;}state.xp132=null;save(false,null,true);km3132Diff=3;const ok=await km388Start(KM3132_XPD);const d=km388Run?.diff;if(km388Run)km388Exit(true);return {ok:!!ok,diff:d}})()""")
    check('locked choice falls back to Normal', S['fallback']['ok'] and S['fallback']['diff'] == 0, S['fallback'])
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
