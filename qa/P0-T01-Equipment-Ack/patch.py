"""Native-ack equipment candidate; exact anchors, no save schema or stat formula change."""
from pathlib import Path
import sys, hashlib
s=Path(sys.argv[1]).read_text('utf-8')
assert 'kmP0DropWorld' in s and 'function kmWriteSnapshot(snapshot)' in s

def rep(a,b):
 global s
 assert s.count(a)==1, (a[:100],s.count(a))
 s=s.replace(a,b,1)
start=s.index('function km332Equip(id){')
end=s.index('function km332Clone(id)',start)
old=s[start:end]
assert 'if(!save(false,null,true))' in old and 'km237Candidate(state,id)' in old
new='''async function km332Equip(id){
 if(!km3134Can()||km3178Resetting)return false;
 const d=typeof id==='string'&&kmHasOwn(itemdefs,id)?itemdefs[id]:null;
 if(!d||!KM332_SLOT_ORDER.includes(d.slot))return false;
 if(!state.inv.includes(id)){notify("Eşya çantada yok");return false}
 if(state.equipment[d.slot]!==id&&!km237Candidate(state,id)){notify(d.req&&state.level<d.req?"Seviye "+d.req+" gerekir":"Ekipman sınıfı, yuvası veya sahipliği uygun değil");return false}
 const owner=state,old=owner.equipment[d.slot];
 if(KM220_PREVIEW){
  const hp=owner.player.hp,mp=owner.player.mp;owner.equipment[d.slot]=old===id?null:id;baseStats();
  if(!save(false,null,true)){owner.equipment[d.slot]=old;baseStats();owner.player.hp=hp;owner.player.mp=mp;syncUI();return false;}
 }else{
  if(!km328Db||!kmCanWriteSave())return false;
  const wasPaused=owner.paused,staged={...owner,equipment:{...owner.equipment},player:{...owner.player}};
  staged.equipment[d.slot]=old===id?null:id;
  kmP0DropWorld=staged;km390Entering=true;owner.paused=true;km398SyncGuard();km395Release();
  let raw=null,ok=false;
  try{
   // The existing stat calculation reads global state; swap only for a synchronous calculation.
   state=staged;try{baseStats();}finally{state=owner;}
   raw=save(false,staged,false,true);
   if(raw){km328Pending=null;km3180Track(raw,false,false);ok=await kmWriteSnapshot(raw);}
   if(ok&&state===owner&&kmCanWriteSave()&&!km3178Resetting){
    owner.equipment=staged.equipment;Object.assign(owner.player,staged.player);km328Pending=null;
    try{localStorage.setItem(SAVE_V32,raw);km3180Local=localStorage.getItem(SAVE_V32)===raw;}catch(e){km3180Local=false;}
    km3180Idb=true;km3178MirrorFailed=false;km3180Show();
   }else{ok=false;if(raw){km3180Idb=false;km3178MirrorFailed=true;km3180Show();}}
  }catch(e){ok=false;}
  finally{kmP0DropWorld=null;km390Entering=false;if(state===owner)owner.paused=wasPaused;km398SyncGuard();}
  if(!ok){notify("Kayıt doğrulanamadı • kuşanma iptal.");return false;}
 }
 if(d.slot==='helm'&&km377Active()){km377Ready('idle');km377Ready('walk')}if(d.slot==='armor'||d.slot==='helm')km378Warm();if(['gloves','boots','helm'].includes(d.slot))km379Warm();if(['talisman','helm'].includes(d.slot))km380Warm();syncUI();return true;
}
'''
rep(old,new)
rep('const done=(equip)=>{clearInterval(km331EquipTimer);box.hidden=true;if(equip&&km331Better(id)&&state.equipment[d.slot]!==id&&km332Equip(id))','const done=async(equip)=>{clearInterval(km331EquipTimer);box.hidden=true;if(equip&&km331Better(id)&&state.equipment[d.slot]!==id&&await km332Equip(id))')
rep("$('km364Equip').onclick=()=>{if(state.inv.includes(id))km332Equip(id);re()}","$('km364Equip').onclick=async()=>{if(state.inv.includes(id))await km332Equip(id);re()}")
rep("box.querySelector('[data-equip]').onclick=()=>{km332Equip(id);re()}","box.querySelector('[data-equip]').onclick=async()=>{await km332Equip(id);re()}")
rep("$('km3162Equip').onclick=()=>{if(km381Allowed(km3162Last)&&!km332Equipped(km3162Last))km332Equip(km3162Last);rerender()}","$('km3162Equip').onclick=async()=>{if(km381Allowed(km3162Last)&&!km332Equipped(km3162Last))await km332Equip(km3162Last);rerender()}")
out=s.encode('utf-8');Path(sys.argv[2]).write_bytes(out);print('Equipment ACK SHA256',hashlib.sha256(out).hexdigest())
