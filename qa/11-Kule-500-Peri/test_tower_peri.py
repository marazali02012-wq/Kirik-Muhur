"""11.x audit: 500-floor Mühür Kulesi (big boss every 5th floor) and Peri after level 500.

Static table checks over all 500 floors, then in the real game: floor 499 cleared, hero Sv500 with 40
story receipts; the Mühür Kulesi screen must offer floor 500 through its MÜCADELE ET button; the boss
is beaten through the real game tick (its HP is lowered, the hero's attack finishes it), the reward
and '500/500' state are checked; then Peri ascension through its real button, Peri XP and a reload.
Synthetic profile (seed.json); no player save. usage: test_tower_peri.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
def settle(t):
    # level-milestone rewards (lv335-*) for the synthetic Sv jump are paid by the game itself; close each with DEVAM
    for _ in range(40):
        t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(250)
        if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
        if not t.evaluate("km325RewardQueue.length"): return
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:600])
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    boot = lambda: t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.goto('file://' + os.path.abspath(html)); boot()
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    # ---- static table ----
    S['table'] = t.evaluate("""(()=>{const T=KM3105_TOWER,big=T.filter(d=>d.large).map(d=>d.floor);let lvUp=true,pwUp=true,goldBig=true;
      for(let i=1;i<T.length;i++){if(T[i].level<T[i-1].level)lvUp=false;if(T[i].power<T[i-1].power)pwUp=false;}
      for(const d of T)if(d.large&&d.floor>5){const a=km3107Loot(d),b=km3107Loot(T[d.floor-2]);if(!(a.gold>b.gold&&a.rarity>=b.rarity))goldBig=false;}
      return {n:T.length,big:big.length,everyFifth:big.every(f=>f%5===0)&&big.length===100,lvUp,pwUp,goldBig,ids:new Set(T.map(d=>d.id)).size,
       f1:{lv:T[0].level,p:T[0].power,u:T[0].unlock},f5:{lv:T[4].level,g:T[4].guardian,big:T[4].large},f499:{lv:T[498].level,big:T[498].large,g:T[498].guardian},
       f500:{lv:T[499].level,p:T[499].power,u:T[499].unlock,big:T[499].large,g:T[499].guardian,visual:T[499].visual,loot:km3107Loot(T[499])}}})()""")
    tb = S['table']
    check('500 unique floors', tb['n'] == 500 and tb['ids'] == 500, tb)
    check('big boss exactly every 5th floor (100)', tb['everyFifth'], tb)
    check('level and power never decrease', tb['lvUp'] and tb['pwUp'], tb)
    check('every 5th floor reward > previous floor', tb['goldBig'], tb)
    check('floor 500 is Sv500 big boss', tb['f500']['lv'] == 500 and tb['f500']['big'] and not tb['f499']['big'], tb)
    # ---- real game: floor 500 ----
    t.evaluate("""()=>{km3156Suspend();const row=(w)=>({day:0,used:0,readyAt:0,lastAt:0,wins:w});const life={...km3101San(state.bossLife)};
      for(let i=0;i<499;i++)life[KM3105_TOWER[i].id]=row(1);state.bossLife=life;
      state.missionIndex=40;state.questRewards=[...new Set([...state.questRewards,...Array.from({length:40},(_,i)=>'mission-'+i)])];
      for(const k of ['story147','story148','story150','story152','story167'])state[k]=1;
      state.level=500;state.xp=0;state.coins=1000;state.materials=100;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}""")
    settle(t)
    S['pre'] = t.evaluate("({audit:km203AuditSave(JSON.parse(localStorage.getItem(SAVE_V32))),next:km3105Next()?.floor,cleared:km3146Cleared(),power:km3159Power(),need:KM3105_TOWER[499].power,access:km3102Access(KM3105_TOWER[499]),label:km3105TowerLabel(),xp:km3165CanXP()})")
    pre = S['pre']; check('save audit ok with 40 receipts', pre['audit']['ok'], pre)
    check('floor 500 is next after 499', pre['next'] == 500 and pre['cleared'] == 499, pre)
    if pre['power'] < pre['need']:
        check('power gate label shown', 'Güç' in pre['label'], pre)
        t.evaluate("()=>{state.upgradeAtk=Math.ceil((KM3105_TOWER[499].power-km3159Power())/2)+5;baseStats();state.player.hp=state.player.maxHp;save(false,null,true)}")
        S['preBoost'] = t.evaluate("({power:km3159Power(),label:km3105TowerLabel()})")
    check('XP closed at Sv500 before Peri', pre['xp'] is False, pre)
    t.evaluate("km3106Menu('tower')"); t.wait_for_timeout(400)
    t.locator('#km3161Jump').select_option('49'); t.wait_for_timeout(300)
    S['floorList'] = t.locator('#km3159Floors').inner_text()
    t.screenshot(path=f'{out}/kule-sayfa-50.jpg', quality=65)
    check('floor 500 listed as open big boss', 'Kat 500 ◆' in S['floorList'] and 'Açık' in S['floorList'], S['floorList'])
    t.locator('#km3106Challenge').tap()
    t.wait_for_function("km388Run?.def.floor===500&&km388Run.status==='active'&&state.enemies.length>0", timeout=20000)
    S['fight'] = t.evaluate("(()=>{const e=state.enemies[0];return {name:e.name,hp:e.maxHp,visual:e.km3111Kind,boss:!!e.boss}})()")
    t.wait_for_timeout(600); t.screenshot(path=f'{out}/kat-500-savas.jpg', quality=65)
    g0 = t.evaluate("({g:state.coins,d:state.materials,inv:state.inv.length,mail:km200Mail().length,rec:state.questRewards.slice()})")
    t.evaluate("()=>{const e=state.enemies[0];e.hp=1;state.autoBattle=true;state.manual156=false;state.paused=false}")
    t.wait_for_function("km388Run?.status==='won'", timeout=30000); t.wait_for_timeout(800)
    t.screenshot(path=f'{out}/kat-500-zafer.jpg', quality=65)
    S['won'] = t.evaluate("({reward:km388Run.reward,cleared:km3146Cleared(km388Run.snapshot),next:km3105Next(km388Run.snapshot),advance:!!document.querySelector('#km3105Advance')})")
    exit_btn = t.locator('#km388Exit:visible, #km3132Exit:visible').first; exit_btn.tap(); t.wait_for_function("!km388Run", timeout=15000)
    t.evaluate("closeModal()")
    g1 = t.evaluate("({rec:state.questRewards.slice(),g:state.coins,d:state.materials,inv:state.inv.length,mail:km200Mail().length,cleared:km3146Cleared(),label:km3105TowerLabel(),daily:km3159Daily()})")
    S['after500'] = {'before': g0, 'after': g1, 'newReceipts': [x for x in g1['rec'] if x not in g0['rec']]}
    del g0['rec'], g1['rec']
    loot = tb['f500']['loot']
    check('floor 500 reward paid once', g1['g'] - g0['g'] == loot['gold'] and g1['d'] - g0['d'] == loot['dust'] and (g1['inv'] + g1['mail']) - (g0['inv'] + g0['mail']) == 1, S['after500'])
    check('500/500 complete, no next floor', g1['cleared'] == 500 and g1['label'] == '500/500 kat tamamlandı' and S['won']['next'] is None and not S['won']['advance'], (g1, S['won']))
    check('daily tower reward capped at 10 essence', g1['daily']['amount'] == 10, g1)
    # ---- Peri ----
    settle(t)
    t.evaluate("km3124Category('hero',0)"); t.wait_for_timeout(300)
    S['heroScreen'] = t.evaluate("({xp:!!document.querySelector('.km3143xp'),role:!!document.querySelector('.km3165role'),head:document.querySelector('#modalBody h1')?.textContent,cls:document.querySelector('#modalBody section')?.className})")
    check('Peri entry button on hero screen', S['heroScreen']['role'], S['heroScreen'])
    if S['heroScreen']['role']: t.locator('.km3165role').tap()
    else: t.evaluate('km3165UI()')
    t.wait_for_timeout(300)
    t.screenshot(path=f'{out}/peri-once.jpg', quality=65)
    b0 = t.evaluate("({atk:state.player.attack,def:state.player.def,hp:state.player.maxHp,mp:state.player.maxMp})")
    t.locator('#km3165Ascend').tap(); t.wait_for_timeout(400)
    t.screenshot(path=f'{out}/peri-sonra.jpg', quality=65)
    b1 = t.evaluate("({atk:state.player.attack,def:state.player.def,hp:state.player.maxHp,mp:state.player.maxMp,peri:km3165San(state),label:km3165Label(),xp:km3165CanXP(),again:km3165Ascend()})")
    S['peri'] = {'before': b0, 'after': b1}
    check('Peri 1 via real button, +4/+2/+25/+8', b1['peri']['lv'] == 1 and (b1['atk'] - b0['atk'], b1['def'] - b0['def'], b1['hp'] - b0['hp'], b1['mp'] - b0['mp']) == (4, 2, 25, 8), S['peri'])
    check('XP reopens after Peri, no second ascension', b1['xp'] and b1['again'] is False and b1['label'] == 'Peri 1', S['peri'])
    S['periXP'] = t.evaluate("(()=>{const need=km3165Need(1),a=km3165Award(state,need+10,'xparena'),hunt=km3165Award(state,500,'hunt');baseStats();save(false,null,true);return {need,a,hunt,peri:km3165San(state),level:state.level}})()")
    px = S['periXP']; check('Peri XP levels up, hunt gives none, Sv stays 500', px['a']['levels'] == 1 and px['peri']['lv'] == 2 and px['peri']['xp'] == 10 and px['hunt']['xp'] == 0 and px['level'] == 500, px)
    snap = t.evaluate("({peri:km3165San(state),cleared:km3146Cleared(),level:state.level,atk:state.player.attack})")
    t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    S['reload'] = t.evaluate("({peri:km3165San(state),cleared:km3146Cleared(),level:state.level,atk:state.player.attack})")
    check('persist after reload', S['reload'] == snap, (snap, S['reload']))
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
