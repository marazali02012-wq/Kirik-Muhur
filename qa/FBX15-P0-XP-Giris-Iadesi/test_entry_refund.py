"""P0 XP entry RED, re-run on V16. The entry checkpoint commits, the fight never opens, the tab process dies
(whole browser process SIGKILL on a persistent profile: only what reached disk survives). Then: refund once; second time same day refused (cap); entry after
real damage refused (fought); Sınav Mührü entry returns the ticket; save failure during the boot refund keeps
the marker for the next boot; clock moved back refused; normal arena win leaves no marker.
Synthetic profile. usage: test_entry_refund.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True); fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'steps': {}, 'errors': []}; S = R['steps']; A = []; DAY = 86400000
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:700])
# QA controls live in Python and reach each page through init scripts: storage is the thing under test,
# so the harness never keeps its own switches there.
CTRL = {'shift': 0, 'deny': 0}
DENY = "(()=>{window.__qaDeny=%%d;const s=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k===%s&&window.__qaDeny)throw new DOMException('QA write denied','QuotaExceededError');return s.call(this,k,v)}})()" % json.dumps(K)
SHIFT = "(()=>{const n=Date.now.bind(Date);Date.now=()=>n()+%d})()"
HANG = "()=>{const o=km390Checkpoint;window.__ck=null;km390Checkpoint=async()=>{const r=await o();window.__ck=r;return new Promise(()=>{})}}"
PROFILE = os.path.abspath(f'{out}/profil'); import shutil, signal, subprocess, time
shutil.rmtree(PROFILE, ignore_errors=True)
with sync_playwright() as p:
    c = t = None
    def launch(first=False):
        global c
        c = p.chromium.launch_persistent_context(PROFILE, executable_path=os.environ['CHROME'], args=['--no-sandbox'],
            viewport={'width': width, 'height': {393: 852, 412: 915}.get(width, 800)}, has_touch=True, is_mobile=True)
        if first: c.add_init_script("try{if(!localStorage.getItem('__seeded')){localStorage.setItem(%s,%s);localStorage.setItem('__seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
        c.add_init_script(DENY % CTRL['deny']); c.add_init_script(SHIFT % CTRL['shift'])
        for pg in c.pages:
            pg.close()
    def open_page():
        global t
        t = c.new_page(); t.on('pageerror', lambda e: R['errors'].append(str(e)))
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    def boot():
        open_page(); t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'", timeout=20000); t.wait_for_timeout(150); trace('booted')
        return t.evaluate("$('toast').textContent")
    TRACE = "(async()=>{const f=j=>{try{const s=JSON.parse(j);return s&&{at:s.savedAt,int:s.dungeonInterrupted,e:s.entry1104&&s.entry1104.id+'/'+s.entry1104.fought,cap:s.refund1104,xpa:(s.bossLife||{})[KM3132_XPA.id]}}catch(e){return 'bad'}};const idb=await new Promise(r=>{try{const q=indexedDB.open(KM328_DB);q.onsuccess=()=>{try{const g=q.result.transaction(KM328_STORE).objectStore(KM328_STORE).get(SAVE_V32);g.onsuccess=()=>r(g.result);g.onerror=()=>r('err')}catch(e){r('x')}};q.onerror=()=>r('oerr')}catch(e){r('x2')}});return {ls:f(localStorage.getItem(SAVE_V32)),idb:typeof idb==='string'?f(idb):idb,fromIdb:typeof km328FromIdb!=='undefined'&&km328FromIdb}})()"
    def trace(tag):
        try: R.setdefault('trace', []).append([tag, dict(CTRL), t.evaluate(TRACE)])
        except Exception as e: R.setdefault('trace', []).append([tag, str(e)[:80]])
    def crash():
        """Whole browser process SIGKILL (the app is killed): only what already reached disk survives."""
        trace('pre-crash')
        out_ = subprocess.run(['pgrep', '-f', 'user-data-dir=' + PROFILE], capture_output=True, text=True).stdout.split()
        main = [int(x) for x in out_ if '--type=' not in open(f'/proc/{x}/cmdline', 'rb').read().decode(errors='ignore')] if out_ else []
        for pid in main:
            try: os.kill(pid, signal.SIGKILL)
            except ProcessLookupError: pass
        time.sleep(0.8)
        try: c.close()
        except Exception: pass
        launch()
    # the durable record boot would pick: the newer of localStorage and the IndexedDB copy (same rule as the game's boot)
    disk = lambda: t.evaluate("""(async()=>{const idb=await new Promise(r=>{try{const q=indexedDB.open(KM328_DB);q.onsuccess=()=>{try{const g=q.result.transaction(KM328_STORE).objectStore(KM328_STORE).get(SAVE_V32);g.onsuccess=()=>r(g.result);g.onerror=()=>r(null)}catch(e){r(null)}};q.onerror=()=>r(null)}catch(e){r(null)}});
      let a=null,b=null;try{a=JSON.parse(localStorage.getItem(SAVE_V32))}catch(e){}try{b=typeof idb==='string'?JSON.parse(idb):null}catch(e){}
      const s=b&&(!a||Number(b.savedAt)>Number(a.savedAt))?b:a;
      return {src:s===b&&s!==a?'idb':'local',int:s.dungeonInterrupted,entry:s.entry1104,refund:s.refund1104,xpa:(s.bossLife||{})[KM3132_XPA.id]?.used??0,xpd:(s.bossLife||{})[KM3132_XPD.id]?.used??0,jade:s.jade110}})()""")
    left = lambda d: t.evaluate("d=>km3102Access(d==='a'?KM3132_XPA:KM3132_XPD).remaining", d)
    def interrupted(d, ticket=False, deny=False, pre=None):
        t.evaluate(HANG)
        t.evaluate("tk=>{window.__p=tk?km1103Enter():km388Start(KM3132_XPA)}" if d == 'a' else "tk=>{window.__p=tk?km1103Enter():km388Start(KM3132_XPD)}", ticket)
        t.wait_for_function("window.__ck===true", timeout=20000)
        st = {'run': t.evaluate("!!km388Run"), 'disk': disk()}
        if deny: CTRL['deny'] = 1   # restore() runs during page load: the denial is in place from the first script
        if pre: CTRL['shift'] += pre
        crash(); return st
    launch(True); boot()
    t.evaluate("()=>{km3156Suspend();state.level=35;state.xp=0;state.coins=1000;baseStats();state.player.hp=state.player.maxHp;syncUI();if(!save(false,null,true))throw Error('save')}")
    for _ in range(40):
        t.evaluate("()=>{state.paused=false;km335CheckLevelRewards()}"); t.wait_for_timeout(200)
        if t.evaluate('km325RewardOpen'): t.locator('#km325RewardOk').tap(); continue
        if not t.evaluate('km325RewardQueue.length'): break
    t.evaluate("closeModal()"); a0 = left('a')
    # A: checkpoint committed, fight never opened, tab killed -> refund
    S['A'] = interrupted('a')
    check('RED reproduced: right spent on disk, marker unfought, no fight', S['A']['disk']['xpa'] == 1 and S['A']['disk']['int'] is True and S['A']['disk']['entry']['fought'] == 0 and not S['A']['run'], S['A'])
    msg = boot(); S['A2'] = {'msg': msg, 'left': left('a'), 'disk': disk()}
    t.screenshot(path=f'{out}/iade.jpg', quality=70)
    check('reopen: arena right given back, toast says so', S['A2']['left'] == a0 and 'iade edildi' in msg, S['A2'])
    check('reopen: disk clean (no marker, refund recorded)', S['A2']['disk']['int'] is False and S['A2']['disk']['entry'] is None and S['A2']['disk']['xpa'] == 0 and S['A2']['disk']['refund']['ids'] == [t.evaluate('KM3132_XPA.id')], S['A2'])
    # B: same mode same day again -> no second refund
    S['B'] = interrupted('a'); msg = boot(); S['B2'] = {'msg': msg, 'left': left('a')}
    check('cap: second interrupted arena entry the same day is not refunded', S['B2']['left'] == a0 - 1 and 'iade' not in msg and ('yarıda kaldı' in msg or 'güvenli kopyadan' in msg), S['B2'])  # V15 race: the IndexedDB notice may replace 'yarıda kaldı'
    # C: real damage first -> forfeited
    d0 = left('d'); t.evaluate("closeModal()")
    t.evaluate("(async()=>{await km388Start(KM3132_XPD);state.autoBattle=true;state.paused=false})()")
    t.wait_for_function("km388Run&&km388Run.km1104===true", timeout=30000); t.wait_for_timeout(300)
    S['C'] = {'disk': disk()}; crash(); msg = boot(); S['C2'] = {'msg': msg, 'left': left('d')}
    check('fight progressed: marker fought=1 on disk', S['C']['disk']['entry'] and S['C']['disk']['entry']['fought'] == 1 and S['C']['disk']['int'] is True, S['C'])
    check('fought entry closed: right stays spent, no refund', S['C2']['left'] == d0 - 1 and 'iade' not in msg and ('yarıda kaldı' in msg or 'güvenli kopyadan' in msg), S['C2'])
    # D: ticket entry interrupted -> ticket back
    t.evaluate("(async()=>{await km388Start(KM3132_XPD);km388Exit(true)})()"); t.wait_for_timeout(900)
    t.evaluate("()=>{const j=km1103San(state.jade110);j.tick=2;state.jade110=j;save(false,null,true)}")
    S['D'] = interrupted('d', True); msg = boot(); S['D2'] = {'msg': msg, 'jade': t.evaluate("km1103San(state.jade110)"), 'left': left('d')}
    check('ticket entry interrupted: ticket spent on disk before', S['D']['disk']['jade']['tick'] == 1 and S['D']['disk']['jade']['used'] == 1 and S['D']['disk']['entry']['ticket'] == 1, S['D'])
    check('ticket entry: Sınav Mührü and daily ticket use given back', S['D2']['jade']['tick'] == 2 and S['D2']['jade']['used'] == 0 and 'Sınav Mührü iade edildi' in msg and S['D2']['left'] == 0, S['D2'])
    # E: next day, save denied during the boot refund -> marker kept, refund on the following boot
    CTRL['shift'] = DAY; crash(); boot(); a1 = left('a')
    S['E'] = interrupted('a', deny=True)
    open_page(); t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'"); t.wait_for_timeout(150)
    S['E2'] = {'msg': t.evaluate("$('toast').textContent"), 'left': left('a')}; CTRL['deny'] = 0; t.evaluate("window.__qaDeny=0")
    S['E2']['disk'] = disk()
    d2 = S['E2']['disk']; kept = d2['int'] is True and d2['entry'] and d2['entry']['fought'] == 0 and 'xp_arena' not in d2['refund']['ids']
    paid = not d2['entry'] and 'xp_arena' in d2['refund']['ids']   # the IndexedDB mirror of a later ordinary save already carried refund + cap
    check('boot refund save denied: refund kept in memory; disk either still has the marker (no cap) or refund+cap together', 'yazılamadı' in S['E2']['msg'] and S['E2']['left'] == a1 and (kept or paid), S['E2'])
    # storage works again: the next ordinary save makes the in-memory refund durable (refund + cap in one record)
    t.evaluate("()=>{if(!save())throw Error('save')}"); t.wait_for_function("!km328Writing&&!km328Pending", timeout=5000); crash()
    msg = boot(); S['E3'] = {'msg': msg, 'left': left('a'), 'disk': disk()}
    check('next save made the refund durable: no second refund, marker gone, cap set', S['E3']['left'] == a1 and 'iade edildi' not in msg and S['E3']['disk']['entry'] is None and 'xp_arena' in S['E3']['disk']['refund']['ids'], S['E3'])
    # F: clock moved back below the entry time -> refused
    # the clock must already be moved back when the next page loads: restore() runs during page load
    t.evaluate("closeModal()")
    if not left('d'):
        CTRL['shift'] = 2 * DAY; crash(); boot()
    S['F'] = interrupted('d', pre=-3600000)
    msg = boot(); S['F2'] = {'msg': msg, 'disk': disk()}
    check('clock moved back: no refund', 'iade' not in msg and S['F2']['disk']['entry'] is None, S['F2'])
    # G: normal arena win -> no stray marker
    CTRL['shift'] = 4 * DAY; crash(); boot(); t.evaluate("closeModal()")
    t.evaluate("(async()=>{await km388Start(KM3132_XPA)})()"); t.wait_for_function("km388Run&&km388Run.status==='active'", timeout=20000)
    t.evaluate("()=>{window.__k=setInterval(()=>{if(!km388Run||km388Run.status!=='active')return clearInterval(window.__k);for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);state.autoBattle=true;state.paused=false},150)}")
    t.wait_for_function("km388Run&&km388Run.status!=='active'", timeout=60000); t.wait_for_timeout(500)
    S['G'] = {'st': t.evaluate("km388Run.status"), 'disk': disk()}
    t.evaluate("km388Exit(true)"); t.wait_for_timeout(300); S['G']['after'] = disk()
    check('normal win: result saved, no marker left', S['G']['st'] == 'won' and S['G']['disk']['entry'] is None and S['G']['after']['int'] is False and S['G']['after']['entry'] is None, S['G'])
    c.close(); shutil.rmtree(PROFILE, ignore_errors=True)
errs = [e for e in R['errors'] if 'crash' not in e.lower()]
check('no page errors', not errs, errs)
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
