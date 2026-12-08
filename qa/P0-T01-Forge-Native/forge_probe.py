"""Real demirci single/batch buttons: native write rejection and durable retry."""
import os,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
src,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);green=sys.argv[4]=='green';limit=int(sys.argv[5])
out.mkdir(exist_ok=True);data=dict(width=width,green=green,limit=limit,errors=[])
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--no-sandbox'])
 c=b.new_context(viewport=dict(width=width,height=round(width*2.2)),has_touch=True,is_mobile=True)
 t=c.new_page()
 def boot():
  t.on('pageerror',lambda e:data['errors'].append(str(e)))
  t.goto(src.resolve().as_uri(),wait_until='domcontentloaded')
  t.wait_for_function('km328Booted',timeout=60000);t.locator('#km3114Start').tap()
  for _ in range(4):
   t.wait_for_timeout(270)
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
  t.wait_for_function("state.mode==='game'&&!km328Writing")
 def open_panel():
  t.evaluate("km3124Category('gear',1)")
  op=t.locator('#km364UpOne' if limit==1 else '#km364UpTen')
  op.wait_for(state='visible');return op
 def read():return t.evaluate("""async()=>{const d=await km328ReadIdb(),v=localStorage.getItem(SAVE_V32),pick=x=>[x.coins,x.materials,x.mat29.upgrade_stone,x.slotEn.gloves??0,x.sideStats.forge??0,x.equipment.gloves];
  return {native:pick(JSON.parse(d.raw)),local:pick(JSON.parse(v)),memory:pick(state),receipts:[JSON.parse(d.raw),JSON.parse(v),state].map(x=>x.questRewards.filter(y=>y==='side324-forge').length),stats:[state.player.def,state.player.hp,state.player.mp],toast:$('toast').textContent,aborts:window.forgeAborts||0};}""")
 try:
  boot()
  fixture=t.evaluate("""async n=>{closeModal();stopMissionMovement();Object.assign(state,{autoPath:false,autoBattle:false,manual156:true,paused:true,coins:5000,materials:100,mat29:km29MatSan({upgrade_stone:2})});
    const id=km332Make('gloves',1,1),unworn=km332Make('gloves',1,2);state.inv.push(id,unworn);state.equipment.gloves=id;state.slotEn.gloves=0;state.sideStats.forge=0;km364UpgradeSlot='gloves';baseStats();
    const plan=km218ForgePlan(id,n);if(!plan||!await km390Checkpoint())throw Error('fixture');return {id,unworn,plan};}""",limit)
  plan=fixture['plan'];data['fixture']=fixture;before=read();assert before['native']==before['memory']==before['local']
  assert plan['stones']==min(2,plan['count']) and plan['count']>=1 and (limit==1 or plan['count']>1)
  data['before']=before;btn=open_panel()
  t.evaluate("""lv=>{window.forgeAborts=0;const p=IDBObjectStore.prototype,put=p.put;window.forgePut=put;p.put=function(v,k){const r=put.apply(this,arguments);
   if(k===SAVE_V32&&typeof v==='string'&&JSON.parse(v).slotEn.gloves===lv){window.forgeAborts++;this.transaction.abort()}return r;};}""",plan['count'])
  btn.tap();t.wait_for_function('window.forgeAborts>0&&!km328Writing&&!km390Entering')
  after=read();data['abort']=after
  desired=[5000-plan['gold'],100-plan['dust'],2-plan['stones'],plan['count'],plan['count'],fixture['id']]
  assert after['native']==before['native'] and after['aborts']>0 and after['receipts']==[0,0,0]
  if not green:
   assert after['local']==after['memory']==desired and after['stats'][0]>before['stats'][0] and 'yuvası' in after['toast'],after
   t.screenshot(path=str(out/'old-abort.png'))
  else:
   assert after['local']==after['memory']==before['native'] and after['stats']==before['stats'] and 'iptal' in after['toast'],after
   t.screenshot(path=str(out/'new-abort.png'))
   t.evaluate("()=>{IDBObjectStore.prototype.put=window.forgePut;}")
   assert t.evaluate("async id=>await km332Enhance(id)",fixture['unworn']) is None
   open_panel()
   pend=t.evaluate("""async ({id,limit})=>{const db=km328Db,tr=db.transaction;let release;
     db.transaction=function(...args){const tx=tr.apply(this,args);if(args[1]==='readwrite'){
       let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
     try{document.querySelector(limit===1?'#km364UpOne':'#km364UpTen').click();db.transaction=tr;
       for(let i=0;i<100&&!release;i++)await new Promise(r=>setTimeout(r,20));if(!release)throw Error('missing terminal');
       const rr={busy:km390Entering,repeat:await km332Enhance(id,limit),gold:state.coins,level:state.slotEn.gloves};release();return rr;}finally{db.transaction=tr;}}""",dict(id=fixture['id'],limit=limit))
   assert pend==dict(busy=True,repeat=None,gold=5000,level=0),pend
   data['pending']=pend
   t.wait_for_function("n=>!km390Entering&&!km328Writing&&state.slotEn.gloves===n",arg=plan['count'])
   q=read();data['accepted']=q;assert q['native']==q['local']==q['memory']==desired and q['stats'][0]>before['stats'][0],q
   t.screenshot(path=str(out/'accepted.png'));t.close();t=c.new_page();boot()
   t.wait_for_function("!km390Entering&&!km328Writing&&state.questRewards.includes('side324-forge')")
   with_reward=desired[:];with_reward[0]+=65;with_reward[1]+=1
   q=read();data['reload']=q;assert q['native']==q['local']==q['memory']==with_reward and q['receipts']==[1,1,1] and q['stats'][0]>before['stats'][0],q
   t.close();t=c.new_page();boot()
   q=read();data['secondReload']=q;assert q['native']==q['local']==q['memory']==with_reward and q['receipts']==[1,1,1],q
  assert not data['errors'];data['passed']=True
 except Exception as e:data.update(passed=False,exception=str(e))
 finally:
  (out/'result.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));print(json.dumps(data,ensure_ascii=False));c.close();b.close()
sys.exit(not data['passed'])
