"""Preserve consumed gear and publish new generated gear only after native ACK."""
from pathlib import Path
from hashlib import sha256
import sys
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes()
assert sha256(raw).hexdigest()=='75e19bb96e2c5edc0949628124fe04909fa5d3b423e2ccb39ab0ea49c2fe78e8'
s=raw.decode()
i=s.index('function km3162Fuse(');j=s.index('function km3162UI(',i)
old=s[i:j];first=old.splitlines()[0]
assert 'return null;' in first
fixed=first.replace('function km3162Fuse','async function km3162Fuse').replace('!km3134Can()||','!km3134Can()||km395Suspended()||km325RewardOpen||')+'''
 if(KM220_PREVIEW)return km3162FusePreview(slot,tier,rar,ids);
 const owner=state,fail=()=>{notify('Kayıt doğrulanamadı • füzyon iptal.');return null;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return fail();
 const plan=km213WalletPlan(owner,"fusion",r.gold,r.dust),next=km238FusionSeq(owner);
 if(!plan||next===null)return null;
 const used=new Set(ids),staged={...owner,inv:owner.inv.filter(id=>!used.has(id)),gear:{...owner.gear},gearSeq:next-1};
 if(!km213WalletApply(staged,plan))return null;
 const uid=km332Make(slot,tier,r.output.rarity,r.output.stars,staged,false);
 for(const id of used)delete staged.gear[id];
 staged.inv.push(uid);
 const wasPaused=owner.paused;
 kmP0DropWorld=staged;km390Entering=true;owner.paused=true;km398SyncGuard();km395Release();
 let raw=null,ok=false;
 try{
  raw=save(false,staged,false,true);
  if(raw){km328Pending=null;km3180Track(raw,false,false);ok=await kmWriteSnapshot(raw);}
  if(ok&&state===owner&&kmCanWriteSave()&&!km3178Resetting){
   Object.assign(owner,{inv:staged.inv,gear:staged.gear,gearSeq:staged.gearSeq,coins:staged.coins,materials:staged.materials});
   for(const id of used)delete itemdefs[id];
   itemdefs[uid]=staged.gear[uid];km328Pending=null;
   try{localStorage.setItem(SAVE_V32,raw);km3180Local=localStorage.getItem(SAVE_V32)===raw;}catch(e){km3180Local=false;}
   km3180Idb=true;km3178MirrorFailed=false;km3180Show();
  }else{ok=false;if(raw){km3180Idb=false;km3178MirrorFailed=true;km3180Show();}}
 }catch(e){ok=false;}
 finally{kmP0DropWorld=null;km390Entering=false;if(state===owner)owner.paused=wasPaused;km398SyncGuard();}
 if(!ok)return fail();
 syncUI();notify('Füzyon tamamlandı: '+itemdefs[uid].name);return uid;
}
'''
s=s[:i]+fixed+old.replace('function km3162Fuse(','function km3162FusePreview(',1)+s[j:]
x="$('km3162Do').onclick=()=>{const uid=km3162Fuse(km3162Slot,km3162Tier,km3162Rarity,[...km3162Selected]);if(uid){km3162Last=uid;km3162Selected=[];}rerender()};"
y="$('km3162Do').onclick=e=>km3148RunAction(e.currentTarget,body,async()=>{const uid=await km3162Fuse(km3162Slot,km3162Tier,km3162Rarity,[...km3162Selected]);if(!uid)return false;km3162Last=uid;km3162Selected=[];return true;},km3162UI);"
assert s.count(x)==1;s=s.replace(x,y)
o=s.encode();b.write_bytes(o);print(sha256(o).hexdigest())
