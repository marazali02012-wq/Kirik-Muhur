from pathlib import Path
import sys,hashlib
raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()=='164a1a9f791a0bd735734f8cb611dd358ef112b7a71e4935b65405b794935c25'
s=raw.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a));s=s.replace(a,b,1)
rep('if(nativeOnly){if(checkpoint!==true)throw Error("Native checkpoint required");return js;}', 'if(nativeOnly){if(checkpoint!==true&&(!world||!km388Run||km388Run.status===\'active\'))throw Error("Native checkpoint required");return js;}')
rep('function km388Finish(status){','''// Boss victory is staged once. An unsuccessful native write retains that same reward
// in memory for retry; neither a second roll nor world exit is allowed before confirmation.
function kmP0BossBlocked(r){return !!r?.kmP0BossCommit&&r.kmP0BossCommit!=='confirmed';}
function kmP0BossPersist(r){
 if(!r||r!==km388Run||r.status!=='won'||km3132IsXP(r.def)||r.kmP0BossCommit==='pending'||r.kmP0BossCommit==='confirmed')return false;
 if(KM220_PREVIEW){r.kmP0BossCommit='confirmed';return true;}
 let raw=r.kmP0BossRaw;
 if(!raw){raw=save(false,r.snapshot,false,true);if(raw)r.kmP0BossRaw=raw;}
 if(!raw||!km328Db||!kmCanWriteSave()){r.kmP0BossCommit='failed';return false;}
 r.kmP0BossCommit='pending';km328Pending=null;km3180Track(raw,false,false);
 const done=ok=>{
  if(r!==km388Run||!kmCanWriteSave()||km3178Resetting)return;
  r.kmP0BossCommit=ok?'confirmed':'failed';km3180Idb=ok;km3178MirrorFailed=!ok;
  if(ok){try{localStorage.setItem(SAVE_V32,raw);km3180Local=localStorage.getItem(SAVE_V32)===raw;}catch(e){km3180Local=false;}}
  km3180Show();if(ok)notify('Boss ödülünün güvenli kaydı doğrulandı');
  if(!r.deathShowing)km388Panel();
 };
 kmWriteSnapshot(raw).then(done,()=>done(false));return true;
}
function kmP0BossPendingPanel(r){
 km394ResetClock();state.paused=true;attackHeld=false;const el=$('modal'),body=$('modalBody');el.classList.remove('hidden','km364open','rewardVisible');body.classList.remove('km364','rewardPanel');el.onclick=null;
 const failed=r.kmP0BossCommit==='failed';body.innerHTML='<h1>ÖDÜL KAYDI</h1><p class="sub">'+(failed?'Güvenli kayıt başarısız. Ödül bu oturumda korunuyor.':'Güvenli kayıt doğrulanıyor…')+'</p><button class="modalAction" id="kmP0BossSaveRetry" '+(failed?'':'disabled')+'>KAYDI TEKRAR DENE</button>';
 $('kmP0BossSaveRetry').onclick=()=>{kmP0BossPersist(r);km388Panel();};
}
function km388Finish(status){''')
rep('km3107Grant(km388Run);save(false,km388Run.snapshot);','km3107Grant(km388Run);km388Run.kmP0BossCommit=\'ready\';kmP0BossPersist(km388Run);')
rep("notify(km3132IsXP(km388Run.def)?(status==='won'?", "if(!kmP0BossBlocked(km388Run))notify(km3132IsXP(km388Run.def)?(status==='won'?")
rep('function km388Panel(){if(!km388Run||km388Run.deathShowing)return;if(km3132IsXP', 'function km388Panel(){if(!km388Run||km388Run.deathShowing)return;if(kmP0BossBlocked(km388Run))return kmP0BossPendingPanel(km388Run);if(km3132IsXP')
rep('function km388Exit(silent=false){if(!km388Run)return false;','function km388Exit(silent=false){if(!km388Run||kmP0BossBlocked(km388Run))return false;')
rep('if (!km328Booted || km3178Resetting || km390Entering) {','if (kmP0BossBlocked(km388Run)) {\n        kmSaveRetryDb = db;\n        return;\n    }\n    if (!km328Booted || km3178Resetting || km390Entering) {')
out=s.encode('utf-8');assert hashlib.sha256(out).hexdigest()=='e7ed5435323c4455178aaf8c2351b0c2cdaf1a268eb066485dd146958e28594f';Path(sys.argv[2]).write_bytes(out);print(hashlib.sha256(out).hexdigest())
