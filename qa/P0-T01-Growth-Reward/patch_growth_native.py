"""Commit growth milestone currencies and receipt before changing the UI."""
from hashlib import sha256
from pathlib import Path
import sys

a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='20d27be740073ea3d6fc0d6aa3dd55d6d00a241b2a9c18bd479f000ccdfcca79'
s=raw.decode()
i=s.index('function km3142Claim(');j=s.index('\n',i);old=s[i:j]
k=s.index('async function km195AutoCommit(');e=s.index('\nfunction km195AutoCommitPreview',k)
n=s[k:e];n=n[n.index('  kmP0DropWorld='):n.index(' return true;')]
n=n.replace('owner.skillAuto=order;','Object.assign(owner,{questRewards:staged.questRewards,coins:staged.coins,materials:staged.materials});')
new="""async function km3142Claim(id){
 const g=KM3142_GOALS.find(x=>x.id===id),key='goal3142-'+id;
 if(!g||!km3134Can()||km395Suspended()||km325RewardOpen||state.questRewards.includes(key)||km3142Value(g)<g.max)return false;
 if(KM220_PREVIEW)return km3142ClaimPreview(id);
 const plan=km219GrowthPlan(g);
 if(!plan){notify('Ödül için kaynak kaydı geçersiz.');return false;}
 const fail=()=>{notify('Kayıt doğrulanamadı; gelişim ödülü korunuyor.');return false;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return fail();
 const owner=state,staged={...owner,questRewards:[...owner.questRewards,key]},wasPaused=owner.paused;
 if(!km213WalletApply(staged,plan))return fail();
"""+n+""" syncUI();notify('Gelişim ödülü alındı');return true;
}"""
s=s[:i]+new+'\n'+old.replace('function km3142Claim(', 'function km3142ClaimPreview(',1)+s[j:]
x="b.onclick=()=>{if(ready){km3142Claim(g.id);km3142GoalScreen();}else openModal('equipmentUpgrade');};"
y="b.onclick=async()=>{if(!ready){openModal('equipmentUpgrade');return;}const y=body.scrollTop;b.disabled=true;try{if(await km3142Claim(g.id)&&b.isConnected&&!$('modal').classList.contains('hidden')){km3142GoalScreen();body.scrollTop=y;}}finally{if(b.isConnected)b.disabled=false;}};"
assert s.count(x)==1
o=s.replace(x,y).encode();b.write_bytes(o);print(sha256(o).hexdigest())
