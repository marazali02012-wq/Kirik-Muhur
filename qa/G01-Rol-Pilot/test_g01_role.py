"""G01 Rol pilotu: hero screen on V16 (before) and V17 (after), Chromium touch, 320/360/393/412.
Checks: 6 stat tiles + 3 link buttons carry a loaded G01 icon; tile and button geometry unchanged vs before;
icon never overlaps tile text; buttons keep text labels, >=44px and still open their screens; no overflow, no errors.
usage: test_g01_role.py <before.html> <after.html> <seed> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
before, after, seed, out = sys.argv[1:5]; os.makedirs(out, exist_ok=True)
fx = json.load(open(seed)); K = fx['key']; A = []; R = {'sizes': {}}
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:500])
GEO = """(()=>{const r=e=>{const b=e.getBoundingClientRect();return [Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height)]};
 const tiles=[...document.querySelectorAll('#modalBody .km3127stats>div')].map(d=>{const i=d.querySelector('.km-g01-icon'),s=d.querySelector('small'),b=d.querySelector('b');
  const ir=i&&i.getBoundingClientRect(),sr=s.getBoundingClientRect(),br=b.getBoundingClientRect(),tx=document.createRange();tx.selectNodeContents(s);const t1=tx.getBoundingClientRect();tx.selectNodeContents(b);const t2=tx.getBoundingClientRect();
  return {name:s.textContent,box:r(d),icon:i?{ok:i.complete&&i.naturalWidth===128,w:Math.round(ir.width),clear:ir.right<=Math.min(t1.left,t2.left)+.5}:null}});
 const btns=['km3143Rank','km3143Costume','km3143Wing'].map(id=>{const b=document.getElementById(id),i=b.querySelector('.km-g01-icon');return {id,box:r(b),text:b.textContent.trim(),icon:i?i.complete&&i.naturalWidth===128:null}});
 const over=[...document.querySelectorAll('#modalBody *')].filter(e=>e.offsetParent&&e.getBoundingClientRect().right>innerWidth+1).length;return {tiles,btns,over}})()"""
def run(p, html, w):
    H = {320: 568, 360: 800, 393: 852, 412: 915}[w]
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': w, 'height': H}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!localStorage.getItem('__s')){localStorage.setItem(%s,%s);localStorage.setItem('__s','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); errs = []; t.on('pageerror', lambda e: errs.append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'"); t.wait_for_timeout(500)
    t.evaluate("()=>{km3156Suspend&&km3156Suspend();closeModal()}")
    t.locator('#characterBtn').tap(); t.wait_for_selector('#km3143Wing'); t.wait_for_timeout(700)
    g = t.evaluate(GEO); g['open'] = {}
    for bid, probe in (('km3143Rank', "!!document.querySelector('.km3135nav')"), ('km3143Costume', "!!document.getElementById('km3134Preview')"), ('km3143Wing', "!!document.getElementById('km3134Preview')")):
        t.locator('#characterBtn').tap() if not t.locator('#' + bid).count() else None
        t.wait_for_selector('#' + bid); t.locator('#' + bid).scroll_into_view_if_needed(); t.locator('#' + bid).tap(); t.wait_for_timeout(500)
        g['open'][bid] = t.evaluate(probe); t.evaluate("closeModal()"); t.wait_for_timeout(200); t.locator('#characterBtn').tap(); t.wait_for_timeout(500)
    g['errors'] = errs; br.close(); return g
with sync_playwright() as p:
    for w in (320, 360, 393, 412):
        b, a = run(p, before, w), run(p, after, w); R['sizes'][w] = {'before': b, 'after': a}
        check(f'{w}: 6 stat tiles each with a loaded icon', len(a['tiles']) == 6 and all(x['icon'] and x['icon']['ok'] for x in a['tiles']), a['tiles'])
        check(f'{w}: icon never overlaps tile text', all(x['icon']['clear'] for x in a['tiles'] if x['icon']), a['tiles'])
        check(f'{w}: tile geometry identical to V16', [x['box'] for x in a['tiles']] == [x['box'] for x in b['tiles']], [[x['box'] for x in b['tiles']], [x['box'] for x in a['tiles']]])
        check(f'{w}: Terfiler/Kostüm/Kanat: loaded icon, text label kept, no glyph, >=44px', all(x['icon'] and x['text'] in ('Terfiler', 'Kostüm', 'Kanat') and x['box'][3] >= 44 for x in a['btns']), a['btns'])
        check(f'{w}: button geometry identical to V16', [x['box'] for x in a['btns']] == [x['box'] for x in b['btns']], [[x['box'] for x in b['btns']], [x['box'] for x in a['btns']]])
        check(f'{w}: buttons still open their screens', all(a['open'].values()) and a['open'] == b['open'], [b['open'], a['open']])
        check(f'{w}: no horizontal overflow, no page errors', a['over'] == 0 and not a['errors'], [a['over'], a['errors']])
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
