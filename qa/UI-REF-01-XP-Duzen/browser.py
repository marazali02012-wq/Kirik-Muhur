"""Real Chromium UI pilot: 4 viewport widths; no game logic stubs."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
old,new,out=map(Path,sys.argv[1:4]);width=int(sys.argv[4]);out.mkdir(parents=True,exist_ok=True)
proof={'width':width,'passed':False,'errors':[],'screens':[]}
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 try:
  for version,path in [('before',old),('after',new)]:
   c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
   t=c.new_page();t.on('pageerror',lambda e:proof['errors'].append(str(e)))
   t.goto(path.resolve().as_uri())
   t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
   t.locator('#km3114Start').tap()
   for _ in range(4):
    t.wait_for_timeout(250)
    if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
   t.wait_for_function("state.mode==='game'",timeout=30000)
   t.evaluate("""()=>{closeModal();stopMissionMovement();state.level=70;state.xp=0;state.autoBattle=false;state.autoPath=false;state.missionIndex=Math.max(state.missionIndex,46);state.paused=true;baseStats();}""")
   for mode in ['dungeon','arena']:
    t.evaluate("m=>km3132Detail(m==='dungeon'?KM3132_XPD:KM3132_XPA)",mode)
    t.locator('#km3132Enter').wait_for(state='visible')
    state=t.evaluate("""()=>({name:document.querySelector('.km3126head h1').innerText,buttons:[...document.querySelectorAll('[data-km3132-diff]')].map(x=>({text:x.innerText,disabled:x.disabled,selected:x.getAttribute('aria-checked')})),enterDisabled:document.querySelector('#km3132Enter').disabled,facts:[...document.querySelectorAll('.km3126facts dt,.km3126facts dd')].map(x=>x.textContent),rule:document.querySelector('.km3126note').textContent})""")
    t.screenshot(path=str(out/f'{version}-{mode}.png'))
    row={'version':version,'mode':mode,'state':state}
    if version=='after':
     expected=next(x['state'] for x in proof['screens'] if x['version']=='before' and x['mode']==mode)
     assert state==expected,(state,expected)
     rules=t.locator('.kmRefXPRules');assert rules.count()==1 and not rules.evaluate('(x)=>x.open')
     assert not t.locator('.kmRefXPRules .km3126note').is_visible()
     metrics=t.evaluate("""()=>{const m=document.querySelector('#modalBody'),btn=[...m.querySelectorAll('.kmRefXP button,.kmRefXPRules summary')].map(x=>({id:x.id,h:x.getBoundingClientRect().height,w:x.getBoundingClientRect().width})),r=m.getBoundingClientRect();return {scroll:m.scrollWidth,width:m.clientWidth,buttons:btn,enter:document.querySelector('#km3132Enter').getBoundingClientRect().top,body:r.bottom}}""")
     assert metrics['scroll']<=metrics['width']+2,metrics
     assert all(x['h']>=43.5 for x in metrics['buttons']),metrics
     assert metrics['enter']<metrics['body'],metrics
     rules.locator('summary').tap();assert rules.evaluate('(x)=>x.open') and t.locator('.kmRefXPRules .km3126note').is_visible()
     t.screenshot(path=str(out/f'{version}-{mode}-details.png'))
     rules.locator('summary').tap();assert not rules.evaluate('(x)=>x.open')
     unlocked=t.locator('[data-km3132-diff]:not([disabled])')
     if unlocked.count()>1:
      unlocked.nth(1).tap()
      assert t.locator('[data-km3132-diff]').nth(1).get_attribute('aria-checked')=='true'
     t.locator('#km3132Back').tap()
     assert t.locator('[data-km3124-tab]').count()>0
    proof['screens'].append(row)
   c.close()
  proof['passed']=len(proof['screens'])==4 and not proof['errors']
 except Exception as e:proof['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));print(json.dumps(proof,ensure_ascii=False),flush=True);b.close()
sys.exit(0 if proof['passed'] else 1)
