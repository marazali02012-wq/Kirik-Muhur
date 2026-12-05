"""Synthetic narrow candidate: migration/settlement intentionally NOT enabled."""
import hashlib,sys
from pathlib import Path
p,q=map(Path,sys.argv[1:])
raw=p.read_bytes();s=raw.decode()
assert hashlib.sha256(raw).hexdigest()=='dcf0472851420bf92b629711ae6a26efc9207a9f9c47016240d04436dd7a9dee'
base=s;ed=[]
def e(x,y):
 global s
 assert s.count(x)==1,(s.count(x),x[:160]);s=s.replace(x,y,1);ed.append((x,y))
start=s.index('function save(checkpoint=false')
i=s.index('const s={savedAt:Date.now()',start);j=s.index(';const js=JSON.stringify(s);',i)
encoder=s[i:j].replace('savedAt:Date.now()','savedAt:at',1)
e('async function km390Checkpoint(){',Path(__file__).with_name('bridge.js').read_text()+'\nfunction kmQaSerialize(src,checkpoint,at){'+encoder+';return JSON.stringify(s)}\nasync function km390Checkpoint(){')
e(" if(km395Suspended()||km390Entering||km388Run||state.mode!=='game'||!state.classId||state.player.hp<=0||km325RewardOpen)return false;",
 """ if(km395Suspended()||km390Entering||km388Run||state.mode!=='game'||!state.classId||state.player.hp<=0||km325RewardOpen)return false;
 const qa=KM_QA_BRIDGE&&def===KM3132_XPD;
 if(KM_QA_BRIDGE&&!qa)return false;
 const previous=qa&&kmQaEligible()?await kmQaRead():null;
 if(qa&&(!previous||previous.entry||previous.reset||km395Suspended()||km390Entering||km388Run))return false;""")
e(' let safe=false;try{safe=await km390Checkpoint()}catch(e){}finally{km390Entering=false;state.paused=oldPaused;km398SyncGuard();}',
 ' let safe=false;try{safe=qa||await km390Checkpoint()}catch(e){}finally{if(!qa){km390Entering=false;state.paused=oldPaused;km398SyncGuard();}}')
e(" if(km395Suspended()){state.bossLife=oldLedger;state.bossWallet=oldWallet;save();notify('Zindana giriş iptal edildi • dikey ekrana dönüp tekrar dene');return false;}",
 " if(km395Suspended()){state.bossLife=oldLedger;state.bossWallet=oldWallet;if(qa){km390Entering=false;state.paused=oldPaused;km398SyncGuard();return false}save();notify('Zindana giriş iptal edildi • dikey ekrana dönüp tekrar dene');return false;}")
e(" state.targetId=null;state.mode='game';state.autoBattle=true;attackHeld=false;closeModal();paintMiniMap();miniMapLast=performance.now();km388Hud();",
 """ state.targetId=null;state.mode='game';state.autoBattle=true;attackHeld=false;
 if(qa){
   state.autoBattle=false;state.paused=true;
   const seed=crypto.getRandomValues(new Uint32Array(1))[0]||1,used=reserved[def.id].used,reservedAt=reserved[def.id].lastAt;
   const oldLocal=localStorage.getItem(SAVE_V32);
   const x={schema:1,phase:'initial',kind:'xpdungeon',id:crypto.randomUUID(),scene:kmQaCopy(state),
     clock:km388Run.left,battle:kmQaCopy(km388Run.combat),startLevel:snapshot.level,wave:1,seed,used,reservedAt,oldLocal,
     world:kmQaSerialize(snapshot,true,Math.max(Date.now(),JSON.parse(previous.world||'{}').savedAt+1||0))};
   const saved=await kmQaAdmit(previous,x);
   km390Entering=false;km398SyncGuard();
   if(!saved){snapshot.bossLife=oldLedger;snapshot.bossWallet=oldWallet;kmQaRollback(snapshot,runtime,oldPaused);kmQaStatus={phase:'rejected'};return false;}
   km388Run.qaInitial=x.id;km388Run.qaSeed=seed;kmQaDisplay();return true;
 }
 closeModal();paintMiniMap();miniMapLast=performance.now();km388Hud();""")
e("$('km3132Enter').onclick=()=>km388Start(def);body.scrollTop=0;","$('km3132Enter').onclick=()=>km388Start(def);if(KM_QA_BRIDGE&&def===KM3132_XPD)void kmQaButton($('km3132Enter'));body.scrollTop=0;")
e("function save(checkpoint=false,world=null,strict=false){if(!KM220_PREVIEW", "function save(checkpoint=false,world=null,strict=false){if(KM_QA_BRIDGE&&kmQaBootRow)return null;if(!KM220_PREVIEW")
e(" km328Booted=true;if(!km3177BootUnsafe){if(!restore())state.mode='select';else{if(km328FromIdb)",""" if(KM_QA_BRIDGE&&km328Db&&!km3177BootUnsafe){
  const a=await kmQaRead();
  if(a?.entry&&kmQaValidRow(a.entry,a.world))kmQaBootRow=a.entry;
  else if(a?.entry)km3177Block('QA aktif kayıt çelişkili; iki kopya korunuyor.');
 }
 km328Booted=true;if(!km3177BootUnsafe){if(!restore())state.mode='select';else{if(km328FromIdb)""")
e("function km394Clock(n){const run=km388Run;", "function km394Clock(n){if(kmQaFrozen())return;const run=km388Run;")
e('if(app)app.inert=KM395_ROTATED.matches||km390Entering;', 'if(app)app.inert=KM395_ROTATED.matches||km390Entering||kmQaFrozen();')
e("function tick(dt){if(state.mode!=='game'||state.paused)return;", "function tick(dt){if(state.mode!=='game'||state.paused||kmQaFrozen())return;")
for a,b in reversed(ed):s=s.replace(b,a,1)
assert s==base
out=base
for a,b in ed:out=out.replace(a,b,1)
q.write_text(out)
print(hashlib.sha256(q.read_bytes()).hexdigest())
