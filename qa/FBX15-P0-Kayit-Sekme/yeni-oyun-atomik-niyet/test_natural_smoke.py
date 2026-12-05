"""Natural-time smoke: real character creation, first automatic quest for 75 s, save mirror,
reload, and the real Settings > New Game flow. No time acceleration. usage: test_natural_smoke.py <html> <width> <outdir>"""
import json, os, sys, time
from playwright.sync_api import sync_playwright
html, width, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
os.makedirs(out, exist_ok=True)
uri = 'file://' + os.path.abspath(html)
K = 'kirikMuhurQuestFlowV324Test'; R = K + '.sifirlamaNiyeti'
disk = """async()=>await new Promise(ok=>{const q=indexedDB.open('kirikMuhurKayit',1);q.onsuccess=()=>{const d=q.result,t=d.transaction('kayit','readonly'),o=t.objectStore('kayit'),a=o.get('%s'),b=o.get('%s');t.oncomplete=()=>{d.close();ok({same:a.result===localStorage.getItem('%s'),idb:!!a.result,intent:b.result!==undefined})}}})""" % (K, R, K)
res = {'width': width, 'errors': []}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    t = ctx.new_page(); t.on('pageerror', lambda e: res['errors'].append(str(e)))
    t.goto(uri); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap()
    t.locator('button:visible', has_text='SONRAKİ ADIM').tap(); t.locator('button:visible', has_text='SONRAKİ ADIM').tap()
    t.locator('input:visible').first.fill('Duman'); t.locator('button:visible', has_text='MACERAYA BAŞLA').tap()
    t.wait_for_function("state.mode==='game'")
    t0 = time.time(); fps = t.evaluate("()=>new Promise(r=>{let n=0,s=performance.now();const f=()=>{n++;if(performance.now()-s<5000)requestAnimationFrame(f);else r(n/5)};requestAnimationFrame(f)})")
    res['headlessFps5s'] = fps
    t.wait_for_timeout(70000)
    res['after75s'] = t.evaluate("({mission:state.missionIndex,coins:state.coins,xp:state.xp,level:state.level,zone:state.zone,hp:state.player?.hp})")
    t.screenshot(path=f'{out}/oyun-75sn.jpg', quality=70)
    t.wait_for_function("(" + disk + ")().then(d=>d.same&&d.idb&&!d.intent)", timeout=15000)
    res['diskAfterPlay'] = t.evaluate(disk)
    t.reload(); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    res['afterReload'] = t.evaluate("({mission:state.missionIndex,coins:state.coins})")
    t.locator('.playerPortrait').tap(); t.locator('#restartBtn').wait_for()
    t.screenshot(path=f'{out}/ayarlar-yeni-oyun.jpg', quality=70)
    t.once('dialog', lambda d: d.accept())
    with t.expect_navigation(wait_until='domcontentloaded'):
        t.locator('#restartBtn').tap()
    t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.wait_for_timeout(800)
    res['afterReset'] = t.evaluate(disk); res['mode'] = t.evaluate('state.mode')
    res['local'] = t.evaluate(f"localStorage.getItem('{K}')")
    t.screenshot(path=f'{out}/yeni-oyun-sonrasi.jpg', quality=70)
    br.close()
res['ok'] = (not res['errors'] and res['afterReload']['mission'] == res['after75s']['mission']
             and res['afterReload']['coins'] == res['after75s']['coins'] and res['local'] is None
             and not res['afterReset']['idb'] and not res['afterReset']['intent'] and res['mode'] == 'select')
json.dump(res, open(f'{out}/result.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
