"""RED TEAM for the atomic New Game intent (V3). Offline synthetic profile only.

Each case plants an exact disk state, boots the real game as the single save owner and
checks what survives. `python3 test_intent_edges.py <width>`; needs CHROME, index.html, seed.json.
E1 conflict      intent + IDB save absent + DIFFERENT local hero  -> hero kept, intent removed
E2 stale         intent + IDB save present                        -> hero kept in both, intent removed
E3 garbage       malformed intent (v!=1) + IDB absent + same local -> hero kept, intent removed
E4 unreadable    intent + localStorage.getItem throws             -> boot blocked, intent and hero kept
E5 committed     intent + IDB absent + local == recorded copy     -> clean new game, intent removed
E6 in-tab remove refusal after commit -> hero kept in both copies, no intent left
E7 full reset    real UI reset -> clean, no intent; new hero save afterwards keeps no intent
"""
import json, os, sys
from playwright.sync_api import sync_playwright
from prior import root, uri, record, compact

K = 'kirikMuhurQuestFlowV324Test'; R = K + '.sifirlamaNiyeti'; M = 'kirikMuhurV324Fresh'
plant = """async ([K,R,M,local,idb,intent,marker])=>{await new Promise((ok,no)=>{const q=indexedDB.open('kirikMuhurKayit',1);
 q.onupgradeneeded=()=>q.result.createObjectStore('kayit');q.onerror=()=>no(String(q.error));
 q.onsuccess=()=>{const d=q.result,t=d.transaction('kayit','readwrite'),o=t.objectStore('kayit');o.clear();
  if(idb!==null)o.put(idb,K);if(intent!==null)o.put(intent,R);t.oncomplete=()=>{d.close();ok()};t.onabort=()=>no('abort')}});
 localStorage.clear();if(local!==null)localStorage.setItem(K,local);if(marker!==null)localStorage.setItem(M,marker);}"""
disk = """async ([K,R,M])=>await new Promise((ok,no)=>{const q=indexedDB.open('kirikMuhurKayit',1);
 q.onupgradeneeded=()=>q.result.createObjectStore('kayit');q.onsuccess=()=>{const d=q.result,t=d.transaction('kayit','readonly'),o=t.objectStore('kayit'),
 a=o.get(K),b=o.get(R);t.oncomplete=()=>{d.close();ok({idb:a.result??null,intent:b.result??null,local:localStorage.getItem(K),marker:localStorage.getItem(M)})}}})"""

def other_hero():
    v = json.loads(record); v['coins'] = 777; v['savedAt'] = int(v['savedAt']) + 5
    return json.dumps(v, ensure_ascii=False, separators=(',', ':'))

def summary(d):
    out = {}
    for k in ('local', 'idb'):
        out[k] = None if d[k] is None else (lambda a: (a['missionIndex'], a['coins'], a['questRewards'].count('mission-4')))(json.loads(d[k]))
    out['intent'] = d['intent'] is not None; out['marker'] = d['marker']
    return out

