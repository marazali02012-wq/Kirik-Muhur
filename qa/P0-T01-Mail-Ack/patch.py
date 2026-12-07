from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='58ef55232f308921c4f563f4f6e617f0161b8c19d98e3da7104c0d3d68e04f1f'
s=raw.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
rep("function km200Claim(id){if(!km3134Can()||km332Count()>=km200Cap())return false;const m=km200Mail(),i=m.indexOf(id);if(i<0||!itemdefs[id]?.slot)return false;if(m.filter(x=>x===id).length!==1||state.inv.includes(id)||km364Depot().includes(id)||km332Equipped(id)){notify('Eşya kimliği çakışıyor. Ödül postada korundu.');return false;}m.splice(i,1);state.inv.push(id);if(!save(false,null,true)){state.inv.pop();m.splice(i,0,id);notify('Kayıt doğrulanamadı • ödül postada kaldı.');return false;}syncUI();notify(itemdefs[id].name+' çantaya alındı');return true;}", """async function km200Claim(id){
 if(!km3134Can()||km332Count()>=km200Cap()||km3178Resetting)return false;
 const owner=state,m=km200Mail(),i=m.indexOf(id);
 if(i<0||!itemdefs[id]?.slot)return false;
 if(m.filter(x=>x===id).length!==1||state.inv.includes(id)||km364Depot().includes(id)||km332Equipped(id)){notify('Eşya kimliği çakışıyor. Ödül postada korundu.');return false;}
 if(KM220_PREVIEW){m.splice(i,1);state.inv.push(id);if(!save(false,null,true)){state.inv.pop();m.splice(i,0,id);return false;}syncUI();return true;}
 if(!km328Db||!kmCanWriteSave())return false;
 const wasPaused=state.paused, staged={...state,mail200:m.filter((_,j)=>j!==i),inv:[...state.inv,id]};
 kmP0DropWorld=staged;km390Entering=true;state.paused=true;km398SyncGuard();km395Release();
 let raw=null,ok=false;
 try{
  raw=save(false,staged,false,true);
  if(raw){km328Pending=null;km3180Track(raw,false,false);ok=await kmWriteSnapshot(raw);}
  if(ok&&state===owner&&kmCanWriteSave()&&!km3178Resetting){
   owner.mail200=staged.mail200;owner.inv=staged.inv;km328Pending=null;
   try{localStorage.setItem(SAVE_V32,raw);km3180Local=localStorage.getItem(SAVE_V32)===raw;}catch(e){km3180Local=false;}
   km3180Idb=true;km3178MirrorFailed=false;km3180Show();
  }else{ok=false;if(raw){km3180Idb=false;km3178MirrorFailed=true;km3180Show();}}
 }catch(e){ok=false;}
 finally{kmP0DropWorld=null;km390Entering=false;state.paused=wasPaused;km398SyncGuard();}
 if(!ok){notify('Kayıt doğrulanamadı • ödül postada kaldı.');return false;}
 syncUI();notify(itemdefs[id].name+' çantaya alındı');return true;
}""")
rep("body.querySelectorAll('[data-km200claim]').forEach(b=>b.onclick=()=>{const id=km200Mail()[Number(b.dataset.km200claim)];if(id)km200Claim(id);re()})","body.querySelectorAll('[data-km200claim]').forEach(b=>b.onclick=async()=>{const id=km200Mail()[Number(b.dataset.km200claim)];if(id)await km200Claim(id);re()})")
out=s.encode('utf-8')
Path(sys.argv[2]).write_bytes(out)
print('Mail candidate SHA256',hashlib.sha256(out).hexdigest())
