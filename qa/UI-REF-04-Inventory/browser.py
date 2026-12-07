"""Inventory real touch navigation and transfer regression; original IDs and callbacks."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
proof={'width':width,'passed':False,'errors':[],'checks':[]}
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 try:
  c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
  t=c.new_page();t.on('pageerror',lambda e:proof['errors'].append(str(e)))
  t.goto(html.resolve().as_uri());t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(300)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'",timeout=30000)
  ids=t.evaluate("""async()=>{closeModal();stopMissionMovement();state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=true;const bag=km332Make('gloves',1,1),mail=km332Make('boots',1,2);state.inv.push(bag);km200Mail().push(mail);if(!await km390Checkpoint())throw Error('fixture save');return {bag,mail}}""")
  t.evaluate("km3124Category('gear',0)")
  t.locator('.km231inventory').wait_for()
  def metric(label):
   t.wait_for_timeout(350)
   t.screenshot(path=str(out/f'{label}.png'))
   m=t.evaluate("""()=>{const r=document.querySelector('#modalBody'),n=r.querySelector('.km364nav'),b=n.getBoundingClientRect();return {overflow:r.scrollWidth>r.clientWidth+2,nav:b.toJSON(),viewport:innerHeight,buttons:[...n.querySelectorAll('button')].map(e=>({text:e.textContent,h:e.getBoundingClientRect().height,w:e.getBoundingClientRect().width,overflow:e.scrollWidth>e.clientWidth+2})),grids:[...r.querySelectorAll('.km364grid')].map(e=>({source:e.dataset.grid,count:e.children.length,columns:getComputedStyle(e).gridTemplateColumns.split(' ').length,overflow:e.scrollWidth>e.clientWidth+2}))}}""")
   assert not m['overflow'] and m['nav']['bottom']<=m['viewport']+2,m
   assert len(m['buttons'])==5 and all(x['h']>=43.5 and x['w']>=43.5 and not x['overflow'] for x in m['buttons']),m
   assert all(x['columns']==6 and not x['overflow'] for x in m['grids']),m
   proof['checks'].append({'label':label,'metrics':m})
   # Same navigation touch targets must not move horizontally when switching inventory tabs.
   first=proof['checks'][0]['metrics']['nav']
   assert abs(m['nav']['x']-first['x'])<=2 and abs(m['nav']['width']-first['width'])<=2, ('inventory navigation shifts',label,first,m['nav'])
  def item(id,source):
   ix=t.evaluate("([id,source])=>(source==='bag'?state.inv:km364Depot()).indexOf(id)",[id,source])
   assert ix>=0
   return t.locator(f'[data-source="{source}"][data-km364item="{ix}"]')
  # Real layout acceptance: the character remains reachable and the bag has priority.
  panel=t.locator('.kmRefInventoryCharacter')
  assert panel.count()==1 and not panel.evaluate('e=>e.open')
  assert panel.locator('.km364slot').count()==10
  grid=t.locator('[data-grid="bag"]')
  closed_height=grid.bounding_box()['height']
  panel.locator('summary').tap()
  assert panel.evaluate('e=>e.open') and panel.locator('.km364slot').first.is_visible()
  t.screenshot(path=str(out/'character-expanded.png'))
  expanded_height=grid.bounding_box()['height']
  panel.locator('summary').tap()
  assert not panel.evaluate('e=>e.open')
  assert closed_height>=expanded_height+60,(closed_height,expanded_height)
  proof['bag_layout']={'collapsed_grid_height':closed_height,'expanded_grid_height':expanded_height,'equipment_slots':10}
  metric('bag')
  assert t.locator('.km364slot').count()==10
  assert t.locator('[data-grid="bag"] .km364cell').count()==t.evaluate("KM332_CAP")
  assert t.locator('[data-grid="bag"] .km200locked').count()==t.evaluate("KM332_CAP-km200Cap('bag')")
  item(ids['bag'],'bag').tap();t.locator('#km364Store').wait_for()
  contrast=t.evaluate("""()=>{const lum=c=>{const a=c.match(/[0-9.]+/g).slice(0,3).map(Number).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]};const panel=document.querySelector('.km364detail'),p=getComputedStyle(panel);return [...panel.querySelectorAll('h2,.info,.muted,.sep,.km3128compare b,.km3128compare span,.km3128compare small,.km-g01-gem'),...document.querySelectorAll('.km364cell.full small')].filter(e=>e.getBoundingClientRect().height>0).map(e=>{const q=getComputedStyle(e),bg=e.matches('.km364cell.full small,.km-g01-gem')?q.backgroundColor:e.closest('.km3128compare')?getComputedStyle(e.closest('.km3128compare')).backgroundColor:p.backgroundColor,x=lum(q.color),y=lum(bg);return {text:e.textContent.slice(0,80),ratio:(Math.max(x,y)+.05)/(Math.min(x,y)+.05)}})}""")
  assert contrast and all(x['ratio']>=4.5 for x in contrast),contrast
  proof['contrast']=contrast
  # The visible action labels need independent contrast checks; passing body text is not sufficient.
  action_contrast=t.evaluate("""()=>{const lum=c=>{const m=c.match(/[0-9.]+/g);if(!m||m.length<3)return null;const a=m.slice(0,3).map(Number).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]};return [...document.querySelectorAll('.km364detail .acts button')].filter(e=>e.getBoundingClientRect().height>0).map(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect(),x=lum(s.webkitTextFillColor||s.color),y=lum(s.backgroundColor);return {text:e.textContent.trim(),disabled:e.disabled,ratio:x===null||y===null?0:(Math.max(x,y)+.05)/(Math.min(x,y)+.05),opacity:Number(s.opacity),height:r.height,width:r.width,backgroundImage:s.backgroundImage}})}""")
  proof['action_contrast']=action_contrast
  assert len(action_contrast)>=4 and all(x['ratio']>=4.5 and x['opacity']>=0.99 and x['height']>=43.5 and x['width']>=43.5 and x['backgroundImage']=='none' for x in action_contrast),action_contrast
  t.screenshot(path=str(out/'item-detail.png'))
  t.locator('#km364Store').tap();t.wait_for_function("id=>km364Depot().includes(id)&&!state.inv.includes(id)",arg=ids['bag'])
  t.locator('[data-km364page="depot"]').tap();metric('depot')
  assert t.locator('[data-grid="depot"]').count()==1 and t.locator('[data-grid="bag"]').count()==1
  item(ids['bag'],'depot').tap();t.locator('#km364Take').tap()
  t.wait_for_function("id=>state.inv.includes(id)&&!km364Depot().includes(id)",arg=ids['bag'])
  t.locator('[data-km364page="mail"]').tap();metric('mail')
  t.locator('[data-km200claim]').first.tap();t.wait_for_function("id=>state.inv.includes(id)&&!km200Mail().includes(id)",arg=ids['mail'])
  t.locator('[data-km364page="bag"]').tap()
  t.locator('[data-km364filter="quest"]').tap();metric('quest')
  t.locator('[data-km364filter="materials"]').tap();metric('materials')
  t.locator('[data-km364filter="gear"]').tap();metric('bag-return')
  assert t.evaluate("""async ids=>{const r=await km328ReadIdb();const s=JSON.parse(r.raw);return ids.every(id=>s.inv.filter(x=>x===id).length===1&&!s.depot.includes(id)&&!s.mail200.includes(id))}""",list(ids.values()))
  c.close();proof['passed']=len(proof['checks'])==6 and not proof['errors']
 except Exception as e:proof['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));print(json.dumps(proof,ensure_ascii=False),flush=True);b.close()
sys.exit(0 if proof['passed'] else 1)
