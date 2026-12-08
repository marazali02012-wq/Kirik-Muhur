"""Demirci quote uses the same resources as the actual single-step plan."""
import sys,os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);w=int(sys.argv[3]);green=sys.argv[4]=='green';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 t=b.new_page(viewport={'width':w,'height':round(w*2.2)},has_touch=True,is_mobile=True)
 d=dict(width=w,green=green,errors=[])
 t.on('pageerror',lambda e:d['errors'].append(str(e)))
 try:
  t.goto(src.resolve().as_uri(),wait_until='domcontentloaded')
  t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(270)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'")
  t.evaluate("""()=>{closeModal();stopMissionMovement();state.paused=true;state.manual156=true;state.autoPath=false;state.autoBattle=false;
    const id=km332Make('gloves',1,1);state.inv.push(id);state.equipment.gloves=id;state.slotEn.gloves=0;km364UpgradeSlot='gloves';baseStats();}""")
  for name,gold,dust,stone in [('stone',100,100,1),('dust',100,100,0),('no-gold',0,100,0),('no-mat',100,0,0)]:
   t.evaluate("""([coins,materials,amount])=>{Object.assign(state,{coins,materials,mat29:km29MatSan({upgrade_stone:amount})});km3124Category('gear',1);}""",[gold,dust,stone])
   span=t.locator('.km364node.cost');span.wait_for(state='visible')
   labels=span.locator('span').all_text_contents()[1:]; disabled=t.locator('#km364UpOne').is_disabled()
   plan=t.evaluate("()=>{const p=km218ForgePlan(state.equipment.gloves,1);return p?[p.gold,p.dust,p.stones]:null;}")
   d[name]=dict(labels=labels,disabled=disabled,plan=plan)
   if name in ('stone','dust'):t.screenshot(path=str(out/(name+'.png')))
  assert d['stone']['plan']==[20,0,1] and d['dust']['plan']==[20,1,0],d
  assert d['no-gold']['plan'] is None and d['no-mat']['plan'] is None and d['no-gold']['disabled'] and d['no-mat']['disabled'],d
  if green:
   assert d['stone']['labels']==['20 altın','1 Geliştirme Taşı'] and d['dust']['labels']==['20 altın','1 ruh tozu'],d
   assert d['no-gold']['labels']==['Kaynak yetersiz',''] and d['no-mat']['labels']==['Kaynak yetersiz',''],d
  else:assert d['stone']['labels']==['20 altın','1 ruh tozu'],d
  assert not d['errors'];d['passed']=True
 except Exception as e:d.update(passed=False,exception=str(e))
 finally:
  (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close()
sys.exit(not d['passed'])
