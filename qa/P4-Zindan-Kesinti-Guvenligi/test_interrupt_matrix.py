"""P4 son madde: zindanda kopma / ölüm / çıkış / yeniden giriş — tüm içeriklerde aynı P0 güvenlik standardı (V24).
Eight contents: XP Arenası, XP Zindanı, Hazine Mahzeni, Demir Mahzen, Mühür Denemesi, Kül Lordu, Kadim Kolos, Kule katı.
For each, four scenarios through the game's own entry (km388Start, the call every menu button makes):
 B  page closed right after entry, before any hit      -> exact pre-entry right/ticket back (once per content per day)
 A  page closed after the fight started (real hit)     -> right/ticket spent, no reward, back in the pre-entry world
 C  hero killed by the boss (game's own death path)    -> lost, right/ticket spent, no reward, hero alive in the world
 D  ANA DÜNYAYA DÖN / İÇERİK MENÜSÜNE DÖN mid-fight   -> right/ticket spent, no reward; entry allowed again if rights left
Second B on the same day for the same content -> no second refund. Win paths are covered by each content's own test.
Time moved to 10.00 TSİ (next day) at start; +1 day between the day-1 (B, A) and day-2 (C, D) pairs.
usage: test_interrupt_matrix.py <html> <seed> <width> <out>"""
import json, os, sys, time
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:900])
DAY = 86400000; now = int(time.time() * 1000); tday = (now + 3 * 3600000) // DAY
START = (tday + 1) * DAY - 3 * 3600000 + 10 * 3600000 - now
# The test clock is kept on the Python side and handed to every new document by an init script (the last one added wins).
# It used to live in localStorage['__qaShift']; on some about:blank -> file:// reloads that write was lost and the clock fell
# back 2 days (seen: __qaShift 286938836 -> 114138836), which the game rightly treats as a clock rollback and closes entry.
SHIFT = "(()=>{const n=Date.now.bind(Date);Date.now=()=>n()+Number(window.__qaS||0)})()"
DEFS = [('xp_arena', 'KM3132_XPA'), ('xp_dungeon', 'KM3132_XPD'), ('res_vault', 'KM1101_RES'), ('iron_vault', 'KM3167_GEAR'),
        ('seal_trial', 'KM388_DUNGEON'), ('ash_elite', 'KM3102_ELITE'), ('world_colossus', 'KM3104_WORLD'), ('tower', 'km3105Next()')]
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 915 if width == 412 else 568 if width == 320 else 800}, has_touch=True, is_mobile=True)
    # seed the save once per browser context (marker in localStorage)
    c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    CLK = [START]; c.add_init_script("window.__qaS=%d" % START)
    c.add_init_script(SHIFT)
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    def boot():
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'"); t.wait_for_timeout(300)
    def reload(): t.goto('about:blank'); boot(); settle()
    def settle():
        for _ in range(40):
            t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(120)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
            if not t.evaluate('km325RewardQueue.length'): break
        t.evaluate("closeModal()")
    def shift(ms):
        CLK[0] += ms; c.add_init_script("window.__qaS=%d" % CLK[0]); t.evaluate("v=>{window.__qaS=v}", CLK[0])
    def w(expr):
        return t.evaluate("""e=>{const d=eval(e);const a=km3102Access(d),r=km3101San(state.bossLife)[d.id]||{},x=km3103Wallet(state);
          return {id:d.id,c:state.coins,m:state.materials,xp:state.xp,lv:state.level,inv:state.inv.length,mail:km200Mail(state).length,left:a.remaining,used:r.used||0,wins:r.wins||0,
           tickets:x.tickets,cd:a.cooldown,allowed:a.allowed,locked:a.locked,zone:state.zone,mode:state.mode,run:!!km388Run,hp:state.player.hp,next:km3105Next()?.id||null,mi:state.missionIndex,qr:state.questRewards.length,qa:JSON.stringify([state.questPhase,state.missionKills,state.quest]),rb:a.rollback,tk:a.ticketOK,xb:km3132IsXP(d)?km3132Blocked(state):null,now:Date.now(),qs:window.__qaS,sd:localStorage.getItem('__qaSeeded')}}""", expr)
    def enter(expr):
        ok = t.evaluate("e=>(async()=>!!(await km388Start(eval(e))))()", expr)
        if not ok:
            R.setdefault('refused', []).append(t.evaluate("e=>({id:eval(e).id,reward:km325RewardOpen,queue:km325RewardQueue.length,mode:state.mode,hp:state.player.hp,ent:km390Entering,susp:km395Suspended()})", expr))
            print('REFUSED', json.dumps(R['refused'][-1], ensure_ascii=False)); return False
        t.wait_for_function("km388Run?.status==='active'&&state.enemies.length>0", timeout=30000); return True
    def hit():
        # one real point of damage on the boss; the game's own frame loop (km1104Mark) must then record fought=1.
        # A late popup (level reward / notice) can pause the frame loop, so unpause and close it until the mark is there.
        for _ in range(60):
            t.evaluate("()=>{if(km325RewardOpen&&$('km325RewardOk'))$('km325RewardOk').click();state.paused=false;const e=state.enemies.find(x=>!x.dead);if(e&&e.hp>=e.maxHp)e.hp=Math.max(1,e.hp-1)}")
            if t.evaluate("!!(km388Run&&km388Run.km1104===true)"): return
            t.wait_for_timeout(250)
        raise RuntimeError('fight mark never set: ' + t.evaluate("JSON.stringify({run:km388Run&&{s:km388Run.status,id:km388Run.def.id,m:km388Run.km1104},paused:state.paused,mode:state.mode,reward:km325RewardOpen,e:state.enemies.map(e=>[e.hp,e.maxHp,e.dead])})"))
    def same_reward(a, b): return all(a[k] == b[k] for k in ['c', 'm', 'xp', 'lv', 'inv', 'mail', 'wins', 'mi', 'qr', 'qa'])
    boot()
    t.evaluate("()=>{km3156Suspend();state.level=70;state.xp=0;state.missionIndex=Math.max(state.missionIndex,46);for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    t.evaluate("(async()=>await km390Checkpoint())()"); t.wait_for_timeout(300)  # durable (local + IndexedDB) before the reload
    # reload once so the baseline is the state the game itself normalises on boot (state.quest follows missionIndex 46 there)
    reload()
    for key, ex in DEFS:
        ex_ = ex if key != 'tower' else "KM3105_TOWER.find(d=>d.id===%s)" % json.dumps(t.evaluate("km3105Next().id"))
        s = S[key] = {}
        b0 = s['b0'] = w(ex_)
        if b0['locked'] or not b0['allowed']:
            check(key + ': content open for the test', False, b0); continue
        # B: closed before any hit -> refund
        s['enterB'] = enter(ex_); reload(); bB = s['bB'] = w(ex_)
        check(key + ' B: page closed before the first hit -> right/ticket refunded, nothing paid, pre-entry world',
              s['enterB'] and bB['left'] == b0['left'] and bB['tickets'] == b0['tickets'] and same_reward(b0, bB) and not bB['run'] and bB['mode'] == 'game' and bB['zone'] == b0['zone'], [b0, bB])
        # A: closed after the fight started -> spent, no reward
        s['enterA'] = enter(ex_); hit(); reload(); bA = s['bA'] = w(ex_)
        spentA = (bA['left'] == b0['left'] - 1) if b0['left'] is not None else True
        tickA = bA['tickets'] == b0['tickets'] - (2 if key == 'seal_trial' else 0)
        check(key + ' A: page closed after the fight started -> right/ticket spent, no reward, pre-entry world, no respawn timer',
              s['enterA'] and spentA and tickA and same_reward(b0, bA) and not bA['run'] and bA['zone'] == b0['zone'] and bA['cd'] == 0, [b0, bA])
        # second B on the same day -> no second refund
        if key in ('res_vault', 'xp_arena'):
            s['enterB2'] = enter(ex_); reload(); bB2 = s['bB2'] = w(ex_)
            check(key + ' B again same day: no second refund (one per content per day)', s['enterB2'] and bB2['left'] == bA['left'] - 1 and same_reward(b0, bB2), [bA, bB2])
        shift(DAY); t.wait_for_timeout(300); settle(); c0 = s['c0'] = w(ex_)
        # C: killed by the boss. The death comes from the boss's own hit (game code: p.hp->0 -> km388Finish('lost')); the boss is
        # made unkillable for this scenario only, because a level-70 hero at 1 HP otherwise kills low bosses first
        # (seen: Mühür Denemesi and Kule ended 'won', not 'lost').
        s['enterC'] = enter(ex_)
        if not s['enterC']:
            check(key + ' C: entry on day 2', False, c0); continue
        t.evaluate("()=>{state.player.hp=1;for(const e of state.enemies){e.attack=99999;e.maxHp=e.hp=1e12}state.autoBattle=true;state.paused=false}")
        try: t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=120000)
        except Exception:
            print('C-TIMEOUT', key, t.evaluate("JSON.stringify({run:km388Run&&{s:km388Run.status,id:km388Run.def.id},mode:state.mode,hp:state.player.hp,e:state.enemies.map(e=>[e.hp,e.dead,e.attack]),auto:state.autoBattle,paused:state.paused})")); raise
        t.wait_for_timeout(1200)
        s['statusC'] = t.evaluate("km388Run.status"); t.evaluate("km388Panel()"); t.wait_for_timeout(300)
        t.locator('#km388Exit, #km3132Exit').first.tap(); t.wait_for_timeout(800); settle(); bC = s['bC'] = w(ex_)
        spentC = (bC['left'] == c0['left'] - 1) if c0['left'] is not None else True
        check(key + ' C: killed by the boss -> lost, right/ticket spent, no reward, hero alive in the world, no respawn timer',
              s['enterC'] and s['statusC'] == 'lost' and spentC and bC['tickets'] == c0['tickets'] - (2 if key == 'seal_trial' else 0) and same_reward(c0, bC) and not bC['run'] and bC['hp'] > 0 and bC['zone'] == c0['zone'] and bC['cd'] == 0 and bC['next'] == c0['next'], [c0, bC])
        # D: exit button mid-fight
        s['enterD'] = enter(ex_); hit(); t.evaluate("km388Panel()"); t.wait_for_timeout(300)
        s['panelD'] = t.evaluate("document.querySelector('#modalBody').innerText.slice(0,160)")
        t.locator('#km388Exit, #km3132Exit').first.tap(); t.wait_for_timeout(800); settle(); bD = s['bD'] = w(ex_)
        spentD = (bD['left'] == bC['left'] - 1) if bC['left'] is not None else True
        again = bD['allowed'] == ((bD['left'] is None or bD['left'] > 0) and (key != 'seal_trial' or bD['tickets'] >= 2))
        check(key + ' D: exit mid-fight -> right/ticket spent, no reward, world back; entry open again only if rights remain',
              s['enterD'] and spentD and same_reward(bC, bD) and not bD['run'] and bD['zone'] == c0['zone'] and again, [bC, bD, s['panelD']])
        shift(DAY); t.wait_for_timeout(300)
    t.screenshot(path=f'{out}/son.jpg', quality=70)
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
