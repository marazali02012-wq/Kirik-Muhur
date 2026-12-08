"""P0 Q01 doğal ana görev zinciri (V25) — boş profil, oyuna hiçbir değer yazılmaz.
Test yalnız oyuncunun basacağı gerçek düğmelere basar: GÖREVE BAŞLA / DEVAM ET / GELİŞİM ŞARTLARI (#trackBtn, durum 3 sn değişmemişse) ve seviye kapısında
Gelişim panelindeki GELİŞİM AVI BAŞLAT (#km3139Train). Ödül pencereleri oyunun kendisi tarafından kapanır.
Her görev geçişinde: makbuz mission-N tam bir kez, görev sırası +1, altın azalmaz. Her 3 görevde bir sayfa yeniden açılır:
görev, makbuzlar, altın, seviye birebir korunmalı; aynı görev ikinci kez ödül vermemeli.
usage: natural_chain.py <html> <width> <out> <son_gorev_indeksi> <dakika> [gun_sayisi]"""
import json, os, sys, time
from playwright.sync_api import sync_playwright
html, width, out, last, minutes = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), float(sys.argv[5]); DAYS = int(sys.argv[6]) if len(sys.argv) > 6 else 3
CLS = sys.argv[7] if len(sys.argv) > 7 else ''  # karakter oluşturmada sınıf düğmesi: guardian / scout / weaver (boş: varsayılan)
GEN = sys.argv[8] if len(sys.argv) > 8 else ''  # cinsiyet düğmesi: m / f (boş: varsayılan)
os.makedirs(out, exist_ok=True)
H = {320: 568, 360: 800, 393: 852, 412: 915}[width]
READ = """()=>({cls:state.classId,gen:state.gender,m:state.missionIndex,ph:state.questPhase,zone:state.zone,lv:state.level,xp:state.xp,c:state.coins,rc:[...state.questRewards],
  auto:!!state.autoPath,intro:!!state.introRouting,train:!!state.km3130Train,paused:!!state.paused,mode:state.mode,hp:Math.round(state.player.hp),
  modal:!$('modal').classList.contains('hidden'),title:($('modalBody').querySelector('h1,h2')?.textContent||'').trim(),rw:km325RewardOpen,
  trainBtn:$('km3139Train')?.textContent||null,track:$('trackBtn')?.textContent||'',manual:typeof km3156Manual==='function'?km3156Manual():null})"""
