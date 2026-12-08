from pathlib import Path
import sys,hashlib
src,dst=map(Path,sys.argv[1:])
b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='8d9eb0d83a46c295805717c2e9e3fea2996ea6249597bf8017d3ff8004133936'
a=b.index(b'function km1106Buy(now=Date.now()){')
z=b.index(b'function km1106BuyBtn(',a)
frag=b[a:z]
p=frag.index(b" const old={jade110:")
replacement=""" if(KM220_PREVIEW){
  const old={jade110:state.jade110,coins:state.coins,materials:state.materials};if(!km213WalletApply(state,plan))return {ok:false,why:'gold'};
  j.buy++;j.tick++;j.lastAt=Math.max(j.lastAt,now);state.jade110=j;
  if(!save(false,null,true)){Object.assign(state,old);return {ok:false,why:'save'};}
 }else{
  if(!km328Db||!kmCanWriteSave()||km3178Resetting)return {ok:false,why:'save'};
  const owner=state,wasPaused=owner.paused,staged={...owner};
  if(!km213WalletApply(staged,plan))return {ok:false,why:'gold'};
  j.buy++;j.tick++;j.lastAt=Math.max(j.lastAt,now);staged.jade110=j;
  kmP0DropWorld=staged;km390Entering=true;owner.paused=true;km398SyncGuard();km395Release();
  let raw=null,ok=false;
  try{
   raw=save(false,staged,false,true);
   if(raw){km328Pending=null;km3180Track(raw,false,false);ok=await kmWriteSnapshot(raw);}
   if(ok&&state===owner&&kmCanWriteSave()&&!km3178Resetting){
    owner.jade110=staged.jade110;owner.coins=staged.coins;owner.materials=staged.materials;km328Pending=null;
    try{localStorage.setItem(SAVE_V32,raw);km3180Local=localStorage.getItem(SAVE_V32)===raw;}catch(e){km3180Local=false;}
    km3180Idb=true;km3178MirrorFailed=false;km3180Show();
   }else{ok=false;if(raw){km3180Idb=false;km3178MirrorFailed=true;km3180Show();}}
  }catch(e){ok=false;}
  finally{kmP0DropWorld=null;km390Entering=false;if(state===owner)owner.paused=wasPaused;km398SyncGuard();}
  if(!ok)return {ok:false,why:'save'};
 }
 try{syncUI()}catch(e){}return {ok:true,price};}
""".encode()
b=b[:a]+b'async '+frag[:p]+replacement+b[z:]
a=b"$('km1106Buy').onclick=()=>{const r=km1106Buy();"
z=b"$('km1106Buy').onclick=async()=>{const r=await km1106Buy();"
assert b.count(a)==1
b=b.replace(a,z,1)
dst.write_bytes(b)
print(hashlib.sha256(b).hexdigest())
