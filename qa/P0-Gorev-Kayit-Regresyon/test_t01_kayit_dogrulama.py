"""P0 satır 28 / T01 — açılışta kayıt tipi ve teslim zinciri doğrulaması (V25 gerçek açılış yolu).
Her bozuk varyant: oyun dünyaya girmez (Başla kapalı), ham kayıt anahtarı bayt bayt aynı kalır, _eksikYedek alınır, ilerleme uydurulmaz.
Zararsız varyantlar (kesirli seviye, tekrar eden makbuz) temizlenerek yüklenir. Bilinmeyen/prototip bölge kimlikleri reddedilir.
YENİ MACERA OLUŞTUR'dan sonra bile yedek korunur. usage: test_t01_kayit_dogrulama.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']; base = json.loads(fx['save'])
H = {320: 568, 360: 800, 393: 852, 412: 915}[width]
R = {'width': width, 'checks': [], 'errors': []}
def check(n, ok, info=None):
    R['checks'].append([n, bool(ok), info]); print('PASS' if ok else 'FAIL', n, json.dumps(info, ensure_ascii=False)[:300])
def var(**kw):
    d = dict(base); d.update(kw); return json.dumps(d, ensure_ascii=False)
rc = list(base['questRewards'])
BAD = {'gorev-metin': var(missionIndex=str(base['missionIndex'])), 'gorev-bool': var(missionIndex=True),
       'seviye-sonsuz': json.dumps(base, ensure_ascii=False).replace('"level": %d' % base['level'], '"level": 1e999', 1).replace('"level":%d' % base['level'], '"level":1e999', 1),
       'seviye-negatif': var(level=-4), 'altin-negatif': var(coins=-500), 'altin-metin': var(coins=str(base['coins'])),
       'gorev-ileri': var(missionIndex=9999), 'teslim-boslugu': var(questRewards=[x for x in rc if x != 'mission-3'])}
OK = {'seviye-kesirli': (var(level=3.5), {'lv': 3}), 'makbuz-tekrar': (var(questRewards=[rc[0], rc[0]] + rc), {'rc': len(rc)})}
assert '1e999' in BAD['seviye-sonsuz']
ST = "({issue:typeof km325LoadIssue!=='undefined'?km325LoadIssue:null,mode:state.mode,mi:state.missionIndex,lv:state.level,c:state.coins,rc:state.questRewards.length,dup:state.questRewards.length-new Set(state.questRewards).size,start:!!$('km3114Start')&&!$('km3114Start').disabled})"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    def open_with(raw, tag):
        c = br.new_context(viewport={'width': width, 'height': H}, has_touch=True, is_mobile=True)
        c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(raw)))
        t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(tag + ': ' + str(e)))
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000); t.wait_for_timeout(600)
        return c, t
    for name, raw in BAD.items():
        c, t = open_with(raw, name); s = t.evaluate(ST)
        keep = t.evaluate("([k,r])=>({raw:localStorage.getItem(k)===r,yedek:localStorage.getItem(k+'_eksikYedek')===r})", [K, raw])
        chain = name in ('gorev-ileri', 'teslim-boslugu')  # km3177Block yolu: yedek anahtarı yok ama 'yeni macera' da sunulmaz
        newbtn = t.locator('#km3115New').count() > 0 and t.locator('#km3115New').is_visible()
        check('ret-' + name, bool(s['issue']) and not s['start'] and s['mode'] != 'game' and keep['raw'] and (keep['yedek'] or (chain and not newbtn)), {**s, **keep, 'yeniMaceraDugmesi': newbtn})
        if chain and name == 'teslim-boslugu':  # kayıtsız inceleme: oynansa ve kayıt denense de ham kayıt değişmez
            t.locator('#km220Preview').tap(); t.wait_for_timeout(1200)
            t.evaluate("()=>{try{state.coins+=777;save();save(false,null,true)}catch(e){}}"); t.wait_for_timeout(500)
            t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000); t.wait_for_timeout(500)
            k3 = t.evaluate("([k,r])=>({raw:localStorage.getItem(k)===r,issue:km325LoadIssue})", [K, raw])
            check('kayitsiz-inceleme-ham-kaydi-ezmez', k3['raw'] and bool(k3['issue']), k3)
            if width == 393: t.screenshot(path=f'{out}/t01-teslim-boslugu-{width}.jpg', quality=70)
        if name == 'gorev-metin':
            t.screenshot(path=f'{out}/t01-bozuk-{width}.jpg', quality=70)
            t.locator('#km3115New').tap(); t.wait_for_timeout(800)
            if t.locator('#km3115New').count() and t.locator('#km3115New').is_visible(): t.locator('#km3115New').tap(); t.wait_for_timeout(800)
            k2 = t.evaluate("([k,r])=>({yedek:localStorage.getItem(k+'_eksikYedek')===r,mode:state.mode})", [K, raw])
            check('yeni-macera-sonrasi-yedek-korunur', k2['yedek'], k2)
        c.close()
    for name, (raw, exp) in OK.items():
        c, t = open_with(raw, name); t.locator('#km3114Start').tap(); t.wait_for_timeout(800); s = t.evaluate(ST)
        check('temizle-yukle-' + name, s['mode'] == 'game' and s['mi'] == base['missionIndex'] and s['dup'] == 0 and all(s[k] == v for k, v in exp.items()), s)
        c.close()
    c, t = open_with(fx['save'], 'bolge'); t.locator('#km3114Start').tap(); t.wait_for_timeout(500)
    z = t.evaluate("['unknown-test-zone','__proto__','constructor','toString',''].map(k=>km326Unlocked(k))")
    check('bilinmeyen-bolge-reddi', not any(z), z); c.close()
    check('js-hata-yok', not R['errors'], R['errors'][:3])
    R['passed'] = all(x[1] for x in R['checks']); json.dump(R, open(f'{out}/t01-{width}.json', 'w'), ensure_ascii=False, indent=1)
    print('SONUC', sum(x[1] for x in R['checks']), '/', len(R['checks'])); br.close()
