import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, out = sys.argv[1], sys.argv[2], sys.argv[3]
fx = json.load(open(seed, encoding='utf-8')); K = fx['key']
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args=['--no-sandbox'])
    c = br.new_context(viewport={'width': 393, 'height': 852}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!localStorage.getItem('__qaSeeded')){localStorage.setItem(%s,%s);localStorage.setItem('__qaSeeded','1')}}catch(e){}" % (json.dumps(K), json.dumps(fx['save'])))
    t = c.new_page(); errs = []; t.on('pageerror', lambda e: errs.append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=90000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'"); t.wait_for_timeout(800)
    r = t.evaluate("""()=>{const out={entries:km3124Entries().map(e=>({id:e.id,title:e.title,mode:e.mode||null,open:!!e.open,tab:e.tab||null,detail:e.detail||''})),
      groups:Object.fromEntries(Object.entries(KM3124_GROUPS).map(([k,g])=>[k,g.tabs.map(([t,ids])=>[t,ids])]))};return out}""")
    r['errors'] = errs
    json.dump(r, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    br.close()
print(len(r['entries']), 'entries; errors', len(errs))
