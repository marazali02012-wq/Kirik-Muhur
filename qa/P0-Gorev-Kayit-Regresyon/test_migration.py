"""P0 satır 27 — sürüm göçü ve yeni oyunda eski kaydın canlanmaması. Oyunun kendi yükleme yolu (km325ReadKey sırası) kullanılır.
 M1 Yalnız eski anahtar (her biri ayrı: V323, V32, Step3) -> açılışta aynı ilerleme (görev, altın, makbuz) yüklenir; ilk kayıtta güncel anahtara yazılır;
    eski anahtar silinmez/değişmez (yedek korunur); yeniden açılışta güncel anahtardan aynı ilerleme, makbuz tekrarı yok.
 M2 Güncel ve eski anahtar birlikte -> güncel kazanır (eski, daha ileri görünse bile canlanmaz).
 M3 Yeni oyun niyeti (kirikMuhurV324Fresh=1) + yalnız eski anahtar -> eski kayıt canlanmaz, yeni oyun.
 M4 Bozuk eski anahtar -> oyun çökmeden açılır, ham kayıt silinmez.
usage: test_migration.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']; SV = json.loads(fx['save'])
H = {320: 568, 360: 800, 393: 852, 412: 915}[width]
R = {'width': width, 'checks': [], 'errors': []}
def check(n, ok, info=None):
    R['checks'].append([n, bool(ok), info]); print('PASS' if ok else 'FAIL', n, json.dumps(info, ensure_ascii=False)[:500])
SUM = "({m:state.missionIndex,c:state.coins,lv:state.level,rc:state.questRewards.length,dup:state.questRewards.length-new Set(state.questRewards).size,mode:state.mode})"
LEG = ['kirikMuhurQuestFlowV323Test', 'kirikMuhurQuestFlowV32', 'kirikMuhurStep3TestV1']
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    def case(storage, tag):
        c = br.new_context(viewport={'width': width, 'height': H}, has_touch=True, is_mobile=True)
        c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){const s=%s;for(const k in s)localStorage.setItem(k,s[k]);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % json.dumps(storage))
        t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(tag + ': ' + str(e)))
        def boot():
            t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
            if t.locator('#km3114Start').count(): t.locator('#km3114Start').tap()
            t.wait_for_function("state.mode==='game'||state.mode==='select'", timeout=30000); t.wait_for_timeout(600)
        return c, t, boot
    def ls(t, k): return t.evaluate("k=>localStorage.getItem(k)", k)
    exp = {'m': SV['missionIndex'], 'c': SV['coins'], 'rc': len(SV['questRewards'])}
    for leg in LEG:  # M1
        raw = fx['save']; c, t, boot = case({leg: raw}, 'M1-' + leg); boot()
        s1 = t.evaluate(SUM); t.evaluate("km390Checkpoint&&km390Checkpoint()"); t.wait_for_timeout(400)
        cur = json.loads(ls(t, K) or 'null')
        check('M1-eski-yuklendi-' + leg, s1['m'] == exp['m'] and s1['c'] == exp['c'] and s1['rc'] == exp['rc'] and s1['dup'] == 0, s1)
        check('M1-guncel-anahtara-yazildi-' + leg, bool(cur) and cur['missionIndex'] == exp['m'] and cur['coins'] == exp['c'], cur and {'m': cur['missionIndex'], 'c': cur['coins']})
        check('M1-eski-anahtar-korundu-' + leg, ls(t, leg) == raw, None)
        t.goto('about:blank'); boot(); s2 = t.evaluate(SUM)
        check('M1-yeniden-acilis-' + leg, {k: s2[k] for k in exp} == exp and s2['dup'] == 0, s2)
        if leg == LEG[0]: t.screenshot(path=f'{out}/goc-{width}.jpg', quality=70)
        c.close()
    adv = dict(SV, missionIndex=SV['missionIndex'] + 5, coins=SV['coins'] + 99999)  # M2
    c, t, boot = case({K: fx['save'], LEG[0]: json.dumps(adv)}, 'M2'); boot(); s = t.evaluate(SUM)
    check('M2-guncel-kazanir', s['m'] == exp['m'] and s['c'] == exp['c'], s); c.close()
    c, t, boot = case({'kirikMuhurV324Fresh': '1', LEG[0]: fx['save']}, 'M3'); boot(); s = t.evaluate(SUM)  # M3
    check('M3-yeni-oyunda-eski-canlanmaz', s['mode'] == 'select' and s['m'] == 0 and s['c'] != exp['c'] and s['rc'] == 0, s); c.close()
    c, t, boot = case({LEG[0]: '{"missionIndex":3,"coins":'}, 'M4'); t.goto('file://' + os.path.abspath(html))  # M4
    t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000); t.wait_for_timeout(800)
    s = t.evaluate("k=>({raw:localStorage.getItem(k),issue:typeof km325LoadIssue!=='undefined'?km325LoadIssue:null,mode:state.mode,m:state.missionIndex})", LEG[0])
    check('M4-bozuk-eski-cokmez-ham-korunur', s['raw'] == '{"missionIndex":3,"coins":' and s['m'] != 3, s); c.close()
    check('js-hata-yok', not R['errors'], R['errors'][:3])
    R['passed'] = all(x[1] for x in R['checks']); json.dump(R, open(f'{out}/goc-{width}.json', 'w'), ensure_ascii=False, indent=1)
    print('SONUC', sum(x[1] for x in R['checks']), '/', len(R['checks'])); br.close()
