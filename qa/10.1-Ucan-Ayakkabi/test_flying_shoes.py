"""10.1 Uçan Ayakkabı in the real game (V11).
Real taps: quest tracker GÖREVE BAŞLA -> Etkinlik > Ödüller > Günlük giriş "Al" (real source) ->
quest tracker UÇAN AYAKKABI. RED TEAM: save failure at the source and at use (full rollback), no shoes,
paused/menu, dead, inside an XP dungeon run, locked target zone, already next to the target, sanitizer
of a corrupted count, reload persistence, free auto-route unchanged.
Synthetic profile (seed.json, Sv raised to 40); no player save. usage: test_flying_shoes.py <html> <seed> <width> <out>"""
import json, os, sys, math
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
    def boot():
        t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    def reload():
        t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.wait_for_timeout(400)
    def settle():
        calm = 0
        for _ in range(80):
            t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(250)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); calm = 0; continue
            calm = calm + 1 if not t.evaluate('km325RewardQueue.length') else 0
            if calm >= 3: break
        t.evaluate("closeModal()")
    def st(): return t.evaluate("({z:state.zone,x:Math.round(state.player.x),y:Math.round(state.player.y),n:state.fly1010,q:state.questPhase,auto:state.autoPath,t:questTarget(),why:km1010Why(),btn:(()=>{const b=$('km1010Fly');return {hidden:b.hidden,dis:b.getAttribute('aria-disabled'),txt:b.innerText.replace(/\\n/g,' ')}})()})")
    def fly():   # the real button; returns the toast text
        # force: Playwright treats aria-disabled as not enabled; a real finger still taps it and gets the reason toast
        t.locator('#km1010Fly').tap(force=True); t.wait_for_timeout(120); return t.evaluate("$('toast').textContent")
    def far(zone):   # put the hero on a free spot far from the target inside a zone (test setup only)
        return t.evaluate("""z=>{const tg=questTarget();for(const [x,y] of [[120,860],[1300,860],[120,140],[1300,140],[700,880],[700,120]]){if(!blocked(z,x,y)&&(z!==tg.zone||Math.hypot(x-tg.x,y-tg.y)>500)){if(z!==state.zone)enterZone(z,x,y);else{state.player.x=x;state.player.y=y;}state.autoPath=false;moveTarget=null;path=[];save(false,null,true);return {z,x,y}}}return null}""", zone)
    t.goto('file://' + os.path.abspath(html)); boot()
    t.evaluate("()=>{km3156Suspend();state.level=40;state.xp=0;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    s0 = S['ready'] = st()
    check('button hidden before the quest starts', s0['btn']['hidden'] and s0['q'] == 'ready', s0)
    t.locator('#trackBtn').tap()
    # Sv40 would finish the village hunt in about a second: stop auto-battle and step away so the route stays open (setup only)
    t.evaluate("()=>{state.autoPath=false;state.autoBattle=false;state.manual156=true;moveTarget=null;path=[]}")
    tz0 = t.evaluate("questTarget().zone"); other = 'forest' if tz0 != 'forest' else 'village'
    S['far0'] = far(other); t.wait_for_timeout(300); settle()
    s1 = S['started'] = st()
    check('route active: button shows ×0 and is disabled', not s1['btn']['hidden'] and '×0' in s1['btn']['txt'] and s1['btn']['dis'] == 'true', s1)
    toast = fly(); s1b = st(); 
    check('no shoes: refused with source hint, nothing moves', 'Günlük giriş' in toast and (s1b['z'], s1b['x'], s1b['y']) == (s1['z'], s1['x'], s1['y']), (toast, s1b))
    # real source: daily login reward; first with a failing save
    def rewards():
        t.evaluate("closeModal()"); t.locator('#km3124EventBtn').tap(); t.wait_for_timeout(300)
        t.locator('[data-km3131tab="2"]').tap(); t.wait_for_timeout(300)
        card = t.locator('.km3131card', has=t.locator('[data-km3131claim="login"]'))
        return card.inner_text().replace('\n', ' ')
    S['card'] = rewards(); t.screenshot(path=f'{out}/kaynak-giris-odulu.jpg', quality=70)
    check('login reward card names Uçan Ayakkabı', '1 Uçan Ayakkabı' in S['card'], S['card'])
    c0 = t.evaluate("({c:state.coins,m:state.materials,n:state.fly1010})")
    t.evaluate("window.__denySave=true"); t.locator('[data-km3131claim="login"]').tap(); t.wait_for_timeout(300); t.evaluate("window.__denySave=false")
    c1 = t.evaluate("({c:state.coins,m:state.materials,n:state.fly1010,claimed:km3131Ledger().claimed.includes('login')})")
    check('source save failure: no shoes, no gold, not claimed', c1['n'] == c0['n'] == 0 and c1['c'] == c0['c'] and not c1['claimed'], (c0, c1))
    rewards(); t.locator('[data-km3131claim="login"]').tap(); t.wait_for_timeout(400)
    c2 = S['claimed'] = t.evaluate("({c:state.coins,n:state.fly1010,claimed:km3131Ledger().claimed.includes('login')})")
    check('login reward gives exactly 1 shoe (+30 gold)', c2['n'] == 1 and c2['c'] == c0['c'] + 30 and c2['claimed'], (c0, c2))
    t.evaluate("closeModal()"); t.wait_for_timeout(200)
    # menu/pause refusal
    t.evaluate("()=>{state.paused=true}"); r = t.evaluate("km1010Fly()"); t.evaluate("()=>{state.paused=false}"); t.wait_for_timeout(800)  # the 0.7 s HUD sync picks up the resume
    check('paused/menu: refused, shoe kept', r is False and t.evaluate("state.fly1010") == 1)
    # cross-zone use: hero in another unlocked zone, target in the quest zone
    tz = s1['t']['zone']
    S['far'] = far(other); s2 = st()
    t.screenshot(path=f'{out}/once-{other}.jpg', quality=70)
    check('setup: hero in another zone, button enabled ×1', s2['z'] == other and s2['btn']['dis'] == 'false' and '×1' in s2['btn']['txt'], s2)
    # RED: save failure at use -> pair and position roll back
    t.evaluate("window.__denySave=true"); toast = fly(); t.evaluate("window.__denySave=false"); s3 = st()
    check('use save failure: shoe, zone and position rolled back', s3['n'] == 1 and (s3['z'], s3['x'], s3['y']) == (s2['z'], s2['x'], s2['y']) and 'geri alındı' in toast, (s2, s3, toast))
    toast = fly(); s4 = S['used'] = st()
    t.screenshot(path=f'{out}/isinlandi.jpg', quality=70)
    d = math.hypot(s4['x'] - s4['t']['x'], s4['y'] - s4['t']['y']) if s4['t'] else 9999
    check('teleported into the target zone next to the target, 1 used', s4['z'] == tz and d < 230 and s4['n'] == 0 and 'ışınlandın' in toast, (d, s4, toast))
    check('quest phase kept, free auto-route on', s4['q'] == s1['q'] and s4['auto'] is True, s4)
    check('landing spot is walkable', not t.evaluate("blocked(state.zone,state.player.x,state.player.y)"))
    reload(); s5 = S['reload'] = st()
    check('reload: zone and count persist (no refund, no double use)', s5['z'] == tz and s5['n'] == 0, s5)
    # near-target refusal, dead refusal, locked zone, dungeon run (test grants 3 pairs directly; source already proven)
    t.evaluate("()=>{state.fly1010=3;const tg=questTarget();if(tg&&tg.zone===state.zone){const sp=km1010Spot(tg.zone,tg);state.player.x=sp.x;state.player.y=sp.y;}syncUI()}")
    s6 = st()
    check('already next to target: refused', s6['why'] == 'Zaten hedefin yanındasın' and t.evaluate("km1010Fly()") is False and t.evaluate("state.fly1010") == 3, s6)
    far(other)
    S['dead'] = t.evaluate("(()=>{const hp=state.player.hp;state.player.hp=0;const w=km1010Why(),r=km1010Fly();state.player.hp=hp;return {w,r,n:state.fly1010}})()")
    check('dead: refused', S['dead']['w'] == 'Önce diril' and S['dead']['r'] is False and S['dead']['n'] == 3, S['dead'])
    S['locked'] = t.evaluate("(()=>{const q=questTarget;questTarget=()=>({zone:'mistvale',x:700,y:500});const w=km1010Why(),r=km1010Fly();questTarget=q;return {w,r,n:state.fly1010,z:state.zone,unl:km326Unlocked('mistvale')}})()")
    check('locked target zone: refused', S['locked']['unl'] is False and 'kilitli' in S['locked']['w'] and S['locked']['r'] is False and S['locked']['n'] == 3 and S['locked']['z'] == other, S['locked'])
    S['dungeon'] = t.evaluate("""(async()=>{const l=km3101San(state.bossLife),r=l[KM3132_XPD.id];if(r){r.day=0;r.used=0;state.bossLife=l;}const ok=await km388Start(KM3132_XPD);const hidden=$('km1010Fly').hidden,w=km1010Why(),res=km1010Fly(),n=km388Run?.snapshot?.fly1010;if(km388Run)km388Exit(true);return {ok:!!ok,hidden,w,res,n}})()""")
    check('inside XP dungeon: hidden and refused, nothing consumed', S['dungeon']['ok'] and S['dungeon']['hidden'] and 'Zindan' in S['dungeon']['w'] and S['dungeon']['res'] is False and S['dungeon']['n'] == 3, S['dungeon'])
    settle()
    # corrupted counts: the same sanitizer restore() uses (a hand-edited save races the game's IndexedDB mirror, see RAPOR)
    S['sanitised'] = t.evaluate("[km1010San(500),km1010San(-3),km1010San('5'),km1010San(2.5),km1010San(null),km1010San(7)]")
    check('sanitizer: 500->99, -3/"5"/2.5/null->0, 7->7', S['sanitised'] == [99, 0, 0, 0, 0, 7], S['sanitised'])
    check('restore() reads fly1010 through the sanitizer', t.evaluate("restore.toString().includes('state.fly1010=km1010San(old.fly1010)')"))
    S['overflow'] = t.evaluate("(()=>{const q=$('questPanel').getBoundingClientRect(),b=$('km1010Fly').getBoundingClientRect();return {q:[q.left,q.right],b:[b.left,b.right],hidden:$('km1010Fly').hidden}})()")
    t.screenshot(path=f'{out}/hud.jpg', quality=70)
    o = S['overflow']
    check('button stays inside the quest panel', o['hidden'] or (o['b'][0] >= o['q'][0] - 1 and o['b'][1] <= o['q'][1] + 1), o)
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
