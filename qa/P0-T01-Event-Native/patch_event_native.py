"""Commit daily/weekly receipts and their rewards together before UI success."""
from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='af3c2274aee29e128ba3456891ed56cbf1f9ee945a87b9b72ab7e3b81ce71f52'
s=raw.decode()
ia=s.index('function km3131Claim(');ja=s.index('// G04 (V20): reward centre',ia)
ib=s.index('function km204ClaimAll(');jb=s.index('\n}',s.index(' return {ok:true,n:got.length,gold,dust,fly:flyGot};',ib))+2
old=s[ia:ja];batch=s[ib:jb];assert batch.endswith('}') and old.rstrip().endswith('}')
a1=old.index(' const prev=');a2=old.index(" (r.type");a3=old.index(' if(!km213WalletApply',a2)
single=old[:a1]+old[a2:a3]+""" return kmEventRewardSave(d,plan,r.fly||0,flyGot=>{notify('Ödül alındı: '+r.name);return true;},()=>{notify('Kayıt doğrulanamadı; ödül iptal edildi.');return false;});
}
"""
new_batch=batch[:batch.index(' const prev=')]+""" return kmEventRewardSave(d,plan,fly,flyGot=>({ok:true,n:got.length,gold,dust,fly:flyGot}),()=>({ok:false,why:'save'}));
}"""
p=s.index('async function km3134Change(');q=s.index('// Lightweight original vector accessories',p)
n=s[p:q];n=n[n.index('  kmP0DropWorld='):n.index('  if(!ok){notify')]
n=n.replace('   state=staged;try{baseStats();}finally{state=owner;}\n','').replace('owner.look134=d;owner.mat29=staged.mat29;Object.assign(owner.player,staged.player);','owner.event131=staged.event131;owner.fly1010=staged.fly1010;')
helper="""function kmEventRewardSave(ledger,plan,fly,finish,failed){
 const owner=state,fly0=km1010Count(owner),staged={...owner,event131:ledger,fly1010:Math.min(KM1010.cap,fly0+fly)};
 if(!km213WalletApply(staged,plan))return failed();
 const done=()=>{const flyGot=staged.fly1010-fly0;km331Gain([['◆','Altın',plan.gold],['❖','Ruh tozu',plan.dust],['⇪','Uçan Ayakkabı',flyGot]]);if(flyGot&&typeof km1010Sync==='function')km1010Sync();return finish(flyGot);};
 if(KM220_PREVIEW){
  const old={event131:owner.event131,fly1010:owner.fly1010,coins:owner.coins,materials:owner.materials};
  Object.assign(owner,{event131:ledger,fly1010:staged.fly1010,coins:staged.coins,materials:staged.materials});
  if(!save(false,null,true)){Object.assign(owner,old);return failed();}return done();
 }
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return failed();
 return (async()=>{const wasPaused=owner.paused;
"""+n+"""  if(!ok)return failed();return done();
 })();
}
"""
s=s[:ib]+new_batch+s[jb:];s=s[:ia]+helper+single+s[ja:]
pairs=[
("forEach(b=>b.onclick=()=>{const y=body.scrollTop;km3131Claim(b.dataset.km3131claim);km3124Category('event',index);body.scrollTop=y;});","forEach(b=>b.onclick=async()=>{const y=body.scrollTop;b.disabled=true;try{await km3131Claim(b.dataset.km3131claim);}finally{if(b.isConnected&&!$('modal').classList.contains('hidden')){km3124Category('event',index);body.scrollTop=y;}}});"),
("$('km204All').onclick=()=>{const r=km204ClaimAll();","$('km204All').onclick=async e=>{const b=e.currentTarget;b.disabled=true;const r=await km204ClaimAll();"),
(":'Ödül alınamadı.');km3124Category('event',index);};",":'Ödül alınamadı.');if(b.isConnected&&!$('modal').classList.contains('hidden'))km3124Category('event',index);};")
]
for x,y in pairs:assert s.count(x)==1,x;s=s.replace(x,y)
o=s.encode();b.write_bytes(o);print(hashlib.sha256(o).hexdigest())
