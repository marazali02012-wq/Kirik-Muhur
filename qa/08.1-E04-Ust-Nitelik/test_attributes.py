"""08.1 / KFS-E04: displayed advanced attributes (Kritik, Zırh kırma) have a real combat effect,
change with equipment, and stay bounded. Controlled synthetic profile. usage: <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True); fx = json.load(open(seed, encoding='utf-8'))
R = {'width': width, 'errors': []}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!localStorage.getItem(%s))localStorage.setItem(%s,%s)}catch(e){}" % (json.dumps(fx['key']), json.dumps(fx['key']), json.dumps(fx['save'])))
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    R['bounds'] = t.evaluate("""()=>{const D=(c,pi,roll)=>km215Damage(100,1,100,1,{crit:c,pierce:pi},()=>roll);return {
      none:D(0,0,0), critHit:D(10,0,0.05), critMiss:D(10,0,0.2), negCrit:D(-50,0,0), nanCrit:D(NaN,0,0), capCrit:D(999,0,0.199), capCritOver:D(999,0,0.2),
      pierce25:D(0,25,0.9), pierceOver:D(0,999,0.9), negPierce:D(0,-30,0.9), negAttack:km215Damage(-1,1,1,1,{}), huge:km215Damage(1e300,1e300,0,1,{}),
      floor:km215Damage(1,1,1000,1,{})}}""")
    b = R['bounds']
    assert b['none'] == {'damage': 65, 'crit': False} and b['critHit']['crit'] and b['critHit']['damage'] == 98 and not b['critMiss']['crit']
    assert b['negCrit'] == b['none'] == b['nanCrit'] and b['capCrit']['crit'] and not b['capCritOver']['crit']
    assert b['pierce25']['damage'] == 74 and b['pierceOver'] == b['pierce25'] and b['negPierce'] == b['none']
    assert b['negAttack'] is None and b['huge'] is None and b['floor']['damage'] == 1, b
    t.evaluate("()=>{km3156Suspend();state.level=60;state.coins=500000;state.materials=50000;baseStats();save(false,null,true)}")
    R['equip'] = t.evaluate("""()=>{const before=km215Stats(),combat0={...state.player.km215Combat};
      const tier=KM3164_STARS.findIndex((r,i)=>i>0&&r)>0?6:6;const id=km332Make('weapon',6,5,3);state.inv.push(id);save(false,null,true);
      const cmp=km237Compare(state,id);const ok=km332Equip(id);const mid=km215Stats(),combat1={...state.player.km215Combat};
      km3133Change('craft','atk1');let lv=1;for(const n of [2,3,4]){if(km3133Change('merge','atk'+(n-1)))lv=n;}
      const g=km3133Change('equip','atk'+lv,'weapon');const end=km215Stats(),combat2={...state.player.km215Combat};
      const ui=(()=>{km364Filter='items';return null})();
      return {stars:km3164Star(itemdefs[id]),before,mid,end,combat0,combat1,combat2,cmpCrit:cmp&&cmp.crit,cmpPierce:cmp&&cmp.pierce,equip:ok,gemEquip:g,gemLv:lv}}""")
    e = R['equip']
    assert e['before'] == {'crit': 0, 'pierce': 0} and e['mid']['crit'] == e['stars'] > 0 and e['combat1'] == e['mid'], e
    assert e['gemEquip'] and e['end']['pierce'] == e['gemLv'] / 2 and e['combat2'] == e['end'], e
    # the bag header shows exactly the combat values
    t.locator('button:visible', has_text='ÇANTA').first.tap(); t.wait_for_timeout(600)
    R['shown'] = t.locator('.km215attributes').inner_text()
    tr = lambda n: (('%d' % n) if float(n).is_integer() else str(n).replace('.', ','))
    R['expectedShown'] = [f"Kritik %{tr(e['end']['crit'])}", f"Zırh kırma %{tr(e['end']['pierce'])}"]
    R['shownOk'] = all(x in R['shown'] for x in R['expectedShown'])
    t.screenshot(path=f'{out}/canta-nitelik.jpg', quality=72)
    # real hit path uses the same combat object: deterministic roll through Math.random
    R['realHit'] = t.evaluate("""()=>{const r=Math.random;Math.random=()=>0;const a=km215Damage(state.player.attack,1,10,1,state.player.km215Combat);Math.random=()=>0.99;const b=km215Damage(state.player.attack,1,10,1,state.player.km215Combat);Math.random=r;return {critRoll:a,normal:b}}""")
    assert R['realHit']['critRoll']['crit'] and not R['realHit']['normal']['crit']
    assert not R['errors'], R['errors']; R['passed'] = R['shownOk']; br.close()
json.dump(R, open(f'{out}/result.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False)[:1400])
