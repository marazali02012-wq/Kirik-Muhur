"""P1 Akın / hızlı tamamlama in the real game (V23; baseline V22 for the RED).
Real taps: ZİNDAN -> Hazine Mahzeni -> MÜCADELEYE GİR (real win, enemies held at 1 HP as the 11.1 tests) -> HIZLI AKIN.
Demir Mahzen: real win through the game's start (km388Start), then HIZLI AKIN; bag full -> Ödül postası.
RED TEAM: never won, no right left, double call, clock moved back, save write refused (rollback), reload persistence.
Time: the run is moved to 10.00 TSİ of the next day at page start (QA offset read live by Date.now), so 00.00 never
falls inside a run. Synthetic profile (seed.json). usage: test_sweep.py <html> <seed> <width> <out> [baseline]"""
import json, os, sys, time
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
baseline = len(sys.argv) > 5 and sys.argv[5] == 'baseline'
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'baseline': baseline, 'steps': {}, 'errors': []}; S = R['steps']; A = []
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:900])
DAY = 86400000; now = int(time.time() * 1000); tday = (now + 3 * 3600000) // DAY
START = (tday + 1) * DAY - 3 * 3600000 + 10 * 3600000 - now   # next TSİ day, 10.00
SHIFT = "(()=>{const n=Date.now.bind(Date);Date.now=()=>n()+Number(localStorage.getItem('__qaShift')||0)})()"
DENY = "(()=>{const f=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(window.__denySave&&k===%s)throw Error('QA deny');return f.call(this,k,v)}})()" % json.dumps(K)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 915 if width == 412 else 568 if width == 320 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaShift','%d');sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save']), START))
    c.add_init_script(SHIFT); c.add_init_script(DENY)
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
    def kill_loop(): t.evaluate("()=>{window.__qaKill=setInterval(()=>{if(!km388Run||km388Run.status!=='active')return clearInterval(window.__qaKill);for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);state.autoBattle=true;state.paused=false;state.player.hp=state.player.maxHp},150)}")
    def finish():
        t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=90000); t.wait_for_timeout(1500)
        st = t.evaluate("km388Run.status"); rw = t.evaluate("km388Run.reward&&{gold:km388Run.reward.gold,dust:km388Run.reward.dust,slot:km388Run.reward.slot,name:km388Run.reward.name||''}")
        t.evaluate("km388Exit(true)"); t.wait_for_timeout(800); settle(); return st, rw
    def w(did):
        return t.evaluate("id=>{const d=KM3102_BOSSES.find(x=>x.id===id),r=km3101San(state.bossLife)[id]||{};return {c:state.coins,m:state.materials,inv:state.inv.length,mail:km200Mail(state).length,wins:r.wins||0,used:r.used||0,left:km3102Access(d).remaining,boss:km3131Ledger(state).counts.boss,seq:state.gearSeq}}", did)
    def vault(ui):
        t.evaluate("closeModal()"); t.evaluate(ui); t.wait_for_timeout(350)
        return t.evaluate("""()=>{const b=document.querySelector('#km206Sweep'),n=document.querySelector('#km206Note'),s=document.querySelector('.km3166');
          return {has:!!b,text:b?.innerText||'',dis:b?b.disabled:null,h:b?b.getBoundingClientRect().height:0,note:n?.innerText||'',rights:document.querySelector('.km3166crest small')?.innerText||'',overflow:!s||s.scrollWidth>s.clientWidth+1}}""")
    boot()
    t.evaluate("()=>{km3156Suspend();state.level=40;state.xp=0;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    settle()
    S['tsi'] = t.evaluate("(()=>{const d=new Date(Date.now()+3*3600000);return d.getUTCHours()})()")
    v0 = S['v0'] = vault('km1101UI()'); t.screenshot(path=f'{out}/akin-0.jpg', quality=70)
    if baseline:
        check('V22 RED: vault screen has no quick clear, only MÜCADELEYE GİR', not v0['has'] and t.evaluate("typeof km206Sweep") == 'undefined', v0)
    else:
        b0 = w('res_vault')
        check('never won: HIZLI AKIN shown but closed ("önce 1 zafer")', v0['has'] and v0['dis'] and 'önce 1 zafer' in v0['text'], v0)
        S['force0'] = t.evaluate("!!km206Sweep(KM1101_RES)"); a0 = w('res_vault')
        check('never won: forced call refused, nothing changes', not S['force0'] and a0 == b0, [b0, a0])
        # real win through the screen's own button
        t.locator('#km1101Enter').tap(); t.wait_for_function("km388Run?.def.kind==='resvault'&&km388Run.status==='active'&&state.enemies.length>0", timeout=20000); kill_loop()
        S['run'], S['runReward'] = finish(); b1 = S['afterWin'] = w('res_vault')
        v1 = S['v1'] = vault('km1101UI()'); t.screenshot(path=f'{out}/akin-acik.jpg', quality=70)
        check('after a real win: HIZLI AKIN open, 1/2 rights, 44 px, no overflow', S['run'] == 'won' and v1['has'] and not v1['dis'] and '1 hak' in v1['text'] and '1/2' in v1['rights'] and v1['h'] >= 44 and not v1['overflow'], [S['run'], v1])
        t.locator('#km206Sweep').tap(); t.wait_for_timeout(500); a1 = S['afterSweep'] = w('res_vault'); v2 = S['v2'] = t.evaluate("({note:document.querySelector('#km206Note')?.innerText||'',text:document.querySelector('#km206Sweep')?.innerText||'',dis:document.querySelector('#km206Sweep')?.disabled,rights:document.querySelector('.km3166crest small')?.innerText||''})")
        t.screenshot(path=f'{out}/akin-sonra.jpg', quality=70)
        rr = S['runReward']
        check('sweep pays exactly the real victory reward (gold, dust, no item) and spends one right', a1['c'] == b1['c'] + rr['gold'] and a1['m'] == b1['m'] + rr['dust'] and a1['inv'] == b1['inv'] and a1['left'] == 0 and a1['used'] == b1['used'] + 1 and a1['wins'] == b1['wins'] + 1, [rr, b1, a1])
        check('screen shows the result and closes: "Son akın: +gold altın, +dust ruh tozu", hak yok, 0/2', ('Son akın: +%d altın, +%d ruh tozu' % (rr['gold'], rr['dust'])) in v2['note'] and v2['dis'] and 'hak yok' in v2['text'] and '0/2' in v2['rights'], v2)
        S['force1'] = t.evaluate("!!km206Sweep(KM1101_RES)"); a2 = w('res_vault')
        check('no right left: forced call refused, nothing changes', not S['force1'] and a2 == a1, [a1, a2])
        # reload persistence
        t.goto('about:blank'); boot(); t.wait_for_timeout(400); a3 = w('res_vault')
        check('reload: gold, dust, wins and used right persist', a3 == a1, [a1, a3])
        # next day: rights back; save refused -> full rollback; then double call with one right
        shift(DAY); t.wait_for_timeout(300); n0 = w('res_vault')
        t.evaluate("window.__denySave=true"); S['denied'] = t.evaluate("!!km206Sweep(KM1101_RES)"); t.evaluate("window.__denySave=false"); n1 = w('res_vault')
        S['deniedState'] = t.evaluate("({ledger:JSON.stringify(km3101San(state.bossLife).res_vault)})")
        check('next day 2/2; save write refused -> sweep cancelled, gold/dust/right/wins/activity all restored', n0['left'] == 2 and not S['denied'] and n1 == n0, [n0, n1])
        S['first'] = t.evaluate("!!km206Sweep(KM1101_RES)"); t.evaluate("()=>{const l=km3101San(state.bossLife);l.res_vault.used=1;state.bossLife=l}")
        S['dbl'] = t.evaluate("[!!km206Sweep(KM1101_RES),!!km206Sweep(KM1101_RES)]"); n2 = w('res_vault')
        check('double call with one right left: exactly one sweep paid', S['first'] and S['dbl'] == [True, False] and n2['left'] == 0, [S['dbl'], n2])
        # clock moved back
        RAW = "JSON.stringify({c:state.coins,m:state.materials,l:state.bossLife,e:state.event131,i:state.inv,p:km200Mail(state),s:state.gearSeq})"
        shift(DAY); t.wait_for_timeout(200); m0 = t.evaluate(RAW); shift(-2 * DAY - 3600000); t.wait_for_timeout(200)
        S['back'] = t.evaluate("({ok:!!km206Sweep(KM1101_RES),rb:km3102Access(KM1101_RES).rollback})"); m1 = t.evaluate(RAW); shift(2 * DAY + 3600000)
        check('clock moved back: refused, nothing changes', not S['back']['ok'] and S['back']['rb'] and m1 == m0, [S['back'], m0, m1])
        # Demir Mahzen: real win, then sweep gives the next slot of the rotation; bag full -> mail
        t.evaluate("()=>{state.level=70;state.xp=0;state.missionIndex=Math.max(state.missionIndex,46);for(let i=0;i<46;i++)if(!state.questRewards.includes('mission-'+i))state.questRewards.push('mission-'+i);baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}"); settle()
        S['gearPower'] = t.evaluate("({p:km3159Power(),need:KM3167_GEAR.power,a:km3102Access(KM3167_GEAR)})")
        if not S['gearPower']['a']['allowed']:
            t.evaluate("()=>{state.upgradeAtk=Math.max(state.upgradeAtk||0,60);baseStats();state.player.hp=state.player.maxHp;syncUI();save(false,null,true)}"); S['gearPower2'] = t.evaluate("({p:km3159Power(),a:km3102Access(KM3167_GEAR)})")
        g0 = w('iron_vault')
        t.evaluate("closeModal()"); t.evaluate("(async()=>{await km388Start(KM3167_GEAR)})()")
        t.wait_for_function("km388Run?.def.kind==='gearvault'&&km388Run.status==='active'&&state.enemies.length>0", timeout=30000); kill_loop()
        S['gearRun'], S['gearReward'] = finish(); g1 = w('iron_vault')
        S['next'] = t.evaluate("({slot:KM332_SLOT_ORDER[km206Wins(KM3167_GEAR)%KM332_SLOT_ORDER.length],loot:km3107Loot(KM3167_GEAR)})")
        t.evaluate("()=>{const cap=km200Cap('bag');let i=0;while(km332Count()<cap&&i<400){state.inv.push(km332Make('ring',1,1));i++}if(!save(false,null,true))throw Error('save')}")
        g2 = w('iron_vault'); vg = S['vg'] = vault('km3167VaultUI()'); t.screenshot(path=f'{out}/akin-demir.jpg', quality=70)
        t.locator('#km206Sweep').tap(); t.wait_for_timeout(500); g3 = S['gearSweep'] = w('iron_vault')
        S['gearMail'] = t.evaluate("(()=>{const m=km200Mail(state),id=m[m.length-1],d=itemdefs[id];return d?{slot:d.slot,tier:d.tier,rarity:d.rarity,name:d.name}:null})()")
        nl = S['next']['loot']
        check('Demir Mahzen: real win, then sweep pays 240/22 and the next slot of the rotation; bag full -> Ödül postası', S['gearRun'] == 'won' and vg['has'] and not vg['dis'] and g3['c'] == g2['c'] + 240 and g3['m'] == g2['m'] + 22 and g3['mail'] == g2['mail'] + 1 and g3['inv'] == g2['inv'] and S['gearMail'] and S['gearMail']['slot'] == S['next']['slot'] and S['gearMail']['tier'] == nl['tier'] and S['gearMail']['rarity'] == nl['rarity'] and g3['left'] == 0, [S['gearRun'], S['gearReward'], S['next'], S['gearMail'], g2, g3])
        check('screen note names the mailed item', 'Ödül postası' in t.evaluate("document.querySelector('#km206Note')?.innerText||''"), t.evaluate("document.querySelector('#km206Note')?.innerText||''"))
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
