"""Keep tower claim receipt, essence and generated equipment in one write."""
from pathlib import Path
from hashlib import sha256
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='f1a0702a46919168e80491ec7308b8468bd2d3e3c307f02a88b585efcc3ae078'
s=raw.decode()
# Existing callers retain their behavior; a staged item need not exist in the global registry.
i=s.index('function km332Make(');j=s.index('function km332Register(',i)
old=s[i:j]
stage=old.replace('stars=0){','stars=0,wState=state,register=true){').replace('state.classId','wState.classId').replace('++state.gearSeq','++wState.gearSeq').replace('state.gear[uid]=d;itemdefs[uid]=d','wState.gear[uid]=d;if(register)itemdefs[uid]=d')
assert old!=stage and 'if(register)' in stage
s=s[:i]+stage+s[j:]
x="function km200Place(id,w=state){const d=itemdefs[id];"
y="function km200Place(id,w=state){const d=w.gear?.[id]||itemdefs[id];"
assert s.count(x)==1;s=s.replace(x,y)
i=s.index('function km3159Claim(');j=s.index('\n',i);old=s[i:j]
new="""async function km3159Claim(now=Date.now()){
 if(!km3134Can()||km395Suspended()||km325RewardOpen)return false;
 if(KM220_PREVIEW)return km3159ClaimPreview(now);
 const owner=state,a=km3159Daily(owner,now);
 if(!a.allowed)return false;
 const fail=()=>{notify('Kayıt doğrulanamadı; kule ödülü korunuyor.');return false;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return fail();
 const d=km3146San(owner),g=km3163DailyGear(a,owner),next=g?km238FusionSeq(owner):null;
 if(g&&next===null){notify('Eşya kimliği kontrolü gerekli. Ödül korunuyor.');return false;}
 const staged={...owner,fate146:d,inv:[...owner.inv],mail200:[...(owner.mail200||[])],gear:{...owner.gear}};
 let uid=null,mailed=false;
 d.craft.dailyDay=a.day;d.craft.dailyTotal+=a.amount;
 if(g){
  staged.gearSeq=next-1;uid=km332Make(g.slot,g.tier,g.rarity,g.stars||0,staged,false);
  const placed=km200Place(uid,staged);
  if(placed!=='bag'&&placed!=='mail')return fail();
  mailed=placed==='mail';
 }
 const wasPaused=owner.paused;
"""
k=s.index('async function km195AutoCommit(');e=s.index('\nfunction km195AutoCommitPreview',k)
n=s[k:e];n=n[n.index('  kmP0DropWorld='):n.index(' return true;')]
n=n.replace('owner.skillAuto=order;','Object.assign(owner,{fate146:d,inv:staged.inv,mail200:staged.mail200,gear:staged.gear,gearSeq:staged.gearSeq});\n    if(uid)itemdefs[uid]=staged.gear[uid];')
new+=n+""" syncUI();notify(a.amount+' kader özü'+(uid?' + '+itemdefs[uid].name+(mailed?' (ödül postası)':''):'')+' kazanıldı');return true;
}"""
s=s[:i]+new+'\n'+old.replace('function km3159Claim(', 'function km3159ClaimPreview(',1)+s[j:]
x="$('km3159Claim').onclick=()=>{if(km3159Claim())km3159Draw()};"
y="$('km3159Claim').onclick=async e=>{const b=e.currentTarget;b.disabled=true;try{if(await km3159Claim()&&b.isConnected&&!$('modal').classList.contains('hidden'))km3159Draw()}finally{if(b.isConnected)b.disabled=false}};"
assert s.count(x)==1
o=s.replace(x,y).encode();b.write_bytes(o);print(sha256(o).hexdigest())
