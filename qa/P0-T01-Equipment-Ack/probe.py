"""Real Chromium equipment mutation: native abort, duplicate guard, retry and reload."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);candidate=sys.argv[4]=='green';out.mkdir(parents=True,exist_ok=True)
proof={'width':width,'mode':sys.argv[4],'errors':[],'passed':False}
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox']);c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True);t=c.new_page();t.on('pageerror',lambda e:proof['errors'].append(str(e)))
 def boot():
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(300)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'",timeout=30000)
 def read():
  return t.evaluate("""async()=>{const d=await km328ReadIdb();if(!d.ok||!d.raw)throw Error('missing native');const pick=x=>({equipment:x.equipment,inv:x.inv,gear:x.gear,coins:x.coins,materials:x.materials});return {native:pick(JSON.parse(d.raw)),local:pick(JSON.parse(localStorage.getItem(SAVE_V32))),memory:pick(state),stats:[state.player.attack,state.player.def,state.player.hp,state.player.mp],aborts:window.__equipAborts||0};}""")
 try:
  t.goto(html.resolve().as_uri());boot()
  item=t.evaluate("""async()=>{closeModal();stopMissionMovement();state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=true;const id=km332Make('gloves',1,1);state.inv.push(id);if(!await km390Checkpoint())throw Error('fixture save');return id;}""")
  t.wait_for_function('!km328Writing');before=read();proof['before']=before;assert before['native']==before['local']==before['memory'];assert before['memory']['equipment']['gloves'] is None
  t.evaluate("""id=>{window.__equipAborts=0;window.__equipPut=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){const z=window.__equipPut.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).equipment?.gloves===id){window.__equipAborts++;this.transaction.abort()}return z;};}""",item)
  proof['returned']=t.evaluate('async id=>await km332Equip(id)',item);t.wait_for_timeout(600);after=read();proof['after_abort']=after;assert after['aborts']>0 and after['native']==before['native']
  safe=proof['returned'] is False and after['memory']==before['memory']==after['local'] and before['stats']==after['stats'];proof['safe']=safe
  if not candidate:
   assert not safe,'RED did not reproduce';proof['passed']=not proof['errors']
  else:
   assert safe,'abort mutated state/cache'
   t.evaluate('()=>{IDBObjectStore.prototype.put=window.__equipPut;}')
   pending=t.evaluate("""async id=>{const db=km328Db,orig=db.transaction;let release=null;db.transaction=function(...args){const tx=orig.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};try{window.__equipPromise=km332Equip(id);db.transaction=orig;for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('no completion');const r={duplicate:await km332Equip(id),guard:km390Entering,memory:state.equipment.gloves,save:!!save()};release();return r;}finally{db.transaction=orig;}}""",item)
   proof['pending']=pending;assert pending=={'duplicate':False,'guard':True,'memory':before['memory']['equipment']['gloves'],'save':False},pending
   assert t.evaluate('async()=>await window.__equipPromise') is True
   confirmed=read();proof['confirmed']=confirmed;assert confirmed['native']==confirmed['local']==confirmed['memory'] and confirmed['memory']['equipment']['gloves']==item and confirmed['stats'][1]>before['stats'][1]
   t.evaluate("km3124Category('gear',0)");t.screenshot(path=str(out/'equipped.png'));t.reload(wait_until='domcontentloaded');boot();t.wait_for_function('!km328Writing');reload=read();proof['reload']=reload;assert reload['native']==reload['local']==reload['memory'] and reload['memory']['equipment']['gloves']==item
   # Verify an actual unequip button and a native rejection of the same action.
   t.evaluate("""()=>{closeModal();stopMissionMovement();state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=true;window.__equipAborts=0;window.__equipPut=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v,k){const z=window.__equipPut.apply(this,arguments);if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).equipment?.gloves===null){window.__equipAborts++;this.transaction.abort()}return z;};}""")
   assert t.evaluate('async id=>await km332Equip(id)',item) is False
   q=read();proof['unequip_abort']=q;assert q['aborts']>0 and q['native']==q['local']==q['memory'] and q['memory']['equipment']['gloves']==item
   t.evaluate("()=>{IDBObjectStore.prototype.put=window.__equipPut;km3124Category('gear',0)}")
   ix=t.evaluate('id=>state.inv.indexOf(id)',item);t.locator(f'[data-source="bag"][data-km364item="{ix}"]').tap();t.locator('#km364Equip').tap();t.wait_for_function('state.equipment.gloves===null');t.wait_for_function('!km390Entering');q=read();proof['unequipped']=q;assert q['native']==q['local']==q['memory'] and q['memory']['equipment']['gloves'] is None
   t.screenshot(path=str(out/'unequipped.png'))
   # User acceptance: inspect actual star counts and neutral labels in the inventory.
   # Fixtures only: never migrate existing player equipment or assume a new rarity table.
   stars=t.evaluate("""()=>{const rows=[];for(let n=1;n<=5;n++){const tier=KM3164_STARS[n].tier,id=km332Make('helm',tier,5,n);state.inv.push(id);rows.push({id,n,tier,actual:km3164Star(itemdefs[id])})}km3124Category('gear',0);return rows}""")
   proof['star_labels']=[]
   for entry in stars:
    assert entry['n']==entry['actual'],entry
    ix=t.evaluate('id=>state.inv.indexOf(id)',entry['id'])
    cell=t.locator(f'[data-source="bag"][data-km364item="{ix}"]')
    cell.scroll_into_view_if_needed()
    label=cell.locator('small')
    result=label.evaluate("""e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return {text:e.textContent,color:s.color,fill:s.webkitTextFillColor,visible:r.width>0&&r.height>0&&s.visibility==='visible'&&s.display!=='none'}}""")
    proof['star_labels'].append({'star':entry['n'],**result})
    assert result['visible'] and f"{entry['n']}★" in result['text'],(entry,result)
   assert len({(x['color'],x['fill']) for x in proof['star_labels']})==1,proof['star_labels']
   t.locator('[data-grid="bag"]').evaluate('e=>e.scrollTop=0')
   t.screenshot(path=str(out/'star-labels.png'))
   proof['passed']=not proof['errors']
 except Exception as e:proof['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in proof.items() if k not in ('before','after_abort','confirmed','reload','unequip_abort','unequipped')},ensure_ascii=False),flush=True);c.close();b.close()
sys.exit(0 if proof['passed'] else 1)
