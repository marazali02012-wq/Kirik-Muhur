"""RED baseline (V15 or any build): only scenario A of test_entry_refund.py, no V16 fields needed.
P0 XP entry RED, re-run on V16. The entry checkpoint commits, the fight never opens, the tab process dies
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
    # A only: checkpoint committed, fight never opened, whole browser killed -> is the right given back?
    S['A'] = interrupted('a')
    msg = boot(); S['A2'] = {'msg': msg, 'left': left('a'), 'before': a0, 'disk': disk()}
    t.screenshot(path=f'{out}/red.jpg', quality=70)
    c.close(); shutil.rmtree(PROFILE, ignore_errors=True)
R['right_lost'] = S['A2']['left'] == a0 - 1
json.dump(R, open(f'{out}/sonuc-red.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('RED reproduced: right lost' if R['right_lost'] else 'right kept', json.dumps(S['A2'], ensure_ascii=False)[:400])
