"""G04 tamamlama in the real game (V21; baseline V20 for the RED).
A) Uçan Ayakkabı at cap: V20 clamps the login shoe away; V21 refuses the claim with the reason, HEPSİNİ AL skips it.
B) Seviye ödülleri status (done / Sv n / Otomatik gelir) and the real auto delivery by the game's own 2 s retry; a full
   bag sends the gear to Ödül postası, which the centre shows (Aç opens the existing mail page).
Synthetic profile (seed.json); level, shoe count and bag filling are synthetic setup, delivery is the game's own code.
usage: test_reward_centre_v21.py <html> <seed> <width> <out> [baseline]"""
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
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 915 if width == 412 else 568 if width == 320 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    def settle():
        for _ in range(40):
            t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(150)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
            if not t.evaluate('km325RewardQueue.length'): break
    def tab():
        t.evaluate("closeModal()"); t.locator('#km3124EventBtn').tap(); t.wait_for_timeout(250)
        t.locator('[data-km3131tab="2"]').tap(); t.wait_for_timeout(250)
        return t.evaluate("""()=>{const b=document.querySelector('#modalBody'),all=document.querySelector('#km204All'),s=document.querySelector('.km3131screen'),lg=b.querySelector('[data-km3131claim=login]');
          return {all:all?{text:all.innerText,dis:all.disabled}:null,login:lg?{text:lg.innerText,dis:lg.disabled}:null,
           lv:[...b.querySelectorAll('.km204lv')].map(a=>({lv:a.dataset.km204lv,state:a.dataset.state,text:a.querySelector('.km204st')?.innerText})),
           mail:b.querySelector('.km204mail')?.innerText.replace(/\\n/g,' ')||null,head:b.querySelector('.km3126head small')?.innerText,
           overflow:!s||s.scrollWidth>s.clientWidth+1}}""")
    W = "({coins:state.coins,mat:state.materials,fly:km1010Count()})"
    t.evaluate("()=>{km3156Suspend();state.level=35;state.xp=0;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    cap = t.evaluate('KM1010.cap')
    t.evaluate("c=>{state.fly1010=c;if(!save(false,null,true))throw Error('save')}", cap)
    w0 = t.evaluate(W)
    if baseline:
        S['claim'] = t.evaluate("km3131Claim('login')"); w1 = S['w1'] = t.evaluate(W)
        check('V20 RED: login claimed at shoe cap, shoe clamped away (+30 altın, Uçan Ayakkabı stays at cap)', S['claim'] is True and w1['coins'] - w0['coins'] == 30 and w1['fly'] == cap, [w0, w1])
    else:
        u = S['cap'] = tab(); t.screenshot(path=f'{out}/ayakkabi-dolu.jpg', quality=70)
        check('shoe at cap: login card "Ayakkabı dolu" disabled, HEPSİNİ AL has nothing, header 0 hazır', u['login'] == {'text': 'Ayakkabı dolu', 'dis': True} and u['all']['dis'] and u['all']['text'] == 'HAZIR ÖDÜL YOK' and '0 hazır' in u['head'], u)
        S['single'] = t.evaluate("km3131Claim('login')"); S['all'] = t.evaluate("km204ClaimAll()")
        check('shoe at cap: claim refused (single and all, why=fly), nothing lost', S['single'] is False and S['all'] == {'ok': False, 'why': 'fly'} and t.evaluate(W) == w0 and 'login' not in t.evaluate("km3131Ledger().claimed"), S)
        t.evaluate("c=>{state.fly1010=c-1;if(!save(false,null,true))throw Error('save')}", cap); w2 = t.evaluate(W)
        u2 = tab(); t.locator('#km204All').tap(); t.wait_for_timeout(300); w3 = S['w3'] = t.evaluate(W)
        check('one below cap: HEPSİNİ AL (1) gives +30 altın +3 ruh tozu, shoe reaches cap', u2['all']['text'] == 'HEPSİNİ AL (1)' and w3['coins'] - w2['coins'] == 30 and w3['mat'] - w2['mat'] == 3 and w3['fly'] == cap, [u2['all'], w2, w3])
        # level rewards
        u3 = S['lv_done'] = tab()
        check('level rewards Sv5/10/15 shown as Teslim edildi (delivered by the game)', [x['state'] for x in u3['lv']] == ['done'] * 3 and all(x['text'] == 'Teslim edildi' for x in u3['lv']), u3['lv'])
        check('no horizontal overflow', not u3['overflow'], u3)
        t.evaluate("()=>{state.questRewards=state.questRewards.filter(x=>x!=='lv335-15');state.level=12;baseStats();if(!save(false,null,true))throw Error('save')}")
        u4 = S['lv_locked'] = tab()
        check('Sv15 not reached: card shows "Sv 15"', u4['lv'][2] == {'lv': '15', 'state': 'locked', 'text': 'Sv 15'}, u4['lv'])
        # fill the bag (synthetic) so the Sv15 gear must go to Ödül postası
        S['fill'] = t.evaluate("()=>{let n=0;while(km332Count()<km200Cap()&&n<80){state.inv.push(km332Make('ring',1,1));n++}if(!save(false,null,true))throw Error('save');return {n,count:km332Count(),cap:km200Cap(),mail:km200Mail().length}}")
        tab()  # screen open = game paused; level reached while paused, screen re-rendered in place
        t.evaluate("()=>{state.level=35;baseStats();if(!save(false,null,true))throw Error('save');km3124Category('event',2)}"); t.wait_for_timeout(250)
        u5 = S['lv_pending'] = t.evaluate("()=>[...document.querySelectorAll('.km204lv')].map(a=>({lv:a.dataset.km204lv,state:a.dataset.state,text:a.querySelector('.km204st')?.innerText}))")
        u5 = {'lv': u5}; c0 = t.evaluate(W); mail0 = S['fill']['mail']
        check('Sv15 reached while screen open (game paused): "Otomatik gelir", not delivered yet', u5['lv'][2]['state'] == 'pending' and u5['lv'][2]['text'] == 'Otomatik gelir' and 'lv335-15' not in t.evaluate('state.questRewards'), u5['lv'])
        t.evaluate("closeModal()"); 
        try:
            t.wait_for_function("state.questRewards.includes('lv335-15')", timeout=15000); ok = True
        except Exception: ok = False
        settle(); t.wait_for_timeout(2500)
        c1 = S['c1'] = t.evaluate(W); m1 = S['m1'] = t.evaluate("km200Mail().length")
        check('game delivers Sv15 by itself once: +500 altın +12 ruh tozu, full bag -> gear to Ödül postası', ok and c1['coins'] - c0['coins'] == 500 and c1['mat'] - c0['mat'] == 12 and m1 == mail0 + 1 and t.evaluate("state.questRewards.filter(x=>x==='lv335-15').length") == 1, [c0, c1, mail0, m1])
        u6 = S['lv_after'] = tab(); t.evaluate("document.querySelector('.km204mail')?.scrollIntoView({block:'center'})"); t.screenshot(path=f'{out}/seviye-posta.jpg', quality=70)
        check('centre: Sv15 Teslim edildi, Ödül postası shows the waiting gear', u6['lv'][2]['state'] == 'done' and u6['mail'] and ('%d eşya bekliyor' % m1) in u6['mail'], u6)
        t.locator('[data-km204mail]').tap(); t.wait_for_timeout(400)
        S['mailpage'] = t.evaluate("({page:km364Page,title:document.querySelector('#modalBody h1, #modalBody .km364head')?.innerText})")
        t.screenshot(path=f'{out}/posta-sayfasi.jpg', quality=70)
        check('Aç opens the existing Ödül postası page', S['mailpage']['page'] == 'mail' and 'Ödül postası' in (S['mailpage']['title'] or ''), S['mailpage'])
    check('no page errors', not R['errors'], R['errors'])
    br.close()
R['pass'] = sum(1 for _, ok in A if ok); R['total'] = len(A); R['results'] = [{'name': n, 'pass': ok} for n, ok in A]
json.dump(R, open(f'{out}/sonuc.json', 'w'), ensure_ascii=False, indent=1)
print('PASS' if R['pass'] == R['total'] else 'FAIL', R['pass'], '/', R['total'])
