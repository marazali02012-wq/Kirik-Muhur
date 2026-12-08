"""Commit fate crafting before applying the visible stock and unlocked stone."""
from hashlib import sha256
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='097b0a4ea3fde045172bc665aff6d076551c29bf70eb2e2458e0669a10fe96dc'
s=raw.decode()
i=s.index('function km3158Craft(');j=s.index('\n',i);old=s[i:j]
rules=old[old.index("if(op==='melt')"):old.index('state.fate146=d;')]
k=s.index('async function km195AutoCommit(');e=s.index('\nfunction km195AutoCommitPreview',k)
n=s[k:e];n=n[n.index('  kmP0DropWorld='):n.index(' return true;')]
n=n.replace('owner.skillAuto=order;','owner.fate146=d;')
new="""async function km3158Craft(op,i){
 if(!km3134Can()||km395Suspended()||km325RewardOpen||!km3146Cleared())return false;
 if(KM220_PREVIEW)return km3158CraftPreview(op,i);
 const owner=state,d=km3146San(owner),r=km3158Resources(owner);
 """+rules+"""
 const fail=()=>{notify('Kayıt doğrulanamadı; kader malzemeleri korundu.');return false;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return fail();
 const staged={...owner,fate146:d},wasPaused=owner.paused;
"""+n+""" syncUI();notify(op==='melt'?'1 kader özü kazanıldı':'Çifte Yankı üretildi');return true;
}"""
s=s[:i]+new+'\n'+old.replace('function km3158Craft(', 'function km3158CraftPreview(',1)+s[j:]
x="""node.querySelectorAll('[data-melt158]').forEach(b=>b.onclick=()=>{if(km3158Craft('melt',Number(b.dataset.melt158)))km3158Screen('melt')});if($('km3158Fuse'))$('km3158Fuse').onclick=()=>{if(km3158Craft('fuse'))km3158Screen('fuse')};"""
y="""const act=async(b,op,i)=>{const y=body.scrollTop;b.disabled=true;try{if(await km3158Craft(op,i)&&b.isConnected&&!$('modal').classList.contains('hidden')){km3158Screen(op);body.scrollTop=y;}}finally{if(b.isConnected)b.disabled=false;}};node.querySelectorAll('[data-melt158]').forEach(b=>b.onclick=()=>act(b,'melt',Number(b.dataset.melt158)));if($('km3158Fuse'))$('km3158Fuse').onclick=e=>act(e.currentTarget,'fuse');"""
assert s.count(x)==1
o=s.replace(x,y).encode();b.write_bytes(o);print(sha256(o).hexdigest())
