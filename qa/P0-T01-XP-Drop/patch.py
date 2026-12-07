from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='d49f78195286155690291593e11cf92b14c2cd48653bf539c4f16bdb7840159e'
s=raw.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
rep("let km388Run=null,km390Entering=false;","let km388Run=null,km390Entering=false,kmP0DropWorld=null;")
# Freeze all other save paths until the staged resume deletion is acknowledged.
rep("function save(checkpoint=false,world=null,strict=false,nativeOnly=false){","function save(checkpoint=false,world=null,strict=false,nativeOnly=false){const dropNative=!!kmP0DropWorld&&world===kmP0DropWorld&&nativeOnly===true&&checkpoint===false;if(kmP0DropWorld&&!dropNative)return null;")
rep("(km390Entering&&checkpoint!==true))return;","(km390Entering&&checkpoint!==true&&!dropNative))return;")
rep("if(checkpoint!==true&&(!world||!km388Run||km388Run.status==='active'))throw Error","if(!dropNative&&checkpoint!==true&&(!world||!km388Run||km388Run.status==='active'))throw Error")
rep("function km1105Offer(n=0){const p=state.resume1105;","function km1105Offer(n=0){if(kmP0DropWorld)return;const p=state.resume1105;")
rep("async function km1105Go(){const p=state.resume1105,","async function km1105Go(){if(km390Entering)return false;const p=state.resume1105,")
rep("function km328Reset(){if(typeof KM220_PREVIEW","function km328Reset(){if(kmP0DropWorld)return false;if(typeof KM220_PREVIEW")
rep("function km1105Drop(){if(!state.resume1105)return false;const old=state.resume1105;state.resume1105=null;if(!save(false,null,true)){state.resume1105=old;notify('Kayıt başarısız • mücadele korunuyor');return false;}closeModal();state.paused=false;notify('Yarım kalan mücadele bırakıldı • XP verilmedi');return true;}", """async function km1105Drop(){
 if(!state.resume1105||km390Entering||km388Run||km3178Resetting||km325SaveBlocked)return false;
 if(KM220_PREVIEW){const old=state.resume1105;state.resume1105=null;if(!save(false,null,true)){state.resume1105=old;return false;}closeModal();state.paused=false;return true;}
 if(!km328Db||!kmCanWriteSave()){notify('Kayıt başarısız • mücadele korunuyor');return false;}
 const owner=state,wasPaused=state.paused;
 const staged={...state,resume1105:null};kmP0DropWorld=staged;km390Entering=true;state.paused=true;km398SyncGuard();km395Release();
 let ok=false,raw=null;
 try{
  raw=save(false,staged,false,true);
  if(raw){km328Pending=null;km3180Track(raw,false,false);ok=await kmWriteSnapshot(raw);}
  if(ok&&state===owner&&kmCanWriteSave()&&!km3178Resetting){
   owner.resume1105=null;km328Pending=null;let localOK=false;
   try{localStorage.setItem(SAVE_V32,raw);localOK=localStorage.getItem(SAVE_V32)===raw;}catch(e){}
   km3180Local=localOK;km3180Idb=true;km3178MirrorFailed=false;km3180Show();
  }else{ok=false;if(raw){km3180Idb=false;km3178MirrorFailed=true;km3180Show();}}
 }catch(e){ok=false;}
 finally{kmP0DropWorld=null;km390Entering=false;state.paused=wasPaused;km398SyncGuard();}
 if(!ok){notify('Kayıt başarısız • mücadele korunuyor');return false;}
 closeModal();state.paused=false;notify('Yarım kalan mücadele bırakıldı • XP verilmedi');return true;
}""")
out=s.encode('utf-8')
Path(sys.argv[2]).write_bytes(out)
print('XP drop candidate SHA256',hashlib.sha256(out).hexdigest())
