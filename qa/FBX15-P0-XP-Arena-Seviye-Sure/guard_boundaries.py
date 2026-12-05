"""No QA query: open the original Arena through UI; no QA receipt created."""
from pathlib import Path
import json,os,sys
from seed_init import init
from playwright.sync_api import sync_playwright
root=Path('.').resolve();w=int(sys.argv[1]);w0=800 if w==360 else 852
s=json.loads((root/'seed.json').read_text())['save'];s=json.loads(s) if isinstance(s,str) else s;s.update(level=4,xp=17)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 c=b.new_context(offline=True,viewport={'width':w,'height':w0},has_touch=True,is_mobile=True);c.add_init_script(init)
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(Path('/tmp/km-boundaries/index.html').as_uri()+'#onizleme',wait_until='domcontentloaded');p.evaluate('x=>records(JSON.stringify(x))',s)
 p.close();p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(Path('/tmp/km-boundaries/index.html').as_uri(),wait_until='domcontentloaded')
 p.wait_for_function('typeof km328Booted!=="undefined"&&km328Booted',timeout=45000)
 p.locator('#km3114Start').tap();p.locator('#km3124ArenaBtn').tap();p.locator('[data-km3124-tab="1"]:visible').tap()
 p.locator('[data-km3124-id="xparena"]:visible').tap();p.locator('#km3132Enter:visible').tap()
 p.wait_for_function("km388Run?.status==='active'&&state.autoBattle")
 assert not p.evaluate('KM_QA_BRIDGE') and not p.evaluate('km388Run.qaInitial') and p.evaluate('kmQaRead()')['entry'] is None
 assert p.evaluate('kmQaTerminal()') is False
 p.wait_for_function("km388Run?.status==='won'&&km388Run?.reward?.xp===171",timeout=40000)
 assert p.evaluate('kmQaRead()')['entry'] is None and p.locator('#km3132Retry:visible').count()==1
 print(json.dumps({'width':w,'mode':'ordinary no-query original route','reward':171,'qa_receipt':False,'stock_retry_button':True,'js_errors':errors}))
 assert not errors;b.close()
