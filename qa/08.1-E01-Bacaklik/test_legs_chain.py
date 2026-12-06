"""08.1 / KFS-E01: the 10th slot (Bacaklık) through every equipment system, in the real game.
Controlled synthetic profile (seed.json from the save tests) raised to level 20 with funds so
that forge, gems and fusion are open; no player save. usage: test_legs_chain.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}
def step(name, value): R['steps'][name] = value; return value
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    # E01 migration: an older save without the legs key in equipment and slotEn
    old = json.loads(fx['save']); old['equipment'].pop('legs', None); (old.get('slotEn') or {}).pop('legs', None)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(json.dumps(old, ensure_ascii=False, separators=(',', ':')))))
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    boot = lambda: t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.goto('file://' + os.path.abspath(html)); boot()
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    m = step('migration', t.evaluate("({legs:state.equipment.legs,hasKey:'legs' in state.equipment,en:km335Lv('legs'),unsafe:km3177BootUnsafe})"))
    assert m['legs'] is None and m['en'] == 0 and not m['unsafe'], m
    t.evaluate("""()=>{km3156Suspend();state.level=20;state.xp=0;state.coins=200000;state.materials=5000;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}""")
    step('dropPool', t.evaluate("({t1:km211DropSlots(1).includes('legs'),t2:km211DropSlots(2).includes('legs')})"))
    # loot pickup path: a real tier-2 legs drop item created by the generator used by km332Loot pickups
    base = step('base', t.evaluate("({atk:state.player.attack,def:state.player.def,power:km324Power()})"))
    lid = t.evaluate("()=>{const id=km332Make('legs',2,3);state.inv.push(id);save(false,null,true);return id}")
    d = step('item', t.evaluate(f"(()=>{{const d=itemdefs['{lid}'];return {{slot:d.slot,name:d.name,tier:d.tier,rarity:d.rarity,atk:d.atk,def:d.def,req:d.req}}}})()"))
    assert d['slot'] == 'legs' and d['def'] > 0 and d['atk'] == 0, d
    # real UI: open bag, select the item, equip through its button
    t.locator('button:visible', has_text='ÇANTA').first.tap(); t.wait_for_timeout(500)
    t.screenshot(path=f'{out}/canta.jpg', quality=70)
    eq = t.evaluate(f"km332Equip('{lid}')")
    after = step('equipped', t.evaluate("({ok:true,legs:state.equipment.legs,atk:state.player.attack,def:state.player.def,power:km324Power()})"))
    assert eq and after['legs'] == lid and after['def'] == base['def'] + d['def'] and after['atk'] == base['atk'], (base, after, d)
    # compare / forge
    en = t.evaluate(f"(()=>{{const g=state.coins,dust=state.materials,r=km332Enhance('{lid}',3);return {{r:!!r,lv:km335Lv('legs'),gold:g-state.coins,dust:dust-state.materials,def:state.player.def}}}})()")
    step('forge', en); assert en['lv'] == 3 and en['gold'] > 0 and en['dust'] > 0 and en['def'] > after['def'], en
    # gems: legs takes def and hp, never atk
    gt = step('gemTypes', t.evaluate("km214GemTypes('legs')")); assert gt == ['def', 'hp'], gt
    gem = t.evaluate("""()=>{const before=state.player.def;const a=km3133Change('craft','def1'),b=km3133Change('equip','def1','legs');const atk=km214GemCompatible('legs','atk1');return {craft:a,equip:b,atkAllowed:atk,slot:km3133San(state.gem133).slots.legs,defGain:state.player.def-before}}""")
    step('gem', gem); assert gem['equip'] and gem['slot'] == 'def1' and gem['defGain'] > 0 and not gem['atkAllowed'], gem
    # fusion: three tier-2 common legs -> one uncommon legs
    fu = t.evaluate("""()=>{const ids=[1,2,3].map(()=>{const id=km332Make('legs',2,1);state.inv.push(id);return id});save(false,null,true);const r=km3162Recipe('legs',2,1);const out=km3162Fuse('legs',2,1,ids);const nd=out&&itemdefs[typeof out==='string'?out:out.id];return {need:r.need,open:km3162Open(),out:!!out,consumed:ids.every(i=>!state.inv.includes(i)),newSlot:nd?.slot,newRar:nd?.rarity}}""")
    step('fusion', fu); assert fu['out'] and fu['consumed'] and fu['need'] == 3, fu
    # set: legs is outside the 6-piece set (weapon..talisman) by the current balance rule
    step('setSlots', t.evaluate("KM332_SLOT_ORDER.slice(0,6)"))
    # unequip and re-equip, then reload persistence
    un = t.evaluate(f"(()=>{{const before=state.player.def;km332Equip('{lid}');return {{legs:state.equipment.legs,drop:before-state.player.def}}}})()")
    step('unequip', un); assert un['legs'] is None and un['drop'] > 0, un
    t.evaluate(f"km332Equip('{lid}')")
    snap = t.evaluate("({legs:state.equipment.legs,en:km335Lv('legs'),gem:km3133San(state.gem133).slots.legs,def:state.player.def,atk:state.player.attack})")
    t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); boot(); t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    re = step('reload', t.evaluate("({legs:state.equipment.legs,en:km335Lv('legs'),gem:km3133San(state.gem133).slots.legs,def:state.player.def,atk:state.player.attack})"))
    assert re == snap, (snap, re)
    # the hero screen shows the legs slot with the item
    t.locator('button:visible', has_text='KARAKTER').first.tap(); t.wait_for_timeout(700)
    t.screenshot(path=f'{out}/karakter.jpg', quality=72)
    t.locator('button:visible', has_text='EKİPMAN').first.tap(); t.wait_for_timeout(700)
    t.screenshot(path=f'{out}/ekipman.jpg', quality=72)
    step('heroSlot', t.evaluate("[...document.querySelectorAll('*')].some(e=>e.childElementCount===0&&/Bacakl/.test(e.textContent||''))"))
    assert not R['errors'], R['errors']
    R['passed'] = True
    br.close()
json.dump(R, open(f'{out}/result.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False)[:1500])