def run(width):
    res = {'width': width, 'cases': {}, 'pageErrors': []}
    out = root / 'evidence' / f'{width}-edges'; out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
        def case(name, local, idb, intent, marker=None, init='', after=None):
            ctx = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True, offline=True)
            if init: ctx.add_init_script(init)
            t = ctx.new_page(); t.on('pageerror', lambda e: res['pageErrors'].append(f'{name}: {e}'))
            t.goto(uri + '#onizleme'); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted")
            t.evaluate(plant, [K, R, M, local, idb, intent, marker]); t.goto('about:blank')
            t.goto(uri); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=30000)
            t.wait_for_timeout(600)
            info = {'unsafe': t.evaluate('km3177BootUnsafe'), 'mode': t.evaluate('state.mode'), 'toast': t.locator('#toast').text_content()}
            if after: info.update(after(t))
            t.evaluate("()=>{window.__noDeny=true}")
            info['disk'] = summary(t.evaluate(disk, [K, R, M]))
            t.screenshot(path=out / f'{name}.jpg', quality=60)
            ctx.close(); res['cases'][name] = info; return info
        hero = record
        e = case('E1_conflict', other_hero(), None, {'v': 1, 'at': 1, 'local': hero})
        assert e['disk']['local'] == (16, 777, 1) and not e['disk']['intent'] and not e['unsafe'], e
        e = case('E2_stale', hero, hero, {'v': 1, 'at': 1, 'local': hero})
        assert e['disk']['local'] == e['disk']['idb'] == (16, 4509, 1) and not e['disk']['intent'], e
        e = case('E3_garbage', hero, None, {'v': 9, 'local': 5})
        assert e['disk']['local'] == (16, 4509, 1) and not e['disk']['intent'], e
        deny_read = "(()=>{const g=Storage.prototype.getItem;Storage.prototype.getItem=function(k){if(k==='%s'&&location.hash!=='#onizleme'&&!window.__noDeny)throw new DOMException('QA read denied','SecurityError');return g.call(this,k)}})()" % K
        e = case('E4_unreadable', hero, None, {'v': 1, 'at': 1, 'local': hero}, init=deny_read)
        assert e['unsafe'] and e['disk']['local'] == (16, 4509, 1) and e['disk']['intent'], e
        e = case('E5_committed', hero, None, {'v': 1, 'at': 1, 'local': hero})
        assert (e['disk']['local'], e['disk']['idb'], e['disk']['marker'], e['disk']['intent']) == (None, None, '1', False), e
        assert e['mode'] == 'select' and not e['unsafe'], e
        deny_remove = "(()=>{const r=Storage.prototype.removeItem;Storage.prototype.removeItem=function(k){if(k==='%s'&&window.denyRemove)throw new DOMException('QA removal denied','SecurityError');return r.call(this,k)}})()" % K
        def ui_reset(deny):
            def go(t):
                t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
                t.wait_for_function(f"async()=>{{const d=await ({disk})(['{K}','{R}','{M}']);return d.idb!==null&&d.idb===d.local}}")
                t.locator('.playerPortrait').tap(); t.locator('#restartBtn').wait_for()
                t.evaluate(f'window.denyRemove={str(deny).lower()}')
                t.once('dialog', lambda d: d.accept())
                if deny:
                    t.locator('#restartBtn').tap()
                    t.wait_for_function("()=>(document.querySelector('#toast')?.textContent||'').includes('başlatılamadı')", timeout=15000)
                    t.wait_for_function(f"async()=>{{if(km3178Resetting)return false;const d=await ({disk})(['{K}','{R}','{M}']);return d.idb!==null&&d.intent===null}}", timeout=15000)
                    return {'afterFail': summary(t.evaluate(disk, [K, R, M]))}
                with t.expect_navigation(wait_until='domcontentloaded'):
                    t.locator('#restartBtn').tap()
                t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted")
                t.wait_for_function(f"async()=>{{const d=await ({disk})(['{K}','{R}','{M}']);return d.idb===null&&d.local===null&&d.intent===null}}", timeout=15000)
                first = summary(t.evaluate(disk, [K, R, M]))
                t.locator('#km3114Start').tap()
                t.locator('button:visible', has_text='SONRAKİ ADIM').tap(); t.locator('button:visible', has_text='SONRAKİ ADIM').tap()
                t.locator('input:visible').first.fill('Yeni'); t.locator('button:visible', has_text='MACERAYA BAŞLA').tap()
                t.wait_for_function("state.mode==='game'")
                t.wait_for_function(f"async()=>{{const d=await ({disk})(['{K}','{R}','{M}']);return d.idb!==null&&d.idb===d.local}}", timeout=15000)
                return {'afterReset': first}
            return go
        e = case('E6_inTabRemoveRefused', hero, hero, None, init=deny_remove, after=ui_reset(True))
        assert e['afterFail']['local'] == e['afterFail']['idb'] == (16, 4509, 1) and not e['afterFail']['intent'], e
        e = case('E7_fullResetThenNewHero', hero, hero, None, init=deny_remove, after=ui_reset(False))
        assert e['afterReset'] == {'local': None, 'idb': None, 'intent': False, 'marker': '1'}, e
        assert e['disk']['local'] == e['disk']['idb'] and e['disk']['local'][0] == 0 and not e['disk']['intent'], e
        assert not res['pageErrors'], res['pageErrors']
        res['passed'] = True
        br.close()
    (out / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: v['disk'] for k, v in res['cases'].items()}, ensure_ascii=False))

if __name__ == '__main__':
    run(int(sys.argv[1]))
