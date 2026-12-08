"""Commit offline minutes, XP, and jade together before showing success."""
import hashlib,sys
from pathlib import Path
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e936d320d97b197126b465a5f12366fe66065df42c4f6a9df91e7164ee2a3717'
s=raw.decode()
i=s.index('function km121Claim(');j=s.index('\n}',i)+3
old=s[i:j]
guard=old[:old.index(' const old=')]
new=guard.replace('function km121Claim(now=Date.now()){','async function km121Claim(now=Date.now()){\n if(KM220_PREVIEW)return km121ClaimPreview(now);',1)+""" if(!km328Db||!kmCanWriteSave()||km3178Resetting)return {ok:false,why:'save'};
 const owner=w,staged={...owner,off121:{at:Math.max(d.at,now),min:0},player:{...owner.player}};
 let capNote;
 const r=km3132Award(staged,rate*d.min,'offline',now,n=>{capNote=n;});
 if(!r.xp)return {ok:false,why:'cap'};
 km1103Gain(staged,Math.floor(d.min/60),now);
 const wasPaused=owner.paused;
"""
k=s.index('  kmP0DropWorld=staged;',s.index('function km122Claim('));e=s.index("  if(!ok)return {ok:false,why:'save'};",k)
tx=s[k:e].replace('if(x.levels)','if(r.levels)').replace('hunt122:staged.hunt122','off121:staged.off121,jade110:staged.jade110')
new+=tx+""" if(!ok)return {ok:false,why:'save'};
 if(capNote)km1106Note(capNote,now);
 syncUI();return {ok:true,xp:r.xp,levels:r.levels,min:d.min};
}
"""
s=s[:i]+new+old.replace('function km121Claim(','function km121ClaimPreview(',1)+s[j:]
x="$('km121Claim').onclick=()=>{const r=km121Claim();"
y="$('km121Claim').onclick=async(e)=>{const b=e.currentTarget;b.disabled=true;const r=await km121Claim();if(!b.isConnected||$('modal').classList.contains('hidden'))return;"
assert s.count(x)==1
b.write_bytes(s.replace(x,y).encode())
