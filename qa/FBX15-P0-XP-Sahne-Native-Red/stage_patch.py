from pathlib import Path
import sys,hashlib
src,dst=map(Path,sys.argv[1:]);raw=src.read_bytes();s=raw.decode();changes=[]
assert hashlib.sha256(raw).hexdigest()=='22cd546e5c5d8ba1e74b80fce62190b56fb3047d9fe6377b0b2c131128a78878'
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
edit("function save(checkpoint=false,world=null,strict=false){","function save(checkpoint=false,world=null,strict=false,serializeOnly=false){")
edit("const js=JSON.stringify(s);if(typeof KM220_PREVIEW", "const js=JSON.stringify(s);if(serializeOnly)return js;if(typeof KM220_PREVIEW")
edit("""   if(xp&&staged){
     if(km395Suspended()||!kmCanWriteSave())safe=false;
     else{state.xpEntryPending155=null;safe=await km390Checkpoint();}
   }""","""   if(xp&&staged)safe=!km395Suspended()&&kmCanWriteSave();""")
edit(" const snapshot=state;\n const runtime={moveTarget,path,pathDestination,flash,deathFX,km329Shots,km329Glow,km336FightT,km336Rode,km337Chan,km330Bubble,km330Screen,km325SaveClock,km387People,km387InVillage,worldLog:km391LogSnapshot()};",""" const snapshot=state;
 if(staged){km390Entering=true;km398SyncGuard();closeModal();snapshot.paused=oldPaused;}
 const runtime={moveTarget,path,pathDestination,flash,deathFX,km329Shots,km329Glow,km336FightT,km336Rode,km337Chan,km330Bubble,km330Screen,km325SaveClock,km387People,km387InVillage,worldLog:km391LogSnapshot()};""")
edit("km388Run={snapshot,runtime,def,status:'active',left:def.time", "km388Run={snapshot,runtime,def,status:staged?'preparing':'active',left:def.time")
edit("state.targetId=null;state.mode='game';state.autoBattle=true;attackHeld=false;closeModal();paintMiniMap();","state.targetId=null;state.mode='game';state.autoBattle=!staged;attackHeld=false;if(staged){state.paused=true;}else closeModal();paintMiniMap();")
edit("km391ToastClear();notify(def.name+' başladı');return true;\n}", """km391ToastClear();
 if(staged){
   const run=km388Run;let confirmed=false;
   try{
     if(await kmXPStagePaint(run)){
       confirmed=await kmXPStageCommit(snapshot);
     }
   }catch(e){confirmed=false;}
   km390Entering=false;km398SyncGuard();
   if(!confirmed){
     km388Exit(true);
     notify('XP girişi bekliyor • aynı hakla tekrar açabilirsin');
     return false;
   }
   state.xpEntryPending155=null;run.status='active';state.paused=false;state.autoBattle=true;
   state.lastTick=performance.now();km394ResetClock();km388Hud();
 }
 notify(def.name+' başladı');return true;
}
function kmXPStagePaint(run){
 return new Promise(resolve=>{
   let done=false,frame=0;
   const finish=ok=>{if(done)return;done=true;cancelAnimationFrame(frame);clearTimeout(timer);document.removeEventListener('visibilitychange',onVisibility);resolve(ok);};
   const ready=()=>km388Run===run&&km390Entering&&kmCanWriteSave()&&!km395Suspended()&&$('modal').classList.contains('hidden')&&$('game').getBoundingClientRect().height>0;
   const onVisibility=()=>{if(km395Suspended())finish(false);};
   const timer=setTimeout(()=>finish(false),1600);
   document.addEventListener('visibilitychange',onVisibility);
   if(!ready()){finish(false);return;}
   frame=requestAnimationFrame(()=>{if(!ready()){finish(false);return;}frame=requestAnimationFrame(()=>finish(ready()));});
 });
}
async function kmXPStageCommit(snapshot){
 if(!kmCanWriteSave()||km395Suspended())return false;
 const js=save(true,{...snapshot,xpEntryPending155:null},false,true);
 if(typeof js!=='string')return false;
 // Keep the pending bytes in localStorage while the native commit is unconfirmed.
 let idbOK=false;
 if(km328Db){km328Pending=null;idbOK=await kmWriteSnapshot(js);}
 if(!kmCanWriteSave())return false;
 let localOK=false;
 if(idbOK||!km395Suspended()){
   try{localStorage.setItem(SAVE_V32,js);localOK=localStorage.getItem(SAVE_V32)===js;}catch(e){}
 }
 if(!idbOK&&!localOK)return false;
 snapshot.xpEntryPending155=null;
 km3180Track(js,localOK,idbOK);
 return true;
}""")
edit("if(km3132IsXP(km388Run.def)){ $('questTitle').textContent=km388Run.def.name.toLocaleUpperCase('tr');$('questDesc').textContent=km388Run.status==='active'?","""if(km3132IsXP(km388Run.def)){ $('questTitle').textContent=km388Run.def.name.toLocaleUpperCase('tr');
 if(km388Run.status==='preparing'){$('battleToggle').textContent='HAZIRLANIYOR';$('trackBtn').textContent='GİRİŞ KAYDEDİLİYOR';$('questDesc').textContent='Savaş ve süre beklemede';return;}
 $('questDesc').textContent=km388Run.status==='active'?""")
# Guards for keyboard/menu handlers which are not native descendants of an inert element.
edit("function km388Panel(){if(!km388Run||km388Run.deathShowing)return;","function km388Panel(){if(!km388Run||km388Run.deathShowing||km388Run.status==='preparing')return;")
t=s
for a,b in reversed(changes):t=t.replace(b,a,1)
assert t.encode()==raw
dst.write_bytes(s.encode())
print(hashlib.sha256(dst.read_bytes()).hexdigest())
