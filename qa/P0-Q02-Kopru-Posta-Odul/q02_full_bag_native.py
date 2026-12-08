"""Controlled full-bag reward to mail, rejection on failed write, and one real UI claim."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
html,prof,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
def write(n,x):(out/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as w:
 c=w.chromium.launch_persistent_context(prof.resolve(),executable_path='/tmp/chromium',args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
 p=c.pages[0];errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 R="""()=>({gold:state.coins,lv:state.level,xp:state.xp,cap:km200Cap(),used:km332Count(),inv:[...state.inv],mail:[...km200Mail()],depot:[...km364Depot()],receipts:[...state.questRewards],gearSeq:state.gearSeq})"""
 try:
  p.goto(html.resolve().as_uri());p.locator('#km3114Start').click()
  spare=p.evaluate("""()=>{const n=KM326_NPCS.village.find(x=>x.id==='elder');enterZone('village',n.x,n.y);state.player.x=n.x;state.player.y=n.y;
   state.level=9;state.xp=typeof km29Need==='function'?km29Need(9)-5:850;state.coins=2500;state.km3125Side=null;state.km3130Train=false;state.autoPath=false;state.autoBattle=false;state.manual156=true;
   state.questRewards=state.questRewards.filter(x=>!['side327-lamp','lv335-10'].includes(x));state.sq.lamp={st:'active',n:2};
   const cap=km200Cap(),limit=84;let id=null;for(let i=0;i<limit&&km332Count()<cap;i++){id=km332Make('gloves',1,1);state.inv.push(id);}
   baseStats();if(!id||km332Count()!==cap||!save(false,null,true))throw Error('Full bag fixture invalid');
   return id
  }""")
  before=p.evaluate(R);assert before['used']==before['cap'];proof={'fixtureBefore':before}
  assert p.evaluate("km327TurnIn(KM327_SIDE.find(q=>q.id==='lamp'))")
  p.wait_for_function("()=>km325RewardOpen && window.__km325LastReward?.id==='side327-lamp'")
  p.locator('#km325RewardOk').click()
  p.wait_for_function("()=>km325RewardOpen && window.__km325LastReward?.id==='lv335-10'")
  full=p.evaluate(R);ids=set(full['mail'])-set(before['mail']);assert len(ids)==1,(ids,full);item=next(iter(ids))
  assert full['gold']==2850 and full['lv']==10 and full['used']==full['cap'] and full['inv']==before['inv'] and full['receipts'].count('lv335-10')==1,full
  proof.update(fullReward=full,newItem=item)
  p.locator('#km325RewardOk').click()
  def open_mail():
   p.locator('#bagBtn').click()
   p.locator('[data-km364page="mail"]:visible').click()
   i=p.evaluate("(id)=>km200Mail().indexOf(id)",item)
   return p.locator('[data-km200claim="'+str(i)+'"]:visible')
  mailbtn=open_mail();assert mailbtn.is_disabled() and not p.evaluate("(id)=>km200Claim(id)",item)
  p.screenshot(path=out/'full-mail.jpg',quality=85);p.locator('#closeModal:visible').click()
  p.reload();p.locator('#km3114Start').click()
  after_full=p.evaluate(R);assert after_full==full,(after_full,full);proof['fullReload']=after_full
  assert p.evaluate("(id)=>km364Transfer(id,'bag')",spare)
  freed=p.evaluate(R);assert freed['used']==freed['cap']-1 and spare in freed['depot'] and item in freed['mail']
  p.wait_for_function("!km328Writing&&!km328Pending&&!km390Entering", timeout=12000)
  reject=p.evaluate("""async id=>{
   const fields=raw=>{const x=JSON.parse(raw);return {inv:x.inv,mail:x.mail200,gold:x.coins};};
   const get=async()=>{const x=await km328ReadIdb();if(!x.ok||!x.raw) throw Error('native checkpoint unavailable');return fields(x.raw)};
   const nativeBefore=await get(), cacheBefore=fields(localStorage.getItem(SAVE_V32));
   const proto=IDBObjectStore.prototype,put=proto.put;let aborts=0;
   proto.put=function(v,k){
    const q=put.apply(this,arguments);
    if(k===SAVE_V32&&typeof v==='string'){
      const x=fields(v);if(x.inv.includes(id)&&!x.mail.includes(id)){aborts++;this.transaction.abort();}
    }
    return q;
   };
   let success;try{success=await km200Claim(id);}finally{proto.put=put;}
   const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
   return {success,aborts,nativeUnchanged:same(nativeBefore,await get()),
     cacheUnchanged:same(cacheBefore,fields(localStorage.getItem(SAVE_V32)))};
  }""",item)
  assert reject=={'success':False,'aborts':1,'nativeUnchanged':True,'cacheUnchanged':True} and p.evaluate(R)==freed,(reject,p.evaluate(R),freed)
  proof.update(freed=freed,failedClaim=reject)
  take=open_mail();assert take.is_enabled();take.click()
  p.wait_for_function("id=>state.inv.includes(id)&&!km200Mail().includes(id)&&!km390Entering",arg=item,timeout=12000)
  claimed=p.evaluate(R);assert claimed['inv'].count(item)==1 and item not in claimed['mail'] and claimed['gold']==2850 and claimed['used']==claimed['cap'],claimed
  p.screenshot(path=out/'claimed-mail.jpg',quality=85)
  p.reload();p.locator('#km3114Start').click()
  restored=p.evaluate(R);assert restored==claimed and not p.evaluate("(id)=>km200Claim(id)",item) and not errors,(restored,errors)
  proof.update(claimed=claimed,reopened=restored,blockedClaimAtFull=True,duplicateClaimBlocked=True,errors=errors)
  write('kanit.json',proof);print({'capacity':before['cap'],'item':item,'mailOnAward':True,'failureRollback':reject,'claimedOnce':True})
 finally:write('page-errors.json',errors);c.close()
