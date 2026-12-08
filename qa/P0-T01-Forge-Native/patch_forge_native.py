"""Gate real forge balance, stones, slot and stat changes on native commit."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='ac3d3dc590b75f11c798a6746d6fc06e884881e9fe5c73d1cbe736aef38a6cba'
i=b.index(b'function km332Enhance(');j=b.index(b'function kmSmeltCommit(',i)
old=b[i:j];preview=old.replace(b'function km332Enhance(id,limit=1)',b'function km332EnhancePreview(id,limit=1)',1)
a=b.index(b'async function km3134Change(');z=b.index(b'// Lightweight original vector accessories',a)
native=b[a:z];native=native[native.index(b'  kmP0DropWorld='):native.index(b'  if(!ok){notify')]
native=native.replace(b'owner.look134=d;owner.mat29=staged.mat29;Object.assign(owner.player,staged.player);',b'owner.slotEn=staged.slotEn;owner.sideStats=staged.sideStats;owner.mat29=staged.mat29;Object.assign(owner.player,staged.player);')
new=b"""function km332Enhance(id,limit=1){
 if(KM220_PREVIEW)return km332EnhancePreview(id,limit);
 const plan=km218ForgePlan(id,limit);if(!plan){notify('Y\xc3\xbckseltme i\xc3\xa7in ekipman, kaynak veya kademe uygun de\xc4\x9fil.');return null;}
 const owner=state,{k,l,count,wallet,stones}=plan,forge=owner.sideStats?.forge;
 if(owner.sideStats&&(!Number.isSafeInteger(forge??0)||forge<0||!Number.isSafeInteger((forge||0)+count)))return null;
 const failed=()=>{notify('Kay\xc4\xb1t do\xc4\x9frulanamad\xc4\xb1 \xe2\x80\xa2 y\xc3\xbckseltme iptal.');return null;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return failed();
 const staged={...owner,slotEn:{...owner.slotEn},sideStats:owner.sideStats?{...owner.sideStats}:owner.sideStats,player:{...owner.player}};
 if(!km213WalletApply(staged,wallet)||stones&&!km29Take(staged,'upgrade_stone',stones))return null;
 staged.slotEn[k]=l+count;if(staged.sideStats)staged.sideStats.forge=(forge||0)+count;
 return (async()=>{
  const wasPaused=owner.paused;
"""+native+b"""  if(!ok)return failed();
  if(owner.sideStats)km324CheckSideRewards();notify(KM332_SLOTS[k].n+' yuvas\xc4\xb1 +'+(l+count));syncUI();return id;
 })();
}
"""
b=b[:i]+new+preview+b[j:]
changes={
 b"$('km364UpOne').onclick=()=>{km332Enhance(state.equipment[km364UpgradeSlot]);re()}":b"$('km364UpOne').onclick=async()=>{await km332Enhance(state.equipment[km364UpgradeSlot]);re()}",
 b"$('km364UpTen').onclick=()=>{km332Enhance(state.equipment[km364UpgradeSlot],10);re()}":b"$('km364UpTen').onclick=async()=>{await km332Enhance(state.equipment[km364UpgradeSlot],10);re()}",
 b"$('km332En').onclick=()=>{km332Sel=km332Enhance(id)||id;re()}":b"$('km332En').onclick=async()=>{km332Sel=(await km332Enhance(id))||id;re()}"
}
for x,y in changes.items():assert b.count(x)==1,x;b=b.replace(x,y)
dst.write_bytes(b);print(hashlib.sha256(b).hexdigest())
