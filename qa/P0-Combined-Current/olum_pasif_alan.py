"""P0 Q01 kök neden: dünya ölümünde 'YENİLDİN' penceresi oyuncu yoluyla kapatılıp kahraman ölü takılı kalabilir mi?
Oyuncunun erişebildiği her yol denenir: arka plana dokunma, Escape, tarayıcı geri, görünür tüm HUD düğmeleri, sayfayı kapatıp açma.
Ölüm oyunun kendi düşman vuruşuyla olur (can 1'e indirilir, yakındaki düşman vurur). usage: olum_penceresi.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']; H = {320: 568, 360: 800, 393: 852, 412: 915}[width]
R = {'width': width, 'checks': [], 'errors': []}
def check(n, ok, info=None):
    R['checks'].append([n, bool(ok), info]); print('PASS' if ok else 'FAIL', n, json.dumps(info, ensure_ascii=False)[:400])
ST = "({mode:state.mode,hp:state.player.hp,modal:!$('modal').classList.contains('hidden'),respawn:!!$('respawn'),zone:state.zone})"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': H}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    def boot():
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'||state.mode==='dead'", timeout=30000); t.wait_for_timeout(800)
    def die():
        placed = t.evaluate("""()=>{
            if(!$('modal').classList.contains('hidden'))closeModal();
            state.paused=false;state.autoBattle=false;state.autoPath=false;
            enterZone('forest',480,580);state.portalCd=120;
            const p=state.player;
            let e=state.enemies.find(x=>!x.dead&&!x.boss);
            if(state.zone!=='forest'||!e)throw Error('Expected a living forest creature, got '+state.zone);
            e.x=p.x+Math.min(20,e.range);e.y=p.y;
            const before=e.hp, attack=p.attack;
            p.attack=1;
            let hit;
            try {hit=deal(e,1)} finally {p.attack=attack}
            if(!hit||e.dead||!(e.hp<before)||!kmFieldHostile(e))
                throw Error('Real nonlethal player damage did not wake the creature');
            p.hp=1; p.def=0; e.attack=Math.max(e.attack,50);
            return {zone:state.zone,enemy:e.id,before,after:e.hp,hostile:kmFieldHostile(e)};
        }""")
        R.setdefault('death_setup', []).append(placed)
        print('CREATURE_AWAKENED',placed)
        try:
            t.wait_for_function("state.mode==='dead'", timeout=12000)
        except Exception:
            R['die_debug']=t.evaluate("({zone:state.zone,en:state.enemies.filter(x=>!x.dead).length,mode:state.mode,paused:state.paused})")
            print('DIE', R['die_debug'])
            t.screenshot(path=f'{out}/olum-failed-{width}.jpg',quality=70)
            raise
        t.wait_for_timeout(400)
    boot(); die(); s0 = t.evaluate(ST); check('olum-penceresi-acildi', s0['mode'] == 'dead' and s0['modal'] and s0['respawn'], s0)
    t.screenshot(path=f'{out}/olum-{width}.jpg', quality=70)
    tried = []
    t.mouse.click(5, 5); t.wait_for_timeout(300); tried.append(['arka-plan', t.evaluate(ST)])
    t.keyboard.press('Escape'); t.wait_for_timeout(300); tried.append(['escape', t.evaluate(ST)])
    t.evaluate("history.back()"); t.wait_for_timeout(500); tried.append(['geri', t.evaluate(ST)])
    ids = t.evaluate("[...document.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();return r.width>0&&r.height>0&&b.id!=='respawn'&&getComputedStyle(b).visibility!=='hidden'}).map(b=>b.id).filter(Boolean)")
    for i in ids:
        try:
            el = t.locator('#' + i).first
            if el.is_visible(): el.tap(timeout=1500, force=True)
        except Exception: pass
        t.wait_for_timeout(250); s = t.evaluate(ST); tried.append([i, s])
        if s['mode'] == 'dead' and not s['respawn']: break
    stuck = [x for x in tried if x[1]['mode'] == 'dead' and not x[1]['respawn']]
    revived = [x for x in tried if x[1]['mode'] != 'dead']
    check('oyuncu-yolu-ile-olu-takili-kalmaz', not stuck, stuck[:3]); R['tried'] = tried
    check('yeniden-dogmadan-dirilmez', all(x[1]['hp'] <= 0 or x[1]['zone'] == 'village' for x in revived), revived[:3])
    t.goto('about:blank'); boot(); s1 = t.evaluate(ST)
    check('kapat-ac-sonrasi-oynanabilir', (s1['mode'] == 'game' and s1['hp'] > 0) or (s1['mode'] == 'dead' and s1['respawn']), s1)
    if t.locator('#respawn').count():
        t.locator('#respawn').tap(); t.wait_for_timeout(500)
    else:
        die(); t.locator('#respawn').tap(); t.wait_for_timeout(500)
    s2 = t.evaluate(ST); check('yeniden-dog-koy', s2['mode'] == 'game' and s2['hp'] > 0 and s2['zone'] == 'village' and not s2['modal'], s2)
    check('js-hata-yok', not R['errors'], R['errors'][:3])
    R['passed'] = all(x[1] for x in R['checks']); json.dump(R, open(f'{out}/olum-{width}.json', 'w'), ensure_ascii=False, indent=1)
    print('SONUC', sum(x[1] for x in R['checks']), '/', len(R['checks'])); br.close()

