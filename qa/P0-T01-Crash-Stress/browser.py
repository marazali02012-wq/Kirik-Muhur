"""Real Chromium native checkpoint stress: reload and renderer crash after confirmation.
A synthetic wallet mutation isolates the save engine; this is NOT C03 economy acceptance,
Android process death, power failure, or loss-before-native-commit proof."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright, Error
html,out=map(Path,sys.argv[1:3]);width=int(sys.argv[3]);rounds=int(sys.argv[4]);out.mkdir(parents=True,exist_ok=True)
proof={'width':width,'rounds':rounds,'rows':[],'errors':[],'passed':False}
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 c=b.new_context(viewport={'width':width,'height':round(width*2.2)},has_touch=True,is_mobile=True)
 def new_page():
  t=c.new_page();t.on('pageerror',lambda e:proof['errors'].append(str(e)))
  return t
 t=new_page()
 def boot():
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=120000)
  t.locator('#km3114Start').tap(timeout=60000)
  for _ in range(4):
   if t.locator('#km329Next').is_visible():t.locator('#km329Next').tap()
   else:break
  t.wait_for_function("state.mode==='game'",timeout=60000)
  t.evaluate("()=>{closeModal();stopMissionMovement();state.autoBattle=false;state.autoPath=false;state.paused=true;}")
  t.wait_for_function("!km328Writing&&km328Db",timeout=20000)
 def read():
  return t.evaluate("""async()=>{const d=await km328ReadIdb();
   if(!d.ok||!d.raw)throw Error('native read missing');
   const l=JSON.parse(localStorage.getItem(SAVE_V32)),n=JSON.parse(d.raw);
   return {disk:n.coins,local:l?.coins,memory:state.coins,level:state.level,receipts:[...state.questRewards],inv:[...state.inv],nativeReceipts:n.questRewards,nativeInv:n.inv};
  }""")
 try:
  t.goto(html.resolve().as_uri());boot()
  initial=read();expected=initial['memory'];proof['initial']=initial
  for i in range(rounds):
   # Rapid native submissions with a late completion callback on a prior autosave.
   expected+=17+i
   pre=t.evaluate("""async delta=>{
    state.paused=true;state.autoBattle=false;state.autoPath=false;
    const db=km328Db,orig=db.transaction;let release=null,seen=0;
    db.transaction=function(...args){const tx=orig.apply(this,args);
     if(args[1]==='readwrite'&&seen++===0){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{release=()=>cb?.()},{once:true});}return tx;};
    let ok=false;
    try{save();state.coins+=delta;ok=await km390Checkpoint();}finally{db.transaction=orig;if(release)release();}
    const disk=await km328ReadIdb();
    return {ok,seen,coins:state.coins,disk:disk.ok&&disk.raw?JSON.parse(disk.raw).coins:null};
   }""",17+i)
   row={'i':i,'expected':expected,'pre':pre,'mode':'crash' if i%3==2 else 'reload'}
   proof['rows'].append(row)
   assert pre['ok'] and pre['seen']>=2 and pre['coins']==expected and pre['disk']==expected,row
   if row['mode']=='crash':
    crashed=[];t.on('crash',lambda _:crashed.append(True))
    # Use bounded navigation; the raw Page.crash CDP request can never reply.
    try:
     with t.expect_event('crash',timeout=8000):
      try:t.goto('chrome://crash',wait_until='commit',timeout=5000)
      except Error:pass
    except Error:
     if not crashed:raise
    assert crashed,'Renderer crash event absent'
    t.close();t=new_page();t.goto(html.resolve().as_uri(),wait_until='domcontentloaded')
   else:t.reload(wait_until='domcontentloaded')
   boot();post=read();row['post']=post
   row['passed']=all(post[k]==expected for k in ['disk','local','memory']) and post['level']==initial['level'] and post['receipts']==initial['receipts']==post['nativeReceipts'] and post['inv']==initial['inv']==post['nativeInv']
   assert row['passed'],row
   print(json.dumps({'width':width,**row},ensure_ascii=False),flush=True)
  t.screenshot(path=str(out/'last.png'))
  proof['passed']=len(proof['rows'])==rounds and all(r.get('passed') for r in proof['rows']) and not proof['errors']
 except Exception as e:proof['exception']=str(e)
 finally:
  (out/'result.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
  print(json.dumps({'width':width,'rounds':rounds,'passed':proof['passed'],'errors':proof['errors'],'exception':proof.get('exception'),'finished':len(proof['rows'])},ensure_ascii=False),flush=True)
  c.close();b.close()
sys.exit(0 if proof['passed'] else 1)
