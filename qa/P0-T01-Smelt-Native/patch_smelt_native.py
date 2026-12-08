"""Embed guarded native acknowledgement for single and low-item batch smelt."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='2a6d069ff92dd37f0beefa3e917b359fbc0036b240f57b54d4a3b373f5dabcb6'
si=b.index(b'function km332Smelt(');se=b.index(b'\nfunction ',si+1)
bi=b.index(b'function km332SmeltLow(');be=b.index(b'\nfunction ',bi+1)
single=b[si:se];bulk=b[bi:be]
sa=single.index(b'if(i<0');sz=single.index(b'state.inv.splice(i,1);');sa2=single.index(b'||!km213WalletApply',sa)
single=single[:sa2]+b''')return false;return kmSmeltCommit([id],plan,false,[g?id:null]);}'''
single=single.replace(b',gold=state.coins,dust=state.materials;',b';')
bulk=bulk[:bulk.index(b'if(!plan||!km213WalletApply')]+b'if(!plan)return 0;return kmSmeltCommit(ids,plan,true,ids);}'
bulk=bulk.replace(b'const old={inv:[...state.inv],gear:{...state.gear},coins:state.coins,dust:state.materials};',b'')
st=b.index(b'async function km3134Change(');ed=b.index(b'// Lightweight original vector accessories',st)
prev=b[st:ed];a=prev.index(b'  kmP0DropWorld=');z=prev.index(b'  if(!ok){notify',a);native=prev[a:z]
native=native.replace(b'   state=staged;try{baseStats();}finally{state=owner;}\n',b'')
native=native.replace(b'owner.look134=d;owner.mat29=staged.mat29;Object.assign(owner.player,staged.player);',b'owner.inv=staged.inv;owner.gear=staged.gear;')
helper="""function kmSmeltCommit(ids,plan,batch,removeDefs){
 const owner=state,staged={...owner,inv:[...owner.inv],gear:{...owner.gear}},fail=batch?0:false;
 if(!km213WalletApply(staged,plan))return fail;
 for(const id of ids){const i=staged.inv.indexOf(id);if(i<0)return fail;staged.inv.splice(i,1);delete staged.gear[id];}
 const failed=()=>{notify(batch?'Kayıt doğrulanamadı • toplu eritme iptal.':'Kayıt doğrulanamadı • eritme iptal.');return fail;};
 const done=()=>{for(const id of removeDefs)if(id)delete itemdefs[id];km331Gain([['❖','Ruh tozu',plan.dust],['◆','Altın',plan.gold]]);syncUI();if(batch)notify(ids.length+' eşya eritildi');return batch?ids.length:true;};
 if(KM220_PREVIEW){
  const old={inv:owner.inv,gear:owner.gear,coins:owner.coins,materials:owner.materials};
  Object.assign(owner,{inv:staged.inv,gear:staged.gear,coins:staged.coins,materials:staged.materials});
  if(!save(false,null,true)){Object.assign(owner,old);return failed();}return done();
 }
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return failed();
 return (async()=>{
  const wasPaused=owner.paused;
""".encode()+native+b"""  if(!ok)return failed();return done();
 })();
}
"""
b=b[:bi]+bulk+b[be:];b=b[:si]+helper+single+b[se:]
changes={
 b"$('km364Smelt').onclick=()=>{":b"$('km364Smelt').onclick=async()=>{",
 b'{km332SmeltLow(ids);re()}':b'{await km332SmeltLow(ids);re()}',
 b"$('km364Yut').onclick=()=>{":b"$('km364Yut').onclick=async()=>{",
 b'{km332Smelt(id);re()}':b'{await km332Smelt(id);re()}',
 b"$('km332Yut').onclick=()=>{if(km332Smelt(id))":b"$('km332Yut').onclick=async()=>{if(await km332Smelt(id))",
}
for x,y in changes.items():assert b.count(x)==1,x;b=b.replace(x,y)
dst.write_bytes(b);print(hashlib.sha256(b).hexdigest())
