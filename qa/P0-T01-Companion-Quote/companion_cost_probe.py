"""Quotes in the real pet and mount panels must match resource consumption."""
import json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);w=int(sys.argv[3]);green=sys.argv[4]=='green';out.mkdir(exist_ok=True)
d=dict(width=w,green=green,errors=[])
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 t=b.new_page(viewport={'width':w,'height':round(w*2.2)},has_touch=True,is_mobile=True)
 t.on('pageerror',lambda e:d['errors'].append(str(e)))
 try:
  t.goto(src.resolve().as_uri(),wait_until='domcontentloaded');t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(270)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'")
  t.evaluate("()=>{closeModal();stopMissionMovement();Object.assign(state,{paused:true,autoPath:false,autoBattle:false,manual156:true,level:55,coins:1500,materials:100,petOpen:true,mountOpen:true});}")
  for kind,name in [('pet','Tilki Evrim Özü'),('mount','Geyik Evrim Özü')]:
   for lv,available in [(1,0),(1,1),(10,2),(10,3)]:
    t.evaluate("""([k,l,qty])=>{state[k+'Lv']=l;state.mat29=km29MatSan({[km30EssKey(k)]:qty});baseStats();km3129Comp(k);}""",[kind,lv,available])
    btn=t.locator('#km3129Up');label=btn.locator('small').text_content();disabled=btn.is_disabled()
    k=f'{kind}-{lv}-{available}';d[k]=[label,disabled]
    expected='40 altın · 2 ruh tozu' if lv==1 and not available else f'40 altın · 1 {name}' if lv==1 else f'800 altın · 21 ruh tozu · 3 {name}'
    assert disabled==(lv==10 and available==2),(k,label,disabled)
    if green:assert label==expected,(k,label,expected)
    elif lv==1 and available:assert label=='40 altın · 2 ruh tozu' and label!=expected,(k,label)
    if available in (1,3):t.screenshot(path=str(out/(k+'.png')))
    t.evaluate("km329Companion()")
    legacy=t.locator('#km334PetUp' if kind=='pet' else '#km334MountUp')
    legacy_label=legacy.text_content()
    d[k].append(legacy_label)
    assert legacy.is_disabled()==disabled
    suffix='40a+2t' if lv==1 and not available else '40a+1 öz' if lv==1 else '800a+21t+3 öz'
    if green:assert legacy_label.endswith('('+suffix+')'),(k,legacy_label,suffix)
  assert not d['errors'];d['passed']=True
 except Exception as e:d.update(passed=False,exception=str(e))
 finally:
  (out/'result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(d,ensure_ascii=False));b.close()
sys.exit(not d['passed'])
