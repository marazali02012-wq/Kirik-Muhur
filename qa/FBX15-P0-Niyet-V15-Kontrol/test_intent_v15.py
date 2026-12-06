"""V4 finding (superpowers-qa) re-checked on the V15 chain: the reset-intent key exists in IndexedDB
with a corrupt value (null / undefined / text / wrong version) and the main IDB record is missing,
the hero is only in localStorage. Expected (no progress loss): the hero opens unchanged, no reset,
no crash, the corrupt key is removed or harmless, the next save writes IDB again.
Synthetic profile only. usage: test_intent_v15.py <html> <seed> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True); fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
R = {'width': width, 'cases': {}, 'errors': []}; A = []
def check(n, ok, info=None):
    A.append((n, bool(ok)))
    if not ok: print('FAIL', n, json.dumps(info, ensure_ascii=False)[:600])
CASES = {'null': 'null', 'undefined': 'undefined', 'text': "'bozuk'", 'v2': "{v:2,at:1,local:null}", 'wrong-local': "{v:1,at:1,local:'{\"x\":1}'}"}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    for name, val in CASES.items():
        c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
        c.add_init_script("try{if(!sessionStorage.getItem('seeded')){localStorage.setItem(%s,%s);sessionStorage.setItem('seeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
        t = c.new_page(); errs = []; t.on('pageerror', lambda e: errs.append(str(e)))
        t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
        before = t.evaluate("(()=>{const s=JSON.parse(localStorage.getItem(SAVE_V32));return {coins:s.coins,level:s.level,mission:s.missionIndex,cls:s.classId}})()")
        # corrupt intent key + main IDB record removed, in one transaction
        t.evaluate("""v=>new Promise((res,rej)=>{const tx=km328Db.transaction(KM328_STORE,'readwrite'),st=tx.objectStore(KM328_STORE);st.put(v,KM_RESET_KEY);st.delete(SAVE_V32);tx.oncomplete=()=>res(1);tx.onabort=()=>rej('abort')})""".replace('v=>', '()=>').replace('st.put(v,', 'st.put(%s,' % val))
        t.goto('about:blank'); t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000); t.wait_for_timeout(800)
        after = t.evaluate("""(async()=>{const s=JSON.parse(localStorage.getItem(SAVE_V32)||'null');const fresh=localStorage.getItem('kirikMuhurV324Fresh');
          const k=await new Promise(r=>{const tx=km328Db.transaction(KM328_STORE,'readonly'),q=tx.objectStore(KM328_STORE).getKey(KM_RESET_KEY);q.onsuccess=()=>r(q.result!==undefined)});
          return {local:s&&{coins:s.coins,level:s.level,mission:s.missionIndex,cls:s.classId},fresh,keyLeft:k,start:!!document.querySelector('#km3114Start'),blocked:typeof km325SaveBlocked!=='undefined'&&km325SaveBlocked}})()""")
        t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'", timeout=20000)
        live = t.evaluate("({coins:state.coins,level:state.level,mission:state.missionIndex,cls:state.classId})")
        ok_save = t.evaluate("save(false,null,true)"); t.wait_for_timeout(600)
        idb = t.evaluate("""new Promise(r=>{const tx=km328Db.transaction(KM328_STORE,'readonly'),st=tx.objectStore(KM328_STORE),a=st.get(SAVE_V32),b=st.getKey(KM_RESET_KEY);tx.oncomplete=()=>r({main:!!a.result,key:b.result!==undefined})})""")
        t.screenshot(path=f'{out}/{name}.jpg', quality=65)
        R['cases'][name] = {'before': before, 'after': after, 'live': live, 'save': ok_save, 'idb': idb, 'errors': errs}
        check(f'{name}: hero kept in storage and in game', after['local'] == before and live == before, R['cases'][name])
        check(f'{name}: no reset completed', after['fresh'] is None, after)
        check(f'{name}: next save restores IDB, corrupt key gone', ok_save and idb == {'main': True, 'key': False}, idb)
        check(f'{name}: no page errors', not errs, errs)
        c.close()
    br.close()
R['checks'] = A; R['passed'] = all(ok for _, ok in A)
json.dump(R, open(f'{out}/sonuc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('PASS' if R['passed'] else 'FAIL', sum(ok for _, ok in A), '/', len(A)); sys.exit(0 if R['passed'] else 1)
