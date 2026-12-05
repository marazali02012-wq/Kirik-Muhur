"""08.1 material table FACT CHECK, in the real game.

Every source and use written in km213Resource for gold, dust, boss tickets, reset cards and fate
materials is exercised through the game's own producer or consumer function, and the wallet delta
is measured. Controlled synthetic profile (seed.json from the save tests), raised so that the
systems are open; no player save. usage: test_material_ledger.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}
W = "({g:state.coins,d:state.materials})"
def close_reward(t):
    for _ in range(5):
        if not t.evaluate('km325RewardOpen'): return
        t.locator('#km325RewardOk').tap(); t.wait_for_timeout(250)
def delta(t, expr):
    close_reward(t)
    return t.evaluate(f"()=>{{const a={W};const r=({expr});const b={W};return {{r:r===undefined?null:(typeof r==='object'?!!r:r),g:b.g-a.g,d:b.d-a.d}}}}")
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    t.evaluate("""()=>{km3156Suspend();state.level=40;state.xp=0;state.coins=500000;state.materials=50000;
      state.petOpen=true;state.mountOpen=true;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}""")
    S = R['steps']
    # --- gold / dust SOURCES ---
    S['hunt'] = delta(t, "(()=>{state.enemies=enemiesFor('forest');const e=state.enemies.find(e=>!e.dead&&!e.boss&&!KM326_CREATURES[e.type]?.story);if(!e)return 'no-enemy';killEnemy(e);return KM326_CREATURES[e.type].coin})()")
    S['worldLoot'] = delta(t, "(()=>{const d={id:'qa',x:state.player.x,y:state.player.y,type:'coins',taken:false};state.drops.push(d);return km228PickWorldResource(d)})()")
    S['smelt'] = delta(t, "(()=>{const id=km332Make('helm',1,1);state.inv.push(id);save(false,null,true);return km332Smelt(id)})()")
    S['quest'] = delta(t, "questAward('qa-material-ledger',25,0,2)")
    S['bossWin'] = delta(t, "(()=>{const run={def:KM3105_TOWER[0],status:'won',snapshot:state};const r=km3107Grant(run);save(false,null,true);return r})()")
    S['event'] = delta(t, "km3131Claim('login')")
    t.evaluate("(()=>{for(const k of ['weapon','armor']){if(!state.equipment[k]){const id=km332Make(k,1,1);state.inv.push(id);km332Equip(id)}km332Enhance(state.equipment[k],3)}})()")
    S['growth'] = delta(t, "km3142Claim('gear3')")
    # --- gold / dust USES ---
    S['forge'] = delta(t, "km332Enhance(state.equipment.weapon,1)")
    S['gemCraft'] = delta(t, "km3133Change('craft','atk1')")
    S['fusion'] = delta(t, "(()=>{const ids=[1,2,3].map(()=>{const id=km332Make('boots',1,1);state.inv.push(id);return id});save(false,null,true);return km3162Fuse('boots',1,1,ids)})()")
    S['skill'] = delta(t, "km333Up('s1')")
    S['pet'] = delta(t, "km334PetUp('pet')")
    S['mount'] = delta(t, "km334PetUp('mount')")
    S['costume'] = delta(t, "km3134Change('costume','unlock','traveler')")
    # boss life so that tower floor 1 and both fate bosses count; story receipts for İlahi Mühür / Ruh Donanımı
    t.evaluate("""()=>{const row=(w)=>({day:0,used:0,readyAt:0,lastAt:0,wins:w});const life={...km3101San(state.bossLife)};
      for(let i=0;i<5;i++)life[KM3105_TOWER[i].id]=row(1);life.ash_elite=row(3);life.world_colossus=row(3);state.bossLife=life;state.spirit151={wins:{ash_elite:3,world_colossus:3},lv:[1,1,1,1],worn:[false,false,false,false]};
      state.missionIndex=40;state.questRewards=[...new Set([...state.questRewards,...Array.from({length:40},(_,i)=>'mission-'+i)])];
      baseStats();if(!save(false,null,true))throw Error('save')}""")
    S['open'] = t.evaluate("({tower:km3146Cleared(),divine:km3148Unlocked(),spirit:km3151Open(),slots:km3146Slots()})")
    S['fateUp'] = delta(t, "(()=>{km3146Change('equip',0,0);return km3146Change('up',0)})()")
    S['divine'] = delta(t, "km3148Upgrade()")
    S['spirit'] = delta(t, "km3151Change(0,'upgrade')")
    # --- fate materials ---
    close_reward(t)
    f0 = S['fate0'] = t.evaluate("km3158Resources()")
    S['melt'] = t.evaluate("(()=>{const r=km3158Craft('melt',0);return {r,after:km3158Resources()}})()")
    S['daily'] = t.evaluate("(()=>{const r=km3159Claim();return {r,after:km3158Resources()}})()")
    S['fuse'] = t.evaluate("(()=>{const r=km3158Craft('fuse');return {r,after:km3158Resources(),stone:km3146San().lv[5]}})()")
    # --- boss ticket and reset card ---
    close_reward(t)
    S['ticket'] = t.evaluate("""(()=>{const def={kind:'individual'},w0=km3103Wallet(state),s=km3103Spend(def,state);const g=km3103Gift(def,{...state,bossWallet:s},Date.now()+1);const g2=km3103Gift(def,{...state,bossWallet:g},Date.now()+2);
      const e=km3103Spend({kind:'elite'},state);return {start:w0.tickets,afterEntry:s.tickets,cardsAfterWin:g.cards,cardsSecondWin:g2.cards,eliteTickets:e.tickets,daily:KM3103_DAILY_TICKETS,cost:KM3103_COST}})()""")
    S['gemSource'] = t.evaluate("['atk1','atk2','def3','hp1'].map(id=>km213Resource(id).source)")
    S['rows'] = t.evaluate("km212MaterialRows().filter(r=>!/^(atk|def|hp)\\d/.test(r.id)).map(r=>({id:r.id,n:r.n,source:r.source,use:r.use}))")
    # UI: bag -> material tab
    close_reward(t)
    t.locator('button:visible', has_text='ÇANTA').first.tap(); t.wait_for_timeout(500)
    t.locator('[data-km364filter="materials"]').tap(); t.wait_for_timeout(500)
    t.screenshot(path=f'{out}/malzeme.jpg', quality=72)
    S['ui'] = t.evaluate("""(()=>{const box=document.querySelector('.km212materials');const r=[...document.querySelectorAll('.km212mat')].map(e=>{const b=e.getBoundingClientRect();return {w:e.scrollWidth>e.clientWidth+1,right:b.right}});
      return {text:box?.innerText.slice(0,900),overflow:r.filter(x=>x.w||x.right>innerWidth+1).length,count:r.length}})()""")
    br.close()
A = []
def check(name, ok):
    A.append((name, bool(ok)))
for k in ['hunt', 'worldLoot', 'smelt', 'quest', 'bossWin', 'event', 'growth']:
    v = S[k]; check('source:' + k, v['r'] not in (False, None, 'no-enemy') and v['g'] >= 0 and v['d'] >= 0 and v['g'] + v['d'] > 0)
for k in ['forge', 'gemCraft', 'fusion', 'skill', 'pet', 'mount', 'costume', 'fateUp', 'divine', 'spirit']:
    v = S[k]; check('use:' + k, v['r'] not in (False, None) and v['g'] < 0 and v['d'] < 0)
check('hunt gold only', S['hunt']['d'] == 0); check('world loot dust only', S['worldLoot'] == {'r': True, 'g': 0, 'd': 1})
check('melt 1 stone -> 1 essence', S['melt']['r'] and S['melt']['after']['stock'][0] == S['fate0']['stock'][0] - 1 and S['melt']['after']['essence'] == S['fate0']['essence'] + 1)
check('daily tower gives essence', S['daily']['r'] and S['daily']['after']['essence'] > S['melt']['after']['essence'])
fz = S['fuse']; check('fuse uses 1+1 stones and 2 essence', fz['r'] and fz['stone'] == 1 and fz['after']['essence'] == S['daily']['after']['essence'] - 2 and fz['after']['stock'] == [x - 1 for x in S['daily']['after']['stock']])
tk = S['ticket']; check('ticket 6/day, 2 per personal entry, elite free', tk['start'] == 6 and tk['afterEntry'] == 4 and tk['eliteTickets'] == tk['start'])
check('reset card once per day', tk['cardsAfterWin'] == 1 and tk['cardsSecondWin'] == 1)
check('gem source', S['gemSource'][0].startswith('Mücevher üretimi: 60 altın + 6 ruh tozu') and S['gemSource'][1] == 'Mücevher birleştirme: 3 × Yakut 1')
rows = {r['id']: r for r in S['rows']}
for word in ['Boss ve kule zaferi', 'Etkinlik ve gelişim ödülü']:
    check('text source ' + word, word in rows['gold']['source'] and word in rows['dust']['source'])
for word in ['beceri', 'pet/binek', 'kostüm/kanat', 'kader', 'İlahi Mühür', 'Ruh Donanımı']:
    check('text use ' + word, word in rows['gold']['use'] and word in rows['dust']['use'])
check('no horizontal overflow', S['ui']['overflow'] == 0 and S['ui']['count'] >= 7)
check('no page errors', not R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('errors', R['errors']); print('FAILED', [n for n, ok in A if not ok]); print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A))
sys.exit(0 if R['passed'] else 1)
