from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='86f567f090bec9244e61ceea677dbd107736bd126767568105d782b8e45875d9'
s=raw.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
rep("function km364Transfer(id,from){if(!km3134Can()||!['bag','depot'].includes(from))return false;const a=from==='depot'?km364Depot():state.inv,b=from==='depot'?state.inv:km364Depot(),d=itemdefs[id];if(!d||!d.slot||a.filter(x=>x===id).length!==1||km200Mail().includes(id)||km332Equipped(id))return false;if(from==='depot'?km332Count()>=km200Cap():b.length>=km200Cap('depot')){notify(from==='depot'?'Çanta dolu':'Depo dolu');return false}if(b.includes(id)){notify('Bu eşya zaten mevcut');return false}const i=a.indexOf(id);a.splice(i,1);b.push(id);if(!save(false,null,true)){b.pop();a.splice(i,0,id);notify('Kayıt doğrulanamadı • taşıma iptal.');return false;}syncUI();return true}", """async function km364Transfer(id,from){
 if(!km3134Can()||km3178Resetting||!['bag','depot'].includes(from))return false;
 const owner=state,a=from==='depot'?km364Depot():state.inv,b=from==='depot'?state.inv:km364Depot(),d=itemdefs[id];
 if(!d||!d.slot||a.filter(x=>x===id).length!==1||km200Mail().includes(id)||km332Equipped(id))return false;
 if(from==='depot'?km332Count()>=km200Cap():b.length>=km200Cap('depot')){notify(from==='depot'?'Çanta dolu':'Depo dolu');return false}
 if(b.includes(id)){notify('Bu eşya zaten mevcut');return false}
 const i=a.indexOf(id);
 if(KM220_PREVIEW){a.splice(i,1);b.push(id);if(!save(false,null,true)){b.pop();a.splice(i,0,id);return false;}syncUI();return true;}
 if(!km328Db||!kmCanWriteSave())return false;
 const wasPaused=state.paused,staged={...state,inv:[...state.inv],depot:[...km364Depot()]};
 const sa=from==='depot'?staged.depot:staged.inv,sb=from==='depot'?staged.inv:staged.depot;
 sa.splice(i,1);sb.push(id);
 kmP0DropWorld=staged;km390Entering=true;state.paused=true;km398SyncGuard();km395Release();
 let raw=null,ok=false;
 try{
  raw=save(false,staged,false,true);
  if(raw){km328Pending=null;km3180Track(raw,false,false);ok=await kmWriteSnapshot(raw);}
  if(ok&&state===owner&&kmCanWriteSave()&&!km3178Resetting){
   owner.inv=staged.inv;owner.depot=staged.depot;km328Pending=null;
   try{localStorage.setItem(SAVE_V32,raw);km3180Local=localStorage.getItem(SAVE_V32)===raw;}catch(e){km3180Local=false;}
   km3180Idb=true;km3178MirrorFailed=false;km3180Show();
  }else{ok=false;if(raw){km3180Idb=false;km3178MirrorFailed=true;km3180Show();}}
 }catch(e){ok=false;}
 finally{kmP0DropWorld=null;km390Entering=false;state.paused=wasPaused;km398SyncGuard();}
 if(!ok){notify('Kayıt doğrulanamadı • taşıma iptal.');return false;}
 syncUI();return true;
}""")
rep("if($('km364Store'))$('km364Store').onclick=()=>{km364Transfer(id,'bag');re()};if($('km364Take'))$('km364Take').onclick=()=>{km364Transfer(id,'depot');re()}","if($('km364Store'))$('km364Store').onclick=async()=>{await km364Transfer(id,'bag');re()};if($('km364Take'))$('km364Take').onclick=async()=>{await km364Transfer(id,'depot');re()}")
out=s.encode('utf-8')
Path(sys.argv[2]).write_bytes(out)
print('Depot candidate SHA256',hashlib.sha256(out).hexdigest())
