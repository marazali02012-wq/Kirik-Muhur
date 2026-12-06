"""Screenshot the forest gate at the camera edge (hero at x=350,y=650). usage: capture_gate.py <html> <seed> <width> <png>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, png = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
fx = json.load(open(seed, encoding='utf-8'))
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    c = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    c.add_init_script("try{if(!localStorage.getItem(%s))localStorage.setItem(%s,%s)}catch(e){}" % (json.dumps(fx['key']), json.dumps(fx['key']), json.dumps(fx['save'])))
    t = c.new_page(); t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    t.evaluate("()=>{km3156Suspend();__kmTest.transit('forest')}"); t.wait_for_timeout(700)
    t.evaluate("()=>{state.player.x=350;state.player.y=650}"); t.wait_for_timeout(2500)
    t.screenshot(path=png); br.close()
