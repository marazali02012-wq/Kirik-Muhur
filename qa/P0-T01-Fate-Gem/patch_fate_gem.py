"""Publish fate/gem changes (including gem journal) after native IndexedDB ACK."""
from pathlib import Path
from hashlib import sha256
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='6bec43352ea8e318a297859a2436f3706985ba60dea9d0362d3b4bfa4d24cf0a'
s=raw.decode()
def unique(x,y):
 global s
 assert s.count(x)==1,x
 s=s.replace(x,y)
for name,target,preview,block in [('km3133Change','let km3133Selected','km3133ChangePreview','gem133'),('km3146Change','let km3146Slot','km3146ChangePreview','fate146')]:
 i=s.index('function '+name+'(');e=s.index(target,i)
 old=s[i:e]
 fixed=old.replace('return false;const d=' if block=='gem133' else 'return false;const old=', 'return false;if(KM220_PREVIEW)return '+preview+(' (action,id,slot);const d=' if block=='gem133' else '(op,slot,id);const old='),1)
 if block=='gem133':
  fixed=fixed.replace('if(!km3133Can())','if(!km3133Can()||km395Suspended()||km325RewardOpen)').replace('old=state.gem133,coins=state.coins,dust=state.materials,hp=state.player.hp,mp=state.player.mp,oldJournal=state.gemJournal217;','oldJournal=state.gemJournal217;let gold=0,dust=0;').replace('||!km213WalletApply(state,plan))return false;',' )return false;gold=plan.gold;dust=plan.dust;')
  fixed=fixed[:fixed.index(' state.gem133=d;')]+""" return kmP0CommitGrowthLook('gem133',d,gold,dust,'Mücevher işlemi tamamlandı',true,journal);
}
"""
 else:
  fixed=fixed.replace('if(!km3134Can()||','if(!km3134Can()||km395Suspended()||km325RewardOpen||').replace('const old=state.fate146,d=km3146San(),coins=state.coins,dust=state.materials,hp=state.player.hp,mp=state.player.mp;','const d=km3146San();let gold=0,dust=0;').replace('if(!plan||!km213WalletApply(state,plan))return false;','if(!plan)return false;gold=plan.gold;dust=plan.dust;')
  fixed=fixed[:fixed.index(' state.fate146=d;')]+""" return kmP0CommitGrowthLook('fate146',d,gold,dust,'Kader güncellendi');
}
"""
 assert preview in fixed and 'km213WalletApply' not in fixed
 s=s[:i]+fixed+old.replace('function '+name+'(','function '+preview+'(',1)+s[e:]
unique('async function kmP0CommitGrowthLook(key,next,gold,dust,msg,stats=true){','async function kmP0CommitGrowthLook(key,next,gold,dust,msg,stats=true,gemJournal=null){')
i=s.index('async function kmP0CommitGrowthLook');e=s.index('function km3148CanChange',i)
h=s[i:e]
assert h.count('  kmP0DropWorld=staged;')==1 and h.count('owner[key]=next;')==1
h=h.replace('  kmP0DropWorld=staged;',' if(key===\'gem133\')staged.gemJournal217=gemJournal;\n  kmP0DropWorld=staged;').replace('owner[key]=next;','owner[key]=next;if(key===\'gem133\')owner.gemJournal217=staged.gemJournal217;')
s=s[:i]+h+s[e:]
unique("$(id).onclick=()=>{if(km3146Change(op,km3146Slot,km3146Stone))km3146Fate()};","$(id).onclick=e=>km3148RunAction(e.currentTarget,body,()=>km3146Change(op,km3146Slot,km3146Stone),km3146Fate);")
unique("b.onclick=()=>{km3133Change(b.dataset.gact,b.dataset.gact==='remove'?current:km3133Stone,km3133Selected);rerender()}","b.onclick=()=>km3148RunAction(b,body,()=>km3133Change(b.dataset.gact,b.dataset.gact==='remove'?current:km3133Stone,km3133Selected),()=>km3133UI(kind))")
unique("b.onclick=()=>{if(km3133Change('craft',b.dataset.gcraft))km3133Stone=b.dataset.gcraft;rerender()}","b.onclick=()=>km3148RunAction(b,body,()=>km3133Change('craft',b.dataset.gcraft),()=>{km3133Stone=b.dataset.gcraft;km3133UI(kind)})")
o=s.encode();b.write_bytes(o);print(sha256(o).hexdigest())
