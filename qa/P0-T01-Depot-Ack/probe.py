"""Actual Chromium bag/depot transfer under native IDB abort, both directions."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
proof={'width':width,'errors':[],'passed':False};candidate=False;direction=sys.argv[4];assert direction in ('bag','depot');proof['direction']=direction
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
 t=c.new_page();t.on('pageerror',lambda e:proof['errors'].append(str(e)))
 def boot():
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
  t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(300)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'",timeout=30000)
 def read():
  return t.evaluate("""async()=>{const d=await km328ReadIdb();
   if(!d.ok||!d.raw)throw Error('missing native record');
   const take=x=>({inv:x.inv,mail:x.mail200,depot:x.depot,gear:x.gear,coins:x.coins,xp:x.xp,receipts:x.questRewards});
   return {native:take(JSON.parse(d.raw)),local:take(JSON.parse(localStorage.getItem(SAVE_V32))),memory:take(state),aborts:window.__mailAborts||0,source:String(km364Transfer)};
  }""")
 try:
  t.goto(html.resolve().as_uri());boot()
  item=t.evaluate("""async direction=>{closeModal();stopMissionMovement();state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=true;
   if(!km3134Can()||km332Count()>=km200Cap())throw Error('invalid fixture');
   const id=km332Make('gloves',1,1);(direction==='bag'?state.inv:km364Depot()).push(id);
   if(!await km390Checkpoint())throw Error('fixture save failed');return id;
  }""",direction)
  proof['item']=item;proof['before']=read();prior=proof['before']['native']
  assert prior==proof['before']['local']==proof['before']['memory']
  assert prior['mail'].count(item)==0 and prior['inv' if direction=='bag' else 'depot'].count(item)==1 and item not in prior['depot' if direction=='bag' else 'inv']
  t.evaluate("""([id,dir])=>{window.__mailAborts=0;const put=IDBObjectStore.prototype.put;window.__mailPut=put;IDBObjectStore.prototype.put=function(v,k){const z=put.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'){const x=JSON.parse(v);if(dir==='bag'?x.depot?.includes(id)&&!x.inv?.includes(id):x.inv?.includes(id)&&!x.depot?.includes(id)){window.__mailAborts++;this.transaction.abort()}}return z;};}""",[item,direction])
  proof['returned']=t.evaluate("async ([id,dir])=>await km364Transfer(id,dir)",[item,direction])
  t.wait_for_timeout(1000)
  a=read();proof['after']=a
  assert a['aborts']>0 and a['native']==prior,a
  proof['safe']=proof['returned'] is False and a['memory']==prior and a['local']==prior
  proof['passed']=proof['safe'] and (not candidate or proof.get('retry_passed')) and not proof['errors']
  t.screenshot(path=str(out/'depot-abort.png'))
 except Exception as e:proof['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
  print(json.dumps(proof,ensure_ascii=False),flush=True)
  c.close();b.close()
sys.exit(0 if proof['passed'] else 1)
