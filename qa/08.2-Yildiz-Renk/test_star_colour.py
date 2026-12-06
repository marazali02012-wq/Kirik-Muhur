"""08.2 star colour rule in the real game: 1 Beyaz, 2 Turuncu, 3 Kırmızı, 4 Yeşil, 5 Çok renkli;
the R tier never changes the colour. Bag cell, quality label and the fusion recipe menu must agree.
Synthetic profile (seed.json); no player save. usage: test_star_colour.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
RULE = {1: ('Beyaz', 'rgb(255, 255, 255)'), 2: ('Turuncu', 'rgb(255, 154, 69)'), 3: ('Kırmızı', 'rgb(255, 77, 89)'), 4: ('Yeşil', 'rgb(89, 228, 122)'), 5: ('Çok renkli', 'rgb(255, 255, 255)')}
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:500])
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    t.evaluate("()=>{km3156Suspend();state.level=500;state.coins=900000;state.materials=90000;baseStats();save(false,null,true)}")
    # one 5-rarity item per star, at the lowest allowed tier and at tier 24 (two R tiers, same colour expected)
    S['items'] = t.evaluate("""(()=>{const out=[];for(let n=1;n<=5;n++)for(const tier of [KM3164_STARS[n].tier,24]){const id=km332Make('helm',tier,5,n);state.inv.push(id);out.push({id,n,tier,star:km3164Star(itemdefs[id]),q:km3164Quality(itemdefs[id])})}save(false,null,true);return out})()""")
    t.locator('button:visible', has_text='ÇANTA').first.tap(); t.wait_for_timeout(600)
    S['cells'] = t.evaluate("""[...document.querySelectorAll('.km364cell[data-km-s]')].map(el=>{const cs=getComputedStyle(el);
      return {s:+el.getAttribute('data-km-s'),label:el.querySelector('small')?.textContent||'',col:cs.getPropertyValue('--km-s').trim()}})""")
    t.screenshot(path=f'{out}/canta-yildiz.jpg', quality=70)
    for it in S['items']:
        name, rgb = RULE[it['n']]
        check(f"{it['n']}★ K{it['tier']} quality '{it['q']}'", it['star'] == it['n'] and it['q'] == f"{name} {it['n']}★", it)
        cell = [c for c in S['cells'] if c['s'] == it['n'] and c['label'].startswith(f"R{it['tier']} ")]
        check(f"{it['n']}★ R{it['tier']} bag cell", cell and f"{it['n']}★" in cell[0]['label'], (it, S['cells']))
    by = {}
    for c in S['cells']: by.setdefault(c['s'], set()).add(c['col'])
    check('same star -> same colour across R tiers', len(by) == 5 and all(len(v) == 1 for v in by.values()) and len({next(iter(v)) for k, v in by.items() if k in (2, 3, 4)}) == 3, {k: list(v) for k, v in by.items()})
    t.evaluate("closeModal()")
    # fusion menu: recipe labels 5..9 -> output 1..5 stars
    t.evaluate("()=>{km3162Slot='helm';km3162Tier=24;km3162Rarity=5;km3162UI()}"); t.wait_for_timeout(400)
    S['options'] = t.evaluate("[...document.querySelectorAll('#km3162Rar option')].map(o=>[+o.value,o.textContent])")
    outs = {}
    for v in range(5, 10):
        t.select_option('#km3162Rar', str(v)); t.wait_for_timeout(250)
        outs[v] = t.evaluate("document.querySelector('.km3162altar > b').textContent")
        if v == 9: t.screenshot(path=f'{out}/fuzyon-5yildiz.jpg', quality=70)
    S['altar'] = outs
    for v, label in S['options']:
        if v >= 5:
            n = v - 4; name = RULE[n][0]
            check(f'fusion option {v} names {name} {n}★', label.startswith(f'{name} {n}★'), label)
            check(f'fusion output card {n}★ same name', f'{name} {n}★' in outs[v], outs[v])
    br.close()
check('no page errors', not R['errors'], R['errors'])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
