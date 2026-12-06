"""P0 V25: XP Arenası / XP Zindanı — aktif savaşta sayfa kapanınca kaldığın yerden devam. Gerçek oyun girişi (km388Start),
otomatik savaş ve oyunun kendi kayıt/açılış yolu. Sayfa kapanışı = about:blank'e gidip aynı dosyayı yeniden açmak.
 R1 Zindan: dalga 2'de kapat -> açılışta teklif; hak aynı (yeni hak yok); DEVAM -> aynı dalga, kayıttaki süre/can/düşman canı;
    kazan -> ödül tam bir kez (oyunun formülü); yeniden aç -> teklif yok, XP aynı.
 R2 Devamdan sonra yeniden kapat -> yine devam (aynı koşu), kazan -> tek ödül.
 R3 Arena: kapat, MÜCADELEYİ BIRAK -> hak harcanmış, XP yok; yeniden aç -> teklif yok.
 R4 Ölüm: boss öldürür, çıkış yapılmadan sayfa kapanır -> teklif yok (yenilgi kaydı yazıldı), XP yok, hak harcanmış.
 R5 Ertesi gün: kapat, gün değişsin -> teklif yok, yeni günün hakkı tam.
 R6 Kurcalama: kayıttaki düşman canı 1e9 -> maks. cana kırpılır; dalga 9 -> kayıt reddedilir, teklif yok.
 R7 İçerik ekranında 'KALDIĞIN YERDEN DEVAM ET' düğmesi gerçek, 44 px; teklif penceresi görseli.
usage: test_resume.py <html> <seed> <width> <out>"""
import json, os, sys, time
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:1200])
DAY = 86400000; now = int(time.time() * 1000); tday = (now + 3 * 3600000) // DAY
START = (tday + 1) * DAY - 3 * 3600000 + 10 * 3600000 - now
SHIFT = "(()=>{const n=Date.now.bind(Date);Date.now=()=>n()+Number(window.__qaS||0)})()"
H = {320: 568, 360: 800, 393: 852, 412: 915}[width]
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': H}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    CLK = [START]; c.add_init_script("window.__qaS=%d" % START); c.add_init_script(SHIFT)
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    def shift(ms):
        CLK[0] += ms; c.add_init_script("window.__qaS=%d" % CLK[0]); t.evaluate("v=>{window.__qaS=v}", CLK[0])
    def boot():
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'"); t.wait_for_timeout(300)
    def settle(keep_offer=False):
        for _ in range(40):
            t.evaluate("()=>{if(!$('km1105Go'))state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(120)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
            if not t.evaluate('km325RewardQueue.length'): break
        if not keep_offer: t.evaluate("()=>{if(!$('km1105Go'))closeModal()}")
    def reload(): t.goto('about:blank'); boot(); settle(True)
    def offer(timeout=12000):
        try: t.wait_for_selector('#km1105Go', timeout=timeout); return True
        except Exception: return False
    def saved_live(): return t.evaluate("k=>{const v=JSON.parse(localStorage.getItem(k)||'null');return v&&{di:v.dungeonInterrupted,e:v.entry1104,r:v.resume1105}}", K)
    def w(d):
        return t.evaluate("""e=>{const d=eval(e),a=km3102Access(d),r=km3101San(state.bossLife)[d.id]||{};return {xp:state.xp,lv:state.level,c:state.coins,m:state.materials,
          used:r.used||0,wins:r.wins||0,left:a.remaining,allowed:a.allowed,run:!!km388Run,pend:state.resume1105?state.resume1105.id:null,mode:state.mode}}""", d)
    def enter(d):
        ok = t.evaluate("e=>(async()=>!!(await km388Start(eval(e))))()", d)
        if ok: t.wait_for_function("km388Run?.status==='active'&&state.enemies.length>0", timeout=30000)
        return ok
    def hit():
        for _ in range(60):
            t.evaluate("()=>{state.paused=false;const e=state.enemies.find(x=>!x.dead);if(e&&e.hp>=e.maxHp)e.hp=Math.max(1,e.hp-1)}")
            if t.evaluate("!!(km388Run&&km388Run.km1104===true)"): return True
            t.wait_for_timeout(250)
        return False
    def kill_wave():  # bring live enemies to 1 HP; the game's own auto battle lands the killing blows
        w0 = t.evaluate("km388Run&&km388Run.status==='active'?km388Run.wave:'end'")
        if w0 == 'end': return 'end'
        for _ in range(120):
            st = t.evaluate("()=>{if(!km388Run||km388Run.status!=='active')return 'end';state.paused=false;state.autoBattle=true;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return km388Run.wave}")
            if st == 'end' or st != w0: return st
            t.wait_for_timeout(250)
        return None
    def win():
        # V30a XP dungeon is time-based (up to 999 waves), not the old three-wave fight.
        # Controlled terminal fixture: after actual kills, shorten only the remaining
        # time; the game's own tick must settle the XP. No direct finish/reward call.
        timed = t.evaluate("km388Run?.def.kind==='xpdungeon'&&KM1106.maxWave>8")
        for _ in range(2 if timed else 8):
            st = kill_wave()
            if st == 'end': break
        if timed:
            t.evaluate("()=>{if(km388Run?.status==='active'){state.player.hp=state.player.maxHp;state.autoBattle=false;state.paused=false;km388Run.left=Math.min(km388Run.left,1.2)}}")
        t.wait_for_function("!km388Run||km388Run.status!=='active'", timeout=30000); t.wait_for_timeout(1500)
        st = t.evaluate("km388Run?.status||null"); rw = t.evaluate("km388Run?.reward?JSON.parse(JSON.stringify(km388Run.reward)):null")
        expected = t.evaluate("""()=>{const r=km388Run;if(!r)return null;if(r.def.kind!=='xpdungeon')return km3132DiffPrize(r.def,r.startLevel,km3132DiffOf(r));let kills=0;for(let w=1;w<r.wave;w++)kills+=km1106Count(w);kills+=state.enemies.filter(e=>e.dead&&String(e.id).startsWith('km3132-'+r.wave+'-')).length;return kills*km1106PerKill(r.def,r.startLevel,km3132DiffOf(r));}""")
        t.evaluate("km388Panel()"); t.wait_for_timeout(300)
        try: t.locator('#km388Exit, #km3132Exit').first.tap(timeout=8000)
        except Exception:
            t.screenshot(path=f'{out}/cikis-hata.jpg', quality=70)
            print('EXIT-DEBUG', st, json.dumps(t.evaluate("({run:km388Run&&{s:km388Run.status,d:km388Run.deathShowing},modal:!$('modal').classList.contains('hidden'),body:(($('modalBody')||{}).innerText||'').slice(0,300),ids:[...document.querySelectorAll('#km388Exit,#km3132Exit')].map(x=>[x.id,x.getBoundingClientRect().height,getComputedStyle(x).display])})"), ensure_ascii=False)); raise
        t.wait_for_timeout(800); settle()
        return st, rw, expected
    def after_resume():
        return t.evaluate("""()=>(async()=>{const ok=await km1105Go();return {ok,wave:km388Run?.wave,left:km388Run?.left,diff:km388Run?.diff,hp:Math.round(state.player.hp),
          en:state.enemies.map(e=>({hp:Math.round(e.hp),max:e.maxHp,dead:!!e.dead})),status:km388Run?.status}})()""")
    boot()
    t.evaluate("()=>{km3156Suspend();state.level=70;state.xp=0;state.missionIndex=Math.max(state.missionIndex,46);for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    # wait for the game's own durable checkpoint (local copy + IndexedDB) before the page goes away
    check('kurulum kaydı kalıcı (km390Checkpoint)', t.evaluate("(async()=>await km390Checkpoint())()"), None); t.wait_for_timeout(300)
    reload(); settle()
    check('kurulum yeniden açılışta korunuyor (Sv 70)', t.evaluate("state.level") == 70, t.evaluate("state.level"))
    XPD, XPA = 'KM3132_XPD', 'KM3132_XPA'
    prize = t.evaluate("km3132DiffPrize(KM3132_XPD,state.level,0)")
    # ---- R1 dungeon: close at wave 2, resume, win once
    s = S['R1'] = {}; b0 = s['b0'] = w(XPD)
    s['enter'] = enter(XPD); s['hit'] = hit(); s['w2'] = kill_wave(); t.wait_for_timeout(2600)
    s['disk'] = saved_live()
    # the page also writes a newer point while it is being closed (pagehide), so the reference is what the boot loaded
    reload(); s['offer'] = offer(); t.screenshot(path=f'{out}/teklif.jpg', quality=70)
    live = s['live'] = t.evaluate("state.resume1105&&state.resume1105.live")
    s['offerBtn'] = t.evaluate("(()=>{const b=$('km1105Go'),r=b&&b.getBoundingClientRect();return r?{h:Math.round(r.height),w:Math.round(r.width),inView:r.bottom<=innerHeight&&r.right<=innerWidth}:null})()")
    s['text'] = t.evaluate("($('modalBody')||{}).innerText||''")
    s['bOffer'] = w(XPD)
    check('R1 kayıtta devam noktası var (dalga ≥2, sayfa açıkken yazılmış)', live and live['wave'] >= 2 and s['disk']['di'] is True and (s['disk']['e'] or {}).get('live', {}).get('wave', 0) >= 2, [s['disk'], live])
    check('R1 açılışta teklif; hak aynı (yeni hak yok), XP yok', s['offer'] and s['bOffer']['used'] == b0['used'] + 1 and s['bOffer']['xp'] == b0['xp'] and s['bOffer']['pend'] == 'xp_dungeon', [b0, s['bOffer']])
    check('R1 teklif düğmesi ≥44 px ve ekranda', s['offerBtn'] and s['offerBtn']['h'] >= 44 and s['offerBtn']['inView'], s['offerBtn'])
    r = s['resume'] = after_resume(); s['bRes'] = w(XPD)
    check('R1 DEVAM: aynı dalga, kayıttaki süre/can/düşman canı, yeni hak yok', live and r['ok'] and r['wave'] == live['wave'] and abs(r['left'] - live['left']) < 0.01 and r['hp'] == live['hp']
          and [e['hp'] for e in r['en']] == [e['hp'] for e in live['en']] and s['bRes']['used'] == b0['used'] + 1 and s['bRes']['pend'] is None, [live, r, s['bRes']])
    st, rw, expected = win(); s['won'] = st; s['reward'] = rw; s['expectedXP']=expected; b1 = s['b1'] = w(XPD)
    check('R1 zafer: ödül tam bir kez (oyun formülü)', st == 'won' and rw and rw.get('xp') == expected and expected>0 and (b1['lv'],b1['xp'])>(b0['lv'],b0['xp']) and b1['wins'] == b0['wins'] + 1 and b1['used'] == b0['used'] + 1, [expected, rw, b0, b1])
    reload(); s['offerAgain'] = offer(4000); b2 = s['b2'] = w(XPD)
    check('R1 yeniden açılış: teklif yok, XP/seviye aynı (çift ödül yok)', not s['offerAgain'] and b2['xp'] == b1['xp'] and b2['lv'] == b1['lv'] and b2['wins'] == b1['wins'] and b2['pend'] is None, [b1, b2])
    # ---- R2 dungeon second right: resume, close again, resume again, win once
    s = S['R2'] = {}; c0 = s['c0'] = w(XPD)
    s['enter'] = enter(XPD); hit(); t.wait_for_timeout(2600); reload(); s['offer1'] = offer(); s['r1'] = after_resume()
    # keep this run going (a level-70 hero would otherwise finish all waves here): hero idles, enemies keep hitting
    t.evaluate("()=>{state.autoBattle=false;state.paused=false}"); t.wait_for_timeout(2600)
    s['mid'] = t.evaluate("km388Run&&{s:km388Run.status,w:km388Run.wave,left:km388Run.left,hp:state.player.hp}")
    reload(); s['offer2'] = offer(); s['live2'] = t.evaluate("state.resume1105&&state.resume1105.live"); r2 = s['resume2'] = after_resume()
    st, rw, expected = win(); s['reward']=rw; s['expectedXP']=expected; c1 = s['c1'] = w(XPD)
    check('R2 iki kez kapanış/devam: aynı koşu sürer, tek hak, tek ödül', s['offer1'] and s['offer2'] and r2['ok'] and r2['wave'] == (s['live2'] or {}).get('wave') and s['mid'] and s['mid']['s'] == 'active' and abs(r2['left'] - s['live2']['left']) < 0.01 and st == 'won' and rw and rw.get('xp') == expected and expected>0 and (c1['lv'],c1['xp'])>(c0['lv'],c0['xp'])
          and c1['used'] == c0['used'] + 1 and c1['wins'] == c0['wins'] + 1, [c0, c1, rw, r2])
    # ---- R3 arena: drop
    s = S['R3'] = {}; a0 = s['a0'] = w(XPA)
    s['enter'] = enter(XPA); hit(); t.wait_for_timeout(600); reload(); s['offer'] = offer()
    t.locator('#km1105Drop').tap(); t.wait_for_timeout(500); a1 = s['a1'] = w(XPA)
    reload(); s['offerAgain'] = offer(4000); a2 = s['a2'] = w(XPA)
    check('R3 arena BIRAK: hak harcanmış, XP yok, teklif bir daha gelmez', s['offer'] and a1['used'] == a0['used'] + 1 and a1['xp'] == a0['xp'] and a1['pend'] is None and not s['offerAgain'] and a2['xp'] == a0['xp'] and a2['used'] == a1['used'], [a0, a1, a2])
    # ---- R4 death then close without exit
    s = S['R4'] = {}; d0 = s['d0'] = w(XPA)
    s['enter'] = enter(XPA); hit(); t.wait_for_timeout(2300)
    t.evaluate("()=>{state.player.hp=1;for(const e of state.enemies){e.attack=99999;e.maxHp=e.hp=1e12}state.autoBattle=true;state.paused=false}")
    t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=120000); s['status'] = t.evaluate("km388Run.status"); s['disk'] = saved_live()
    reload(); s['offer'] = offer(5000); d1 = s['d1'] = w(XPA)
    check('R4 ölüm sonrası kapanış: teklif yok, XP yok, hak harcanmış, kayıtta devam noktası yok', s['status'] == 'lost' and not s['offer'] and d1['xp'] == d0['xp'] and d1['used'] == d0['used'] + 1 and d1['pend'] is None and not (s['disk'] or {}).get('e'), [s['status'], d0, d1, s['disk']])
    # ---- R5 next day: pending expires; arena rights for the new day are full
    shift(DAY); t.goto('about:blank'); boot(); settle(); e0 = S['R5'] = {'e0': w(XPA)}
    enter(XPA); hit(); t.wait_for_timeout(2300); shift(DAY); reload(); S['R5']['offer'] = offer(5000); e1 = S['R5']['e1'] = w(XPA)
    check('R5 gün geçti: teklif yok, yeni günün hakkı tam (3)', not S['R5']['offer'] and e1['pend'] is None and e1['left'] == 3 and e1['xp'] == S['R5']['e0']['xp'], [S['R5']['e0'], e1])
    # ---- R6 tamper: the boot path runs every saved record through km1105Pend (km1104San + km1105LiveSan); feed it tampered
    # copies of a real record. (Editing localStorage from the test is overwritten by the page's own close-time write.)
    s = S['R6'] = {}
    enter(XPD); hit(); t.wait_for_timeout(2300); reload(); s['offer'] = offer()
    s['san'] = t.evaluate("""()=>{const p=state.resume1105,J=x=>JSON.parse(JSON.stringify(x)),T=f=>{const x=J(p);f(x);return km1105Pend(x)};
      return {real:!!km1105Pend(J(p)),wave9:T(x=>x.live.wave=9),enCount:T(x=>x.live.en.push(J(x.live.en[0]))),left0:T(x=>x.live.left=0),leftBig:T(x=>x.live.left=9999),
        hp0:T(x=>x.live.hp=0),allDead:T(x=>x.live.en.forEach(e=>{e.hp=0;e.dead=1})),notFought:T(x=>x.fought=0),otherId:T(x=>x.id='res_vault'),diff9:T(x=>x.live.diff=9),
        hugeHp:(T(x=>x.live.en[0].hp=1e9)||{live:{en:[{}]}}).live.en[0].hp}}""")
    v = s['san']
    check('R6 doğrulayıcı: gerçek kayıt kabul; dalga 9 / fazla düşman / süre 0 ya da aşırı / can 0 / hepsi ölü / savaşılmamış / başka içerik / zorluk 9 reddedilir',
          v['real'] and not any(v[k] for k in ['wave9', 'enCount', 'left0', 'leftBig', 'hp0', 'allDead', 'notFought', 'otherId', 'diff9']), v)
    s['clamp'] = t.evaluate("""()=>(async()=>{const p=JSON.parse(JSON.stringify(state.resume1105));p.live.en[0].hp=1e9;closeModal();const ok=await km388Start(KM3132_XPD,km1105Pend(p));
      return {ok,hp:state.enemies[0].hp,max:state.enemies[0].maxHp,atk:state.enemies[0].attack}})()""")
    check('R6 kurcalanmış düşman canı (1e9) maks. cana kırpılır, statlar oyunun kendi tablosundan', s['clamp']['ok'] and s['clamp']['hp'] <= s['clamp']['max'] and s['clamp']['max'] < 1e6, s['clamp'])
    t.evaluate("km388Exit(true)"); t.wait_for_timeout(500); settle()
    s['afterExit'] = w(XPD)
    check('R6 çıkış: bekleyen kayıt yok', s['afterExit']['pend'] is None, s['afterExit'])
    # ---- R7 content screen button
    s = S['R7'] = {}; enter(XPA); hit(); t.wait_for_timeout(2300); reload(); offer(); t.evaluate("closeModal()"); t.wait_for_timeout(300)
    t.evaluate("km3132Detail(KM3132_XPA)"); t.wait_for_timeout(400)
    s['btn'] = t.evaluate("(()=>{const b=$('km1105Go2'),r=b&&b.getBoundingClientRect();return r?{h:Math.round(r.height),text:b.innerText}:null})()")
    t.screenshot(path=f'{out}/icerik-ekrani.jpg', quality=70)
    if s['btn']:
        t.locator('#km1105Go2').tap()
        try: t.wait_for_function("!!km388Run", timeout=15000)
        except Exception:
            print('R7-DEBUG', json.dumps(t.evaluate("({p:state.resume1105&&{id:state.resume1105.id,day:state.resume1105.day,v:km1105Valid(state.resume1105)},mode:state.mode,rw:km325RewardOpen,q:km325RewardQueue.length,ent:km390Entering,susp:km395Suspended(),hp:state.player.hp,modal:!$('modal').classList.contains('hidden'),toast:(($('toast')||{}).innerText||'')})"), ensure_ascii=False))
    s['run'] = t.evaluate("!!km388Run&&km388Run.km1104===true")
    check('R7 içerik ekranındaki devam düğmesi gerçek (≥44 px, koşuya döner)', s['btn'] and s['btn']['h'] >= 44 and s['run'], s)
    t.screenshot(path=f'{out}/devam-savas.jpg', quality=70)
    br.close()
check('sayfa hatası yok', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
