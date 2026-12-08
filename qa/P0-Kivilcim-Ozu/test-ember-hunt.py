"""Natural Kıvılcım Özü hunt: untouched profile, real touch inputs, no clock or save injection."""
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
    CLK = [0]  # this scenario never changes the game clock
    def next_day():
        raise AssertionError('No simulated day changes allowed')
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
    boot()
    day = 1; day_start_m = None
    t0 = time.monotonic(); st = t.evaluate(READ); m0 = st['m']; mt = time.monotonic(); last_act = 0; last_sig = None; since = time.monotonic()
    while time.monotonic() - t0 < minutes * 60:
        st = t.evaluate(READ)
        if st['m'] > m0:
            prev = f'mission-{m0}'
            row = {'mission': m0, 'sec': round(time.monotonic() - mt, 1), 'lv': st['lv'], 'coins': st['c'], 'receipt': st['rc'].count(prev)}
            R['missions'].append(row); print('MISSION', json.dumps(row, ensure_ascii=False), flush=True)
            if st['rc'].count(prev) != 1 or st['m'] != m0 + 1: fail('makbuz/sıra', row)
            m0 = st['m']; mt = time.monotonic()
            if m0 == last:
                R['locked_before'] = t.evaluate("km327Status(KM327_SIDE.find(q=>q.id==='ember'))")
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
    assert last==10 and not R['fails'] and R['locked_before']=='locked',R
    assert [m['mission'] for m in R['missions']]==list(range(11)) and all(m['receipt']==1 for m in R['missions']),R
    def side():
        return t.evaluate("""()=>({st:state.sq?.ember||null,other:state.sq?.ashPatrol||null,track:state.km3125Side,zone:state.zone,mode:state.mode,m:state.missionIndex,gold:state.coins,totalXp:KM29_CUM[state.level]+state.xp,mat:state.materials,rw:km325RewardOpen ? window.__km325LastReward?.id:null,receipt:state.questRewards.filter(r=>r==='side327-ember').length,native:kmP0RewardConfirmed.has('side327-ember'),manual:km3156Manual(),status:km327Status(KM327_SIDE.find(q=>q.id==='ember'))})""")
    def log(k,d,screenshot=False):
        R.setdefault('hunt',{})[k]=d
        with open(f'{out}/interim.json','w',encoding='utf-8') as f:json.dump(R,f,ensure_ascii=False,indent=1)
        print('EMBER',k,d,flush=True)
        if screenshot:t.screenshot(path=f'{out}/{k}.jpg',quality=85)
    def dismiss():
        for _ in range(15):
            if t.locator('#km325RewardOk').is_visible():t.locator('#km325RewardOk').tap()
            t.wait_for_timeout(160)
        if not t.evaluate("$('modal').classList.contains('hidden')"):
            for sel in ('#km3122Close','#closeModal'):
                if t.locator(sel).is_visible():t.locator(sel).tap();break
    def select():
        if t.locator('#km188More').is_visible():t.locator('#km188More').tap()
        t.locator('#km329Side').tap(timeout=12000)
        t.locator('[data-sq-route="ember"]').tap(timeout=12000)
    def until(tag,pred,limit=180):
        end=time.monotonic()+limit
        while time.monotonic()<end:
            d=side()
            assert not d['other'] and d['receipt']<=1,(tag,d)
            if pred(d):return d
            if d['mode']=='dead' and t.locator('#respawn').is_visible():t.locator('#respawn').tap()
            if t.locator('#km325RewardOk').is_visible():
                assert d['rw']!='side327-ember',(tag,d)
                t.locator('#km325RewardOk').tap()
            t.wait_for_timeout(100)
        log('timeout-'+tag,side(),True)
        raise AssertionError((tag,side()))
    dismiss()
    d=side();log('baslangic',d)
    assert d['m']>=11 and d['status']=='available' and d['st'] is None and d['receipt']==0,d
    select()
    d=until('kabul',lambda d:d['st']=={'st':'active','n':0})
    assert d['zone']=='ashpass' and d['track']=='ember' and d['receipt']==0,d
    log('kabul',d,True)
    until('ara-av',lambda d:d['st']=={'st':'active','n':1})
    t.locator('#trackBtn').tap(timeout=8000)
    t.wait_for_function('km3156Manual()',timeout=8000)
    mid=side();assert mid['st']=={'st':'active','n':1} and mid['zone']=='ashpass' and mid['receipt']==0,mid
    log('ara-av',mid,True)
    t.goto('about:blank');boot()
    re=side();log('ara-acilis',re,True)
    assert re['st']==mid['st'] and re['receipt']==0 and re['manual'] and re['track']=='ember',re
    if t.locator('#trackBtn').is_visible() and 'DEVAM' in t.locator('#trackBtn').inner_text():t.locator('#trackBtn').tap()
    else:select()
    paid=until('odul',lambda d:d['rw']=='side327-ember')
    values=t.locator('#km325RewardGrid .rewardTile').evaluate_all("(els)=>Object.fromEntries(els.map(e=>[e.querySelector('small').textContent,e.querySelector('b').textContent]))")
    native=t.evaluate("(({coin,xp,mat,npcId})=>({coin,xp,mat,npcId}))(window.__km325LastReward)")
    assert paid['zone']=='ashpass' and paid['st']=={'st':'done','n':4} and paid['receipt']==1 and paid['native'],paid
    assert native=={'coin':130,'xp':170,'mat':4,'npcId':'hermit'} and all(values.get(k)==v for k,v in {'ALTIN':'+130','XP':'+170','RUH TOZU':'+4'}.items()),(native,values)
    assert paid['gold']-mid['gold']>=130 and paid['totalXp']-mid['totalXp']>=170 and paid['mat']-mid['mat']>=4,(mid,paid)
    log('odul',{**paid,'values':values,'payout':native},True)
    for i in range(2):
        t.goto('about:blank');boot();again=side();log(f'son-acilis-{i+1}',again,True)
        assert all(again[k]==paid[k] for k in ('st','receipt','gold','totalXp','mat')) and again['rw']!='side327-ember',again
    R['end']=t.evaluate(READ)
    R['wall_min']=round((time.monotonic()-t0)/60,1)
    br.close()
R={k:v for k,v in R.items() if not k.startswith('_gear_tried_')}
R['passed']=not any(R[k] for k in ('fails','errors','days')) and R['end']['cls']==CLS and R['end']['gen']==GEN
with open(f'{out}/sonuc.json','w',encoding='utf-8') as f:json.dump(R,f,ensure_ascii=False,indent=1)
print('PASS' if R['passed'] else 'FAIL',R['wall_min'],'dk',flush=True)
sys.exit(not R['passed'])
