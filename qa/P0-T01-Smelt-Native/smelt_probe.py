"""Actual bag buttons, native abort/retry, protected items, new opening."""
import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);green=sys.argv[4]=='green';case=sys.argv[5]
out.mkdir(exist_ok=True);data=dict(width=width,green=green,case=case,errors=[])
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 c=b.new_context(viewport=dict(width=width,height=round(width*2.2)),has_touch=True,is_mobile=True)
 t=c.new_page()
 def boot():
  t.on('pageerror',lambda e:data['errors'].append(str(e)));t.on('dialog',lambda d:d.accept())
  t.goto(src.resolve().as_uri(),wait_until='domcontentloaded')
  t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(270)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'&&!km328Writing")
 def show():
  t.evaluate("km3124Category('gear',0)")
  if case=='single':
   ix=t.evaluate("id=>state.inv.indexOf(id)",fixture['ids'][0]);t.locator(f'[data-source="bag"][data-km364item="{ix}"]').tap()
   return t.locator('#km364Yut')
  return t.locator('#km364Smelt')
 def read():return t.evaluate("""async f=>{const d=await km328ReadIdb(),v=localStorage.getItem(SAVE_V32),pick=x=>[x.coins,x.materials,...f.ids.flatMap(id=>[x.inv.includes(id),!!x.gear[id]]),...f.protectedIds.flatMap(id=>[x.inv.includes(id),!!x.gear[id]]),x.equipment.gloves];
  return {native:pick(JSON.parse(d.raw)),local:pick(JSON.parse(v)),memory:pick(state),defs:f.ids.map(id=>!!itemdefs[id]),toast:$('toast').textContent,aborts:window.smeltAborts||0};}""",fixture)
 try:
  boot()
  fixture=t.evaluate("""async mode=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,coins:2000,materials:100});
    const spawn=(slot,r)=>{const id=km332Make(slot,1,r);state.inv.push(id);return id;};const worn=spawn('gloves',4),protectedInv=spawn('gloves',3);state.equipment.gloves=worn;
    const ids=mode==='single'?[spawn('helm',1)]:[spawn('gloves',1),spawn('gloves',2)];if(mode==='batch'&&JSON.stringify(km199SmeltPlan())!==JSON.stringify(ids))throw Error('incorrect test setup: '+km199SmeltPlan());
    const v=ids.map(id=>km332Value(itemdefs[id]));if(!await km390Checkpoint())throw Error('fixture');
    return {ids,protectedIds:[worn,protectedInv],gold:v.reduce((s,x)=>s+x.gold,0),dust:v.reduce((s,x)=>s+x.toz,0)};}""",case)
  before=read();assert before['native']==before['memory']==before['local'];data['fixture']=fixture
  btn=show()
  t.evaluate("""ids=>{window.smeltAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.smeltPut=put;p.put=function(v,k){const r=put.apply(this,arguments);
   if(k===SAVE_V32&&typeof v==='string'&&ids.every(id=>!JSON.parse(v).inv.includes(id))){window.smeltAborts++;this.transaction.abort()}return r;};}""",fixture['ids'])
  btn.tap();t.wait_for_function('window.smeltAborts>0&&!km328Writing&&!km390Entering')
  after=read();data['abort']=after
  expected=before['native'][:];expected[0]+=fixture['gold'];expected[1]+=fixture['dust'];expected[2:2+2*len(fixture['ids'])]=[False]*(2*len(fixture['ids']))
  assert after['native']==before['native'] and after['aborts']>0,after
  if not green:
   assert after['local']==after['memory']==expected and not any(after['defs']),after
   t.screenshot(path=str(out/'old-abort.png'))
  else:
   assert after['local']==after['memory']==before['native'] and all(after['defs']) and 'iptal' in after['toast'],after
   t.screenshot(path=str(out/'new-abort.png'))
   t.evaluate("()=>{IDBObjectStore.prototype.put=window.smeltPut;}")
   show().tap();t.wait_for_function("ids=>!km390Entering&&!km328Writing&&ids.every(id=>!state.inv.includes(id))",arg=fixture['ids'])
   r=read();data['accepted']=r;assert r['native']==r['local']==r['memory']==expected and not any(r['defs']),r
   t.screenshot(path=str(out/'accepted.png'));t.close();t=c.new_page();boot()
   r=read();data['reload']=r;assert r['native']==r['local']==r['memory']==expected and not any(r['defs']),r
  assert not data['errors'];data['passed']=True
 except Exception as e:data.update(passed=False,exception=str(e))
 finally:
  (out/'result.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));print(json.dumps(data,ensure_ascii=False));c.close();b.close()
sys.exit(not data['passed'])
