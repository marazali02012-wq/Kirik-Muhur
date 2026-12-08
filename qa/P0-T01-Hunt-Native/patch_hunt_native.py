"""Commit hunting-order receipt, experience and wallet in a single native snapshot."""
from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='4f1da4e5d300e8c95a902b2eaa444092410bd30c8b31cb3e2b52dabd1b09f375'
s=raw.decode();i=s.index('function km122Claim(');j=s.index('\n}',i)+3
old=s[i:j];h=old[:old.index(' const old=')]
h=h.replace('function km122Claim(i,now=Date.now()){','function km122Claim(i,now=Date.now()){if(KM220_PREVIEW)return km122ClaimPreview(i,now);',1)
p=s.index('async function km3134Change(');q=s.index('// Lightweight original vector accessories',p)
n=s[p:q];n=n[n.index('  kmP0DropWorld='):n.index('  if(!ok){notify')]
n=n.replace('   state=staged;try{baseStats();}finally{state=owner;}\n','   if(x.levels){state=staged;try{baseStats();staged.player.hp=staged.player.maxHp;staged.player.mp=staged.player.maxMp;}finally{state=owner;}}\n')
n=n.replace('owner.look134=d;owner.mat29=staged.mat29;Object.assign(owner.player,staged.player);','Object.assign(owner,{hunt122:staged.hunt122,level:staged.level,xp:staged.xp,peri165:staged.peri165,cap106:staged.cap106,xp132:staged.xp132});Object.assign(owner.player,staged.player);')
start="""
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return {ok:false,why:'save'};
 const owner=state,staged={...owner,hunt122:d,player:{...owner.player}};
 if(!km213WalletApply(staged,plan))return {ok:false,why:'wallet'};
 o.c=true;
 let capNote;
 const x=km3132Award(staged,r.xp,'side',now,n=>{capNote=n;});
 return (async()=>{const wasPaused=owner.paused;
"""
tail="""  if(!ok)return {ok:false,why:'save'};
  if(capNote)km1106Note(capNote,now);
  km331Gain([['◆','Altın',r.gold],['❖','Ruh tozu',r.dust],['✦','XP',x.xp]]);syncUI();return {ok:true,gold:r.gold,dust:r.dust,xp:x.xp,levels:x.levels};
 })();
}
"""
s=s[:i]+h+start+n+tail+old.replace('function km122Claim(','function km122ClaimPreview(',1)+s[j:]
pairs=[
("function km3132Award(w,n,source,now=Date.now()){","function km3132Award(w,n,source,now=Date.now(),note=km1106Note){"),
("km1106Note({capped:true,cap:c106.cap},now);return {xp:0,levels:0,capped:true};","note({capped:true,cap:c106.cap},now);return {xp:0,levels:0,capped:true};"),
("const r106=km1106Apply(w,granted,now);km1106Note(r106,now);","const r106=km1106Apply(w,granted,now);note(r106,now);"),
("forEach(b=>b.onclick=()=>{const y=body.scrollTop,r=km122Claim(+b.dataset.km122claim);","forEach(b=>b.onclick=async()=>{const y=body.scrollTop;b.disabled=true;const r=await km122Claim(+b.dataset.km122claim);"),
("'Ödül alınamadı.');km3124Category('event',index);body.scrollTop=y;});body.querySelectorAll('[data-km122hunt]')","'Ödül alınamadı.');if(b.isConnected&&!$('modal').classList.contains('hidden')){km3124Category('event',index);body.scrollTop=y;}});body.querySelectorAll('[data-km122hunt]')")
]
for x,y in pairs:assert s.count(x)==1,x;s=s.replace(x,y)
o=s.encode();b.write_bytes(o);print(hashlib.sha256(o).hexdigest())
