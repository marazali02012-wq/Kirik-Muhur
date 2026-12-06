"""Measure the on-screen box of every drawn gate label while the hero stands at
many forest/arena positions. usage: test_gate_edge.py <html> <seed.json> <width> <out>"""
import json, os, sys
from playwright.sync_api import sync_playwright
html, seed, width, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
fx = json.load(open(seed, encoding='utf-8'))
hook = """()=>{window.__labels=[];const LABELS=new Set(Object.values(KM326_GATES).flat().map(g=>g.label));
 const base=badgeText;badgeText=function(txt,x,y,...r){const clean=String(txt).replace('🔒 ','');
  if(LABELS.has(clean)){const m=ctx.getTransform(),sx=canvas.clientWidth/canvas.width;ctx.save();ctx.font='bold 13px sans-serif';const tw=ctx.measureText(txt).width;ctx.restore();
   const cx=(m.a*x+m.e)*sx;const q=(km3172HudRects().find(r=>r.id==='questPanel'))||null;__labels.push({q:q&&{left:q.left,right:q.right,top:q.top,bottom:q.bottom},txt:clean,left:cx-tw/2*m.a*sx,right:cx+tw/2*m.a*sx,y:(m.d*y+m.f)*sx});}
  return base.call(this,txt,x,y,...r)}}"""
res = {'width': width, 'frames': [], 'errors': []}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': width, 'height': 852 if width == 393 else 800}, has_touch=True, is_mobile=True)
    ctx.add_init_script("try{if(!localStorage.getItem(%s))localStorage.setItem(%s,%s)}catch(e){}" % (json.dumps(fx['key']), json.dumps(fx['key']), json.dumps(fx['save'])))
    t = ctx.new_page(); t.on('pageerror', lambda e: res['errors'].append(str(e)))
    t.goto('file://' + os.path.abspath(html)); t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted", timeout=60000)
    t.locator('#km3114Start').tap(); t.wait_for_function("state.mode==='game'")
    t.evaluate(hook)
    for zone in ('forest', 'arena'):
        t.evaluate(f"()=>{{km3156Suspend();__kmTest.transit('{zone}')}}"); t.wait_for_timeout(700)
        for x in range(150, 1300, 50):
            for y in (420, 560, 650):
                t.evaluate(f"()=>{{state.player.x={x};state.player.y={y};__labels.length=0}}"); t.wait_for_timeout(90)
                labs = t.evaluate("__labels.slice(-4)")
                for l in labs:
                    res['frames'].append({'zone': t.evaluate('state.zone'), 'px': x, 'py': y, **l})
        t.evaluate("()=>{state.player.x=330;state.player.y=600}") if zone == 'forest' else None
        if zone == 'forest':
            t.wait_for_timeout(300); t.screenshot(path=f'{out}/forest-kenar.jpg', quality=70)
    br.close()
vis = [f for f in res['frames'] if f['right'] > 0 and f['left'] < width]
res['visibleDraws'] = len(vis)
res['clipped'] = [f for f in vis if f['left'] < 0 or f['right'] > width]
res['clippedCount'] = len(res['clipped'])
def over(f):
    q=f.get('q')
    return bool(q) and f['left']<q['right'] and f['right']>q['left'] and f['y']-14<q['bottom'] and f['y']+4>q['top']
res['questOverlap'] = sum(1 for f in vis if over(f))
json.dump(res, open(f'{out}/result.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({'width': width, 'visibleDraws': len(vis), 'clipped': res['clippedCount'], 'questOverlap': res['questOverlap'], 'errors': res['errors'],
                  'sample': res['clipped'][:3]}, ensure_ascii=False))
