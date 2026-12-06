"""P4 kişisel boss bileti ve 2 bilet giriş koşulu: mevcut kontrollerin gerçek oyunda doğrulanması (V23, sonra V24).
Real taps: ZİNDAN -> BOSS -> Bireysel -> MÜCADELE ET (km3106Challenge). Wins: enemies held at 1 HP, auto battle (11.1 method).
Defeat: hero HP 1, boss attack raised, the game's own death path. Kül Lordu card: YENİLE (1 KART) button.
Checks rights (bossLife, 3/day) and tickets (bossWallet, 6/day, 2 per entry) are separate, card once per day,
bag full -> what the screen says vs what happens, clock back, reload. Time moved to 10.00 TSİ next day at start.
usage: test_personal_boss.py <html> <seed> <width> <out>"""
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
SHIFT = "(()=>{const n=Date.now.bind(Date);Date.now=()=>n()+Number(localStorage.getItem('__qaShift')||0)})()"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 915 if width == 412 else 568 if width == 320 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaShift','%d');sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save']), START))
    c.add_init_script(SHIFT)
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    def boot():
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    def settle():
        for _ in range(40):
            t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(150)
            if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
            if not t.evaluate('km325RewardQueue.length'): break
        t.evaluate("closeModal()")
    def shift(ms): t.evaluate("ms=>localStorage.setItem('__qaShift',String(Number(localStorage.getItem('__qaShift')||0)+ms))", ms)
    def w():
        return t.evaluate("(()=>{const a=km3102Access(KM388_DUNGEON),x=km3103Wallet(state),r=km3101San(state.bossLife).seal_trial||{};return {c:state.coins,m:state.materials,inv:state.inv.length,mail:km200Mail(state).length,left:a.remaining,tickets:x.tickets,cards:x.cards,wins:r.wins||0,allowed:a.allowed,ticketOK:a.ticketOK}})()")
    def panel(kind='individual'):
        t.evaluate("closeModal()"); t.evaluate("k=>km3106Menu('boss',k)", kind); t.wait_for_timeout(350)
        return t.evaluate("""()=>{const b=document.querySelector('#km3106Challenge'),s=document.querySelector('#modalBody');return {dis:b?.disabled,status:document.querySelector('#km3106BossStatus')?.innerText||'',wallet:document.querySelector('#km3103Wallet')?.innerText||'',text:s.innerText,h:b?.getBoundingClientRect().height||0,overflow:s.scrollWidth>s.clientWidth+1}}""")
    def kill_loop(): t.evaluate("()=>{window.__qaKill=setInterval(()=>{if(!km388Run||km388Run.status!=='active')return clearInterval(window.__qaKill);for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);state.autoBattle=true;state.paused=false;state.player.hp=state.player.maxHp},150)}")
    def enter(kind):
        t.locator('#km3106Challenge').tap(); t.wait_for_function("k=>km388Run?.def.kind===k&&km388Run.status==='active'&&state.enemies.length>0", arg=kind, timeout=30000)
    def finish():
        t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=90000); t.wait_for_timeout(1500)
        st = t.evaluate("({s:km388Run.status,r:km388Run.reward&&{gold:km388Run.reward.gold,dust:km388Run.reward.dust,slot:km388Run.reward.slot,mailed:!!km388Run.reward.mailed,converted:!!km388Run.reward.converted,item:km388Run.reward.item}})")
        t.evaluate("km388Exit(true)"); t.wait_for_timeout(800); settle(); return st
    boot()
    t.evaluate("()=>{km3156Suspend();state.level=30;state.xp=0;state.missionIndex=Math.max(state.missionIndex,10);for(let i=0;i<10;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    p0 = S['p0'] = panel(); t.screenshot(path=f'{out}/bireysel-0.jpg', quality=70); b0 = S['b0'] = w()
    check('start of day: 3/3 rights, 6/6 tickets, screen says "Giriş: 2 bilet · Günlük 3 hak", button open, 44 px, no overflow', b0['left'] == 3 and b0['tickets'] == 6 and 'Giriş: 2 bilet · Günlük 3 hak' in p0['text'] and 'Boss bileti: 6/6' in p0['wallet'] and not p0['dis'] and p0['h'] >= 44 and not p0['overflow'], [b0, p0['wallet'], p0['status']])
    enter('individual'); S['inRun'] = t.evaluate("(()=>{const x=km3103Wallet(km388Run.snapshot);return {t:x.tickets,l:km3102Access(KM388_DUNGEON,km388Run.snapshot).remaining}})()")
    check('entry spends 2 tickets and 1 right at once (before the fight)', S['inRun'] == {'t': 4, 'l': 2}, S['inRun'])
    kill_loop(); r1 = S['win1'] = finish(); b1 = S['b1'] = w()
    check('win: shown loot paid (35 gold, 3 dust, helm), 1 renewal card (first win of the day)', r1['s'] == 'won' and r1['r']['gold'] == 35 and r1['r']['dust'] == 3 and r1['r']['slot'] == 'helm' and b1['c'] == b0['c'] + 35 and b1['m'] == b0['m'] + 3 and b1['inv'] == b0['inv'] + 1 and b1['cards'] == b0['cards'] + 1 and b1['wins'] == 1, [r1, b0, b1])
    # second win, bag full: what does the screen promise and what happens
    p1 = S['p1'] = panel()
    t.evaluate("()=>{const cap=km200Cap('bag');let i=0;while(km332Count()<cap&&i<400){state.inv.push(km332Make('ring',1,1));i++}if(!save(false,null,true))throw Error('save')}")
    b2 = w(); panel(); enter('individual'); kill_loop(); r2 = S['win2'] = finish(); b3 = S['b3'] = w()
    S['bagText'] = [l for l in p1['text'].split('\n') if 'Çanta dolu' in l]
    check('second win same day: no second card; bag full -> helm goes to Ödül postası (no conversion)', r2['s'] == 'won' and b3['cards'] == b2['cards'] and b3['mail'] == b2['mail'] + 1 and b3['inv'] == b2['inv'] and r2['r']['mailed'] and not r2['r']['converted'] and b3['c'] == b2['c'] + 35, [r2, b2, b3])
    check('screen text matches the real bag-full rule (Ödül postası)', any('Ödül postası' in l for l in S['bagText']) and not any('dönüşür' in l for l in S['bagText']), S['bagText'])
    # defeat by the game's death path: tickets and right spent, nothing paid
    panel(); enter('individual'); t.evaluate("()=>{state.player.hp=1;for(const e of state.enemies)e.attack=99999;state.autoBattle=true;state.paused=false}")
    r3 = S['lost'] = finish(); b4 = S['b4'] = w()
    check('defeat: right and 2 tickets spent, no gold/dust/item', r3['s'] == 'lost' and not r3['r'] and b4['left'] == 0 and b4['tickets'] == 0 and b4['c'] == b3['c'] and b4['m'] == b3['m'] and b4['mail'] == b3['mail'], [r3, b3, b4])
    p2 = S['p2'] = panel(); S['forced0'] = t.evaluate("(async()=>{const ok=await km388Start(KM388_DUNGEON);if(km388Run)km388Exit(true);return !!ok})()"); b5 = w()
    check('no right, no ticket: button closed with the reset countdown, forced start refused, nothing changes', p2['dis'] and 'Günlük hak: 0/3' in p2['status'] and not S['forced0'] and b5 == b4, [p2['status'], b4, b5])
    # next day: tickets and rights back; tickets short with rights left -> refused
    shift(DAY); t.wait_for_timeout(300); n0 = S['n0'] = w()
    check('next day 00.00 TSİ: 3/3 rights and 6/6 tickets again', n0['left'] == 3 and n0['tickets'] == 6 and n0['allowed'], n0)
    t.evaluate("()=>{const x=km3103Wallet(state);x.tickets=1;state.bossWallet=x;save(false,null,true)}"); p3 = S['p3'] = panel()
    S['forced1'] = t.evaluate("(async()=>{const ok=await km388Start(KM388_DUNGEON);if(km388Run)km388Exit(true);return !!ok})()"); n1 = w()
    check('1 ticket with 3 rights: "Giriş bileti yetersiz", button closed, forced start refused, ticket and right kept', p3['dis'] and 'Giriş bileti yetersiz' in p3['status'] and not S['forced1'] and n1['tickets'] == 1 and n1['left'] == 3, [p3['status'], n1])
    t.evaluate("()=>{const x=km3103Wallet(state);x.tickets=6;state.bossWallet=x;const l=km3101San(state.bossLife);l.seal_trial={...km3101Status(KM388_DUNGEON,state.bossLife).row,used:3};state.bossLife=l;save(false,null,true)}")
    S['forced2'] = t.evaluate("(async()=>{const ok=await km388Start(KM388_DUNGEON);if(km388Run)km388Exit(true);return !!ok})()"); n2 = w()
    check('6 tickets with 0 rights: refused, tickets kept (rights and tickets are separate limits)', not S['forced2'] and n2['tickets'] == 6 and n2['left'] == 0, n2)
    # renewal card on Kül Lordu: real win -> 60 min cooldown -> YENİLE (1 KART)
    t.evaluate("()=>{state.missionIndex=Math.max(state.missionIndex,10);save(false,null,true)}"); pe = panel('elite'); enter('elite'); kill_loop(); re_ = S['elite'] = finish()
    pe2 = S['pe2'] = panel('elite'); cd0 = t.evaluate("km3102Access(KM3102_ELITE).cooldown"); cards0 = w()['cards']
    t.locator('#km3103Reset').tap(); t.wait_for_timeout(1200); cd1 = t.evaluate("km3102Access(KM3102_ELITE).cooldown"); cards1 = w()['cards']
    S['card'] = {'cd0': cd0, 'cd1': cd1, 'cards0': cards0, 'cards1': cards1, 'status': pe2['status']}
    check('Kül Lordu real win -> ~60 min respawn; YENİLE (1 KART) spends one card and makes it ready', re_['s'] == 'won' and 3500 <= cd0 <= 3600 and cd1 == 0 and cards1 == cards0 - 1, S['card'])
    S['cardAgain'] = t.evaluate("km3103CanReset()")
    check('no cooldown left: card button cannot be used again', not S['cardAgain'], S['cardAgain'])
    # clock moved back
    raw = "JSON.stringify({w:state.bossWallet,l:state.bossLife,c:state.coins})"
    m0 = t.evaluate(raw); shift(-2 * DAY); t.wait_for_timeout(200)
    S['back'] = t.evaluate("(async()=>{const a=km3102Access(KM388_DUNGEON);const ok=await km388Start(KM388_DUNGEON);if(km388Run)km388Exit(true);return {ok:!!ok,rb:a.rollback,label:km3102Label(KM388_DUNGEON)}})()"); m1 = t.evaluate(raw); shift(2 * DAY)
    check('clock moved back: refused with "Cihaz saatini kontrol et", records unchanged', not S['back']['ok'] and S['back']['rb'] and 'Cihaz saatini' in S['back']['label'] and m0 == m1, S['back'])
    snap = w(); t.goto('about:blank'); boot(); t.wait_for_timeout(400); after = w()
    check('reload: rights, tickets, cards, wins persist', snap == after, [snap, after])
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