R = {'width': width, 'missions': [], 'reloads': [], 'actions': [], 'errors': [], 'fails': [], 'xp_runs': [], 'days': []}
def fail(msg, info=None):
    R['fails'].append({'msg': msg, 'info': info}); print('FAIL', msg, json.dumps(info, ensure_ascii=False)[:800])
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'), args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': H}, has_touch=True, is_mobile=True)
    CLK = [0]; c.add_init_script("window.__qaS=0"); c.add_init_script("(()=>{const n=Date.now.bind(Date);Date.now=()=>n()+Number(window.__qaS||0)})()")
    def next_day():  # test clock: +1 day (kept on the Python side, handed to every new document)
        CLK[0] += 86400000; c.add_init_script("window.__qaS=%d" % CLK[0]); t.evaluate("v=>{window.__qaS=v}", CLK[0])
    # kalıcı kaydı oyunun kodu çalışmadan önce yakala (yeniden açılış karşılaştırması için; oyuna yazılmaz)
    c.add_init_script("try{window.__qaRaw=localStorage.getItem('kirikMuhurQuestFlowV324Test')}catch(e){window.__qaRaw=null}")
    t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
    def boot():
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'||!!$('km329Next')", timeout=30000); t.wait_for_timeout(400)
        for _ in range(4):
            for sel in ([f'[data-pick="{CLS}"]'] if CLS else []) + ([f'[data-g="{GEN}"]'] if GEN else []):
                if t.locator(sel).count() and t.locator(sel).first.is_visible() and t.locator(sel).first.get_attribute('aria-pressed') != 'true':
                    t.locator(sel).first.tap(); t.wait_for_timeout(300)
            if t.locator('#km329Next').is_visible(): t.locator('#km329Next').tap(); t.wait_for_timeout(300)
        t.wait_for_function("state.mode==='game'", timeout=30000)
    def xp_run(btn, name):
        t.locator(btn).tap(); t.wait_for_timeout(600)
        if not t.locator('#km3132Enter').is_visible() or t.locator('#km3132Enter').is_disabled():
            t.evaluate("closeModal()"); return None
        before = t.evaluate(READ); t.locator('#km3132Enter').tap()
        t.wait_for_function("km388Run?.status==='active'", timeout=30000); t1 = time.monotonic()
        t.wait_for_function("!km388Run||km388Run.status!=='active'", timeout=240000, polling=500)
        st_ = t.evaluate("km388Run?km388Run.status:null"); t.wait_for_timeout(1800)
        for _ in range(20):
            if t.locator('#km3132Exit').is_visible(): t.locator('#km3132Exit').tap(); break
            t.wait_for_timeout(500)
        t.wait_for_timeout(800)
        if t.locator('#km3122Close').is_visible(): t.locator('#km3122Close').tap()
        else: t.evaluate("closeModal()")
        after = t.evaluate(READ)
        row = {'name': name, 'm': before['m'], 'lv0': before['lv'], 'lv1': after['lv'], 'xp0': before['xp'], 'xp1': after['xp'], 'status': st_, 'sec': round(time.monotonic() - t1, 1)}
        R['xp_runs'].append(row); print('XPRUN', json.dumps(row, ensure_ascii=False), flush=True); return row
    if last == 15:
        # Read-only observer: no combat, timing, state or progression writes.
        c.add_init_script("""window.__qaAsh=[];let signature='';setInterval(()=>{
          if(typeof state==='undefined'||state.missionIndex!==15||state.zone!=='ashpass')return;
          const a=state.enemies.filter(e=>e.boss).map(e=>({id:e.id,type:e.type,hp:e.hp,max:e.maxHp,dead:!!e.dead}));
          const s=JSON.stringify([state.questPhase,a]);
          if(a.length&&s!==signature&&window.__qaAsh.length<1000){
            signature=s;window.__qaAsh.push({phase:state.questPhase,heroHp:state.player.hp,gold:state.coins,bosses:a});
          }
        },80)""")
    boot()
    day = 1; day_start_m = None
    t0 = time.monotonic(); st = t.evaluate(READ); m0 = st['m']; mt = time.monotonic(); last_act = 0; last_sig = None; since = time.monotonic()
    while time.monotonic() - t0 < minutes * 60:
        st = t.evaluate(READ)
        if last == 15 and st['m'] == 15 and st['zone'] == 'ashpass' and not R.get('boss_capture') and t.evaluate('window.__qaAsh.some(a=>a.bosses.some(x=>!x.dead))'):
            R['boss_capture'] = True
            t.screenshot(path=f'{out}/boss.jpg', quality=75)
        if st['m'] > m0:
            prev = f'mission-{m0}'
            row = {'mission': m0, 'sec': round(time.monotonic() - mt, 1), 'lv': st['lv'], 'coins': st['c'], 'receipt': st['rc'].count(prev)}
            R['missions'].append(row); print('MISSION', json.dumps(row, ensure_ascii=False), flush=True)
            if st['rc'].count(prev) != 1 or st['m'] != m0 + 1: fail('makbuz/sıra', row)
            m0 = st['m']; mt = time.monotonic()
            if m0 > last: break
            if m0 % 3 == 0:  # reopen the page; nothing may be lost or paid twice
                t.wait_for_timeout(1500); before = t.evaluate(READ)
                t.goto('about:blank'); boot(); after = t.evaluate(READ)
                disk = t.evaluate("(()=>{try{const v=JSON.parse(window.__qaRaw);return {m:v.missionIndex,rc:v.questRewards,c:v.coins,lv:v.level}}catch(e){return null}})()")
                # 1) açılan durum = kapanışta diske yazılan kayıt (yüklemede kayıp/ekleme yok)
                idb = t.evaluate("typeof km328FromIdb!=='undefined'&&km328FromIdb")
                if idb:  # oyun daha yeni (savedAt) IndexedDB kopyasını seçti (3.28): localStorage yazısı kaybolmuş/eski olabilir
                    keep = {}; R.setdefault('idb_load', []).append({'at': m0, 'ls': disk and {k: disk[k] for k in ('m', 'c', 'lv')}, 'loaded': {k: after[k] for k in ('m', 'c', 'lv')}}); print('IDB-KOPYASI-YUKLENDI', m0, 'ls', disk and disk['c'], 'yuklenen', after['c'], flush=True)
                elif disk:  # görev/makbuz/seviye birebir; altın yalnız açılıştan sonraki av düşüşü kadar (≤60, en küçük görev ödülünden az) artabilir
                    keep = {k: (disk[k], after[k]) for k in ['m', 'rc', 'lv'] if disk[k] != after[k]}
                    if not (0 <= after['c'] - disk['c'] <= 60): keep['c'] = (disk['c'], after['c'])
                    elif after['c'] != disk['c']: R.setdefault('boot_live_gain', []).append({'at': m0, 'c': (disk['c'], after['c'])})
                else: keep = {'disk': None, 'idb': False}
                # 2) kapanış öncesi okumaya göre hiçbir şey eksilmedi (arada oyun sürmüş olabilir: av altını/XP artışı kayıp değildir)
                if before['m'] != after['m'] or before['rc'] != after['rc'][:len(before['rc'])] or after['c'] < before['c'] or after['lv'] < before['lv']:
                    keep['once'] = {k: (before[k], after[k]) for k in ['m', 'c', 'lv']}
                if before['c'] != after['c']: R.setdefault('reload_live_gain', []).append({'at': m0, 'c': (before['c'], after['c'])})
                R['reloads'].append({'at': m0, 'diff': keep}); print('RELOAD', m0, keep, flush=True)
                if keep: fail('yeniden açılışta kayıp/fark', keep)
                continue
        now = time.monotonic()
        sig = (st['m'], st['ph'], st['auto'], st['intro'], st['train'], st['modal'], st['rw'], st['track'], st['zone'])
        if sig != last_sig: last_sig, since = sig, now
        idle = now - since  # act only on a state that has stayed the same for 3 s (the game may be about to move on its own)
        if idle > 3.0 and now - last_act > 3.0:
            if st['mode'] == 'dead' and t.locator('#respawn').count():
                t.locator('#respawn').tap(); R['actions'].append({'m': st['m'], 'lv': st['lv'], 'zone': st['zone'], 'act': 'olum-yeniden-dog'}); last_act = now
                R.setdefault('deaths', []).append({'m': st['m'], 'lv': st['lv'], 'zone': st['zone'], 'track': st['track']}); print('OLUM', st['m'], st['zone'], 'Sv', st['lv'], flush=True)
            elif st['modal'] and st['trainBtn'] == 'GELİŞİM AVI BAŞLAT':
                t.locator('#km3139Train').tap(); R['actions'].append({'m': st['m'], 'lv': st['lv'], 'act': 'gelisim-avi'}); last_act = now
            elif st['modal'] and st['trainBtn'] == 'SEVİYE ŞARTI TAMAM' and not R.get('_gear_tried_' + str(st['m']) + '_' + str(st['lv'])):
                # seviye tamam, güç eksik: oyuncunun yapacağı gibi Gelişim > Ekipman güçlendir; gerçek Yükselt düğmesi
                R['_gear_tried_' + str(st['m']) + '_' + str(st['lv'])] = 1
                need = t.evaluate("(KM3130_GATES[state.missionIndex]||{}).power||0"); p0 = t.evaluate("km324Power()"); c0 = t.evaluate("state.coins")
                t.locator('#km3139Gear').tap(); t.wait_for_timeout(600); taps = 0
                for i in range(t.locator('[data-km364upslot]').count()):
                    if t.evaluate("km324Power()") >= need: break
                    t.locator('[data-km364upslot]').nth(i).tap(); t.wait_for_timeout(250)
                    while taps < 80 and t.evaluate("km324Power()") < need and t.locator('#km364UpOne').count() and t.locator('#km364UpOne').is_enabled():
                        pw = t.evaluate("km324Power()"); t.locator('#km364UpOne').tap(); t.wait_for_timeout(200); taps += 1
                        if t.evaluate("km324Power()") == pw and t.evaluate("state.coins") == c0: break
                p1 = t.evaluate("km324Power()"); c1 = t.evaluate("state.coins")
                R.setdefault('gear', []).append({'m': st['m'], 'lv': st['lv'], 'need': need, 'power': [p0, p1], 'coins': [c0, c1], 'taps': taps}); print('EKIPMAN', st['m'], 'Güç', p0, '->', p1, '/', need, 'altın', c0, '->', c1, flush=True)
                if t.locator('#km364Back').count(): t.locator('#km364Back').tap()
                last_act = time.monotonic(); mt = time.monotonic()
            elif st['modal'] and st['trainBtn'] and ('KAPALI' in st['trainBtn'] or st['trainBtn'] == 'SEVİYE ŞARTI TAMAM'):
                done = None
                for btn, name in (('#km3139XP', 'XP Zindanı'), ('#km3139XPA', 'XP Arenası')):
                    if t.locator(btn).count() and 'hak: 0/' not in (t.locator(btn).inner_text() or ''):
                        done = xp_run(btn, name)
                        if done: break
                if not done:
                    R['days'].append({'day': day, 'mission': st['m'], 'lv': st['lv']}); print('GUN-SONU', day, 'görev', st['m'], 'Sv', st['lv'], flush=True)
                    if day >= DAYS: break
                    t.evaluate("closeModal()"); next_day(); day += 1; t.goto('about:blank'); boot()
                last_act = time.monotonic(); mt = time.monotonic()
            elif st['modal'] and not st['rw'] and not st['trainBtn'] and st['mode'] != 'dead' and now - mt > 8 and t.locator('#km3122Close, #closeModal').count():
                R['actions'].append({'m': st['m'], 'act': 'pencere-kapat', 'title': st['title']}); t.locator('#km3122Close, #closeModal').first.tap(); last_act = now
            elif not st['modal'] and not st['rw'] and not (st['auto'] or st['intro'] or st['train']) and st['mode'] == 'game' and ('BAŞLA' in st['track'] or 'DEVAM' in st['track'] or 'GELİŞİM' in st['track']):
                t.locator('#trackBtn').tap(); R['actions'].append({'m': st['m'], 'lv': st['lv'], 'act': 'gorev-basla' if 'BAŞLA' in st['track'] else 'gelisim-sartlari' if 'GELİŞİM' in st['track'] else 'gorev-devam', 'ph': st['ph'], 'manual': st['manual']}); last_act = now
        if now - mt > 300:
            fail('görev 5 dk içinde ilerlemedi', st); t.screenshot(path=f'{out}/takildi-{st["m"]}.jpg', quality=70); break
        t.wait_for_timeout(250)
    R['end'] = t.evaluate(READ); R['wall_min'] = round((time.monotonic() - t0) / 60, 1)
    t.screenshot(path=f'{out}/son.jpg', quality=70)
    if last == 15:
        R['boss'] = t.evaluate('window.__qaAsh')
        if R['end']['m'] == 16:
            t.wait_for_timeout(1600)
            before = t.evaluate(READ)
            t.goto('about:blank'); boot()
            after = t.evaluate(READ)
            R['boss_reload'] = {'before': before, 'after': after}
            if after['m'] != 16 or after['rc'] != before['rc'] or after['rc'].count('mission-15') != 1 or after['c'] < before['c']:
                fail('Kül Lordu teslimi tekrar açılınca farklı', R['boss_reload'])
    br.close()
if R['errors']: fail('sayfa hatası', R['errors'][:5])
R = {k: v for k, v in R.items() if not k.startswith('_gear_tried_')}
R['classId'] = R['end'].get('cls'); R['gender'] = R['end'].get('gen')
if CLS and R['classId'] != CLS: fail('sınıf seçilemedi', [CLS, R['classId']])
if GEN and R['gender'] != GEN: fail('cinsiyet seçilemedi', [GEN, R['gender']])
R['passed'] = not R['fails'] and R['end']['m'] > last
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', 'görev', R['end']['m'], 'Sv', R['end']['lv'], R['wall_min'], 'dk'); sys.exit(0 if R['passed'] else 1)
