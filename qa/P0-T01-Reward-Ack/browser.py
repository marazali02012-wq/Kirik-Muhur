"""Real side-quest settlement; delay only native write completion callbacks.
Test fixture prepares an eligible lamp turn-in, no mocked wallet or reward. No physical-device claim."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
old,new,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
rows=[]
with sync_playwright() as w:
 b=w.chromium.launch(args=['--no-sandbox'])
 for width,height in [(360,800),(412,915)]:
  for variant,html in [('before',old),('after',new)]:
   c=b.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
   page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   row={'width':width,'variant':variant,'errors':errors}
   try:
    page.goto(html.resolve().as_uri());page.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=60000)
    page.locator('#km3114Start').tap()
    for _ in range(4):
     page.wait_for_timeout(300)
     if page.locator('#km329Next').is_visible():page.locator('#km329Next').tap()
    page.wait_for_function("state.mode==='game'",timeout=30000)
    page.evaluate("""()=>{closeModal();stopMissionMovement();const n=KM326_NPCS.village.find(x=>x.id==='elder');enterZone('village',n.x,n.y);state.player.x=n.x;state.player.y=n.y;state.level=9;state.xp=0;state.coins=2500;state.km3125Side=null;state.km3130Train=false;state.autoPath=false;state.autoBattle=false;state.manual156=true;state.paused=true;state.questRewards=state.questRewards.filter(x=>x!=='side327-lamp');state.sq.lamp={st:'active',n:2};km325RewardQueue=[];km325RewardShown.length=0;km325RewardOpen=false;baseStats();save(false,null,true);}""")
    page.wait_for_function("!km328Writing&&km328Db&&km3180Idb",timeout=15000)
    row['proof']=page.evaluate("""async()=>{const db=km328Db,orig=db.transaction,releases=[];let native=0;db.transaction=function(...args){const tx=orig.apply(this,args);if(args[1]==='readwrite'){let cb;Object.defineProperty(tx,'oncomplete',{configurable:true,set(f){cb=f},get(){return cb}});tx.addEventListener('complete',()=>{native++;releases.push(()=>cb?.())});}return tx;};
     const id='side327-lamp';let settled,early;
     try{state.paused=false;settled=km327TurnIn(KM327_SIDE.find(q=>q.id==='lamp'));km325RewardTick();early=km325RewardShown.includes(id);}finally{db.transaction=orig;}
     const disk=await km328ReadIdb();const receipt=disk.ok&&disk.raw&&JSON.parse(disk.raw).questRewards.includes(id);
     await new Promise(r=>setTimeout(r,100));for(const release of releases)release();km325RewardTick();
     return {settled,early,native,receipt,shown:km325RewardShown.filter(x=>x===id).length,open:km325RewardOpen,duplicate:state.questRewards.filter(x=>x===id).length,gold:state.coins};}""")
    q=row['proof'];row['passed']=bool(not errors and q['settled'] and q['native']>=1 and q['receipt'] and q['shown']==1 and q['open'] and q['duplicate']==1 and q['gold']>2500 and q['early']==(variant=='before'))
    page.screenshot(path=str(out/f'{variant}-{width}.png'))
   except Exception as e:row['passed']=False;row['exception']=str(e)
   finally:
    rows.append(row);c.close();(out/'reward-ack.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False));print(json.dumps(row,ensure_ascii=False),flush=True)
 b.close()
sys.exit(0 if len(rows)==4 and all(r['passed'] for r in rows) else 1)
