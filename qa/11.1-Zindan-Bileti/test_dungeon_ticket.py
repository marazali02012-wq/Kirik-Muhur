"""11.1 jade fragment -> Sınav Mührü -> extra XP dungeon entry, in the real game (V15).
Real taps: Füzyon -> Zindan bileti -> ÜRET / HEPSİNİ ÜRET; ZİNDAN -> XP Zindanı -> SINAV MÜHRÜYLE GİR.
Drops through the game's killEnemy (Math.random pinned for that one kill), offline source through the
real claim. RED TEAM: save failure at craft and at offline claim (rollback), cancelled entry gives the
ticket back, ticket only after rights are used, 2/day cap, forced entry refused, clock moved back,
reload, next day. Synthetic profile (seed.json). usage: test_dungeon_ticket.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
DAY = 86400000
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:800])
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
    def reload(): t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.wait_for_timeout(300)
    def away(ms): t.evaluate("ms=>localStorage.setItem('__qaNext',String(ms))", ms); reload()
    J = lambda: t.evaluate("km1103San(state.jade110)")
    t.goto('file://' + os.path.abspath(html)); boot()
    S['closed'] = t.evaluate("km1103Open({classId:'x',level:3,missionIndex:2,questRewards:[]})")
    check('closed before the XP dungeon opens', S['closed'] is False)
    t.evaluate("()=>{km3156Suspend();state.level=35;state.xp=0;state.coins=1000;state.materials=100;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    for _ in range(40):
        t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(200)
        if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
        if not t.evaluate('km325RewardQueue.length'): break
    # drops through the real kill path
    t.evaluate("()=>{closeModal();const g=KM326_GATES.forest[0];enterZone('forest',g.ax,g.ay)}")
    kill = "r=>{const R=Math.random;Math.random=()=>r;try{const e=state.enemies.find(e=>!e.dead&&!KM326_CREATURES[e.type].story);killEnemy(e);}finally{Math.random=R}}"
    t.evaluate(kill, 0.05); a = J()['frag']; t.evaluate(kill, 0.5); b = J()['frag']
    S['drops'] = [a, b]; check('normal kill drops a fragment at 10%, not above', a == 1 and b == 1, S['drops'])
    # offline source: 125 claimed minutes = 2 fragments, rolled back with the XP on a failed save
    t.evaluate("()=>{state.off121={at:Date.now(),min:125}}")
    t.evaluate("window.__denySave=true"); r1 = t.evaluate("km121Claim()"); t.evaluate("window.__denySave=false")
    S['offDeny'] = [r1, J()['frag']]; check('offline claim save failure: fragments rolled back', r1['ok'] is False and J()['frag'] == 1, S['offDeny'])
    r2 = t.evaluate("km121Claim()"); S['off'] = [r2, J()['frag']]
    check('offline claim: 1 fragment per full hour', r2['ok'] and J()['frag'] == 3, S['off'])
    # craft through Füzyon -> Zindan bileti (real taps)
    t.evaluate("()=>{const j=km1103San(state.jade110);j.frag=21;state.jade110=j;save(false,null,true)}")
    t.evaluate("km3162UI()"); t.wait_for_timeout(300); t.locator('#km1103Fuse').tap(); t.wait_for_timeout(300)
    t.screenshot(path=f'{out}/bilet-uret.jpg', quality=70)
    scr = S['craft0'] = t.evaluate("({have:$('km1103Have').innerText,make:$('km1103Make').innerText,dis:$('km1103Make').disabled,all:$('km1103MakeAll').innerText,ov:(()=>{const s=document.querySelector('.km1103screen');return s.scrollWidth>s.clientWidth+1})()})")
    check('craft screen opened from fusion, ÜRET and HEPSİNİ ÜRET (2)', '0 Sınav Mührü' in scr['have'] and scr['make'] == 'ÜRET' and not scr['dis'] and '(2)' in scr['all'] and not scr['ov'], scr)
    c0 = t.evaluate("state.coins"); t.evaluate("window.__denySave=true"); t.locator('#km1103Make').tap(); t.wait_for_timeout(250); t.evaluate("window.__denySave=false")
    S['craftDeny'] = [J(), t.evaluate("state.coins"), t.evaluate("document.querySelector('.km1103done')?.innerText||''")]
    check('craft save failure: fragments, ticket, gold unchanged', S['craftDeny'][0]['frag'] == 21 and S['craftDeny'][0]['tick'] == 0 and S['craftDeny'][1] == c0 and 'geri' in S['craftDeny'][2], S['craftDeny'])
    t.locator('#km1103MakeAll').tap(); t.wait_for_timeout(250); j1 = J()
    t.screenshot(path=f'{out}/bilet-uretildi.jpg', quality=70)
    check('HEPSİNİ ÜRET: 20 fragments + 400 gold -> 2 tickets', j1['frag'] == 1 and j1['tick'] == 2 and t.evaluate("state.coins") == c0 - 400, (j1, c0))
    st = t.evaluate("({m:$('km1103Make').innerText,md:$('km1103Make').disabled,ad:$('km1103MakeAll').disabled})")
    check('1 fragment left: both buttons closed, says not enough', st['md'] and st['ad'] and 'yetersiz' in st['m'], st)
    t.evaluate("()=>{const j=km1103San(state.jade110);j.frag=10;state.jade110=j;save(false,null,true);km1103UI('fusion')}"); t.wait_for_timeout(200)
    t.locator('#km1103Make').tap(); t.wait_for_timeout(250); j2 = J()
    check('ÜRET: exactly 1 ticket from 10 fragments', j2['frag'] == 0 and j2['tick'] == 3 and t.evaluate("state.coins") == c0 - 600, j2)
    t.evaluate("()=>{const j=km1103San(state.jade110);j.tick=2;j.frag=11;state.jade110=j;save(false,null,true)}")
    # XP dungeon: ticket only after the daily rights are used
    def open_xpd():
        t.evaluate("closeModal()"); t.locator('#km3106DungeonBtn').tap(); t.wait_for_timeout(300)
        t.locator('[data-km3124-id="xpdungeon"]:visible').tap(); t.wait_for_timeout(300)
        return t.evaluate("({box:document.querySelector('.km1103box')?.innerText.replace(/\\n/g,' '),btn:$('km1103Enter')?.innerText,dis:$('km1103Enter')?.disabled,enter:$('km3132Enter')?.disabled,left:km3102Access(KM3132_XPD).remaining})")
    x0 = S['xpd0'] = open_xpd(); t.screenshot(path=f'{out}/zindan-hak-var.jpg', quality=70)
    check('rights left: ticket entry disabled, says use rights first', x0['dis'] is True and 'günlük hakları' in x0['btn'] and x0['left'] == 2 and 'Sınav Mührü: 2' in x0['box'], x0)
    for _ in range(2):
        t.evaluate("(async()=>{await km388Start(KM3132_XPD);km388Exit(true)})()"); t.wait_for_timeout(900)
    x1 = S['xpd1'] = open_xpd(); t.screenshot(path=f'{out}/zindan-biletle.jpg', quality=70)
    check('rights used: normal entry closed, ticket entry open', x1['left'] == 0 and x1['enter'] is True and x1['dis'] is False and x1['btn'] == 'SINAV MÜHRÜYLE GİR', x1)
    # RED TEAM: entry checkpoint fails -> ticket given back
    t.evaluate("()=>{window.__ck=km390Checkpoint;km390Checkpoint=async()=>false}")
    S['cancel'] = t.evaluate("(async()=>{const ok=await km1103Enter();return {ok,run:!!km388Run,j:km1103San(state.jade110),used:km3101San(state.bossLife).xp_dungeon.used}})()")
    t.evaluate("()=>{km390Checkpoint=window.__ck}")
    check('cancelled entry: ticket and daily count restored', S['cancel']['ok'] is False and not S['cancel']['run'] and S['cancel']['j']['tick'] == 2 and S['cancel']['j']['used'] == 0, S['cancel'])
    x1 = open_xpd()
    xp0 = t.evaluate("({lv:state.level,xp:state.xp})")
    t.locator('#km1103Enter').tap()
    t.wait_for_function("km388Run?.def.kind==='xpdungeon'&&km388Run.status==='active'&&state.enemies.length>0", timeout=20000)
    S['inRun'] = t.evaluate("({j:km1103San(km388Run.snapshot.jade110),used:km3101San(km388Run.snapshot.bossLife).xp_dungeon.used})")
    check('ticket entry: 1 ticket spent, daily right count untouched', S['inRun']['j']['tick'] == 1 and S['inRun']['j']['used'] == 1 and S['inRun']['used'] == 2, S['inRun'])
    t.evaluate("()=>{window.__qaKill=setInterval(()=>{if(!km388Run||km388Run.status!=='active')return clearInterval(window.__qaKill);for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);state.autoBattle=true;state.paused=false;state.player.hp=state.player.maxHp},150)}")
    t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=60000); t.wait_for_timeout(700)
    S['won'] = t.evaluate("({st:km388Run.status,xp:km388Run.reward?.xp})"); t.screenshot(path=f'{out}/bilet-zafer.jpg', quality=70)
    check('ticket run is a real XP dungeon win with XP', S['won']['st'] == 'won' and S['won']['xp'] > 0, S['won'])
    t.locator('#km3132Exit').tap(); t.wait_for_timeout(500)
    t.evaluate("(async()=>{await km1103Enter();km388Exit(true)})()"); t.wait_for_timeout(900)
    t.evaluate("()=>{const j=km1103San(state.jade110);j.tick=5;state.jade110=j;save(false,null,true)}")
    x2 = S['xpd2'] = open_xpd()
    forced = S['forced'] = t.evaluate("(async()=>{const ok=await km1103Enter();return {ok,run:!!km388Run}})()")
    check('2 ticket entries per day: third disabled and forced entry refused', x2['dis'] is True and 'doldu' in x2['btn'] and forced == {'ok': False, 'run': False} and J()['used'] == 2, (x2, forced))
    snap = J(); reload(); after = J(); S['reload'] = [snap, after]
    check('reload keeps fragments, tickets, daily use', snap == after, S['reload'])
    # RED TEAM clock back 2 days: no drop, no craft, no entry
    t.evaluate("closeModal()"); away(-2 * DAY)
    t.evaluate("()=>{const g=KM326_GATES.forest[0];enterZone('forest',g.ax,g.ay)}"); f0 = J()['frag']; t.evaluate(kill, 0.01)
    S['back'] = {'frag': [f0, J()['frag']], 'craft': t.evaluate("(()=>{const j=km1103San(state.jade110);j.frag=30;state.jade110=j;return km1103Craft(1)})()"), 'can': t.evaluate("km1103Can(KM3132_XPD)")}
    check('clock back: no drop, craft refused, no ticket entry', S['back']['frag'][0] == S['back']['frag'][1] and S['back']['craft'] == {'ok': False, 'why': 'clock'} and S['back']['can'] is False, S['back'])
    t.evaluate("closeModal()"); away(3 * DAY)
    S['next'] = J(); check('next day: ticket use resets, tickets kept', S['next']['used'] == 0 and S['next']['tick'] == 5, S['next'])
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
