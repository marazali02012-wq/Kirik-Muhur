"""Keep existing skill-level costs and damage formulas, wait for native commit."""
from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ed2f8667c02eaa7fe00beffac17a9328b143a6ad888004451069f8a14f78a760'
s=raw.decode();i=s.index('function km333Up(');j=s.index('// FBX12: existing guardian',i)
old=s[i:j];h=old[:old.index('state.coins-=c.gold;')]
h=h.replace('function km333Up(id){','function km333Up(id){if(KM220_PREVIEW)return km333UpPreview(id);',1)
p=s.index('async function km3134Change(');q=s.index('// Lightweight original vector accessories',p)
n=s[p:q];n=n[n.index('  kmP0DropWorld='):n.index('  if(!ok){notify')]
n=n.replace('   state=staged;try{baseStats();}finally{state=owner;}\n','').replace('owner.look134=d;owner.mat29=staged.mat29;Object.assign(owner.player,staged.player);','owner.skillLv=staged.skillLv;')
pre="""
 const owner=state;
 const failed=()=>{notify('Kayıt doğrulanamadı • yükseltme iptal.');return false;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return failed();
 const staged={...owner,coins:owner.coins-c.gold,materials:owner.materials-c.toz,skillLv:{...owner.skillLv,[id]:l+1}};
 return (async()=>{const wasPaused=owner.paused;
"""
post="""  if(!ok)return failed();
  notify(km333Def(id).n+' Sv'+(l+1));km331Banner(km333Def(id).n.toLocaleUpperCase('tr-TR')+' SV'+(l+1));syncUI();return true;
 })();
}
"""
s=s[:i]+h+pre+n+post+old.replace('function km333Up(','function km333UpPreview(',1)+s[j:]
x="body.querySelectorAll('[data-up]').forEach(b=>b.onclick=()=>{km333Up(b.dataset.up);re()});"
y="body.querySelectorAll('[data-up]').forEach(b=>b.onclick=async()=>{b.disabled=true;try{await km333Up(b.dataset.up);}finally{if(b.isConnected&&!$('modal').classList.contains('hidden'))re();}});"
assert s.count(x)==1;s=s.replace(x,y)
o=s.encode();b.write_bytes(o);print(hashlib.sha256(o).hexdigest())
