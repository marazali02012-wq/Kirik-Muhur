"""Use one durable progression path for divine and meridian actions."""
from hashlib import sha256
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='d1d243d3e87b8cfe25168ac2729455362fa8c26cc759dd2b99b8370a6929f531'
s=raw.decode()
k=s.index('async function km3135Change(');e=s.index('\nfunction km3135ChangePreview',k)
std=s[k:e];std=std[std.index('  kmP0DropWorld='):std.index(" syncUI();notify(")]
std=std.replace('owner.master135=d;Object.assign(owner.player,staged.player);','owner[key]=next;owner.coins=staged.coins;owner.materials=staged.materials;Object.assign(owner.player,staged.player);')
helper="""async function km3148CommitGrowth(key,next,gold,dust,msg){
 const owner=state,fail=()=>{notify('Kayıt doğrulanamadı; önceki değerler korundu.');return false;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return fail();
 const staged={...owner,[key]:next,coins:owner.coins-gold,materials:owner.materials-dust,player:{...owner.player}},wasPaused=owner.paused;
"""+std+""" syncUI();notify(msg);return true;
}
function km3148CanChange(){return km3134Can()&&!km395Suspended()&&!km325RewardOpen&&km3148Unlocked();}
async function km3148RunAction(b,body,action,render){
 const y=body.scrollTop;b.disabled=true;
 try{if(await action()&&b.isConnected&&!$('modal').classList.contains('hidden')){render();body.scrollTop=y;}}
 finally{if(b.isConnected)b.disabled=false;}
}
"""
for name,new in [
 ('km3148Upgrade',"""function km3148Upgrade(){
 if(!km3148CanChange())return false;
 if(KM220_PREVIEW)return km3148UpgradePreview();
 const d=km3148San(),p=km3148Price(d.lv);
 if(d.lv>=5||state.coins<p.gold||state.materials<p.dust)return false;
 return km3148CommitGrowth('divine148',{lv:d.lv+1},p.gold,p.dust,'İlahi Mühür güçlendi');
}"""),
 ('km3149Activate',"""function km3149Activate(){
 if(!km3148CanChange())return false;
 if(KM220_PREVIEW)return km3149ActivatePreview();
 const d=km3149San(),a=KM3149_NODES[d.n];
 if(!a||km3149Balance()<a.c)return false;
 return km3148CommitGrowth('meridian149',{n:d.n+1},0,0,a.n+' etkinleşti');
}""")
]:
 i=s.index('function '+name+'(');j=s.index('\n',i);old=s[i:j]
 s=s[:i]+(helper if name=='km3148Upgrade' else '')+new+'\n'+old.replace('function '+name+'(', 'function '+name+'Preview(',1)+s[j:]
for button,act,view in [('km3148Up','km3148Upgrade','km3148UI'),('km3149Activate','km3149Activate','km3149UI')]:
 x="$('"+button+"').onclick=()=>{if("+act+"())"+view+"()};"
 y="$('"+button+"').onclick=e=>km3148RunAction(e.currentTarget,body,"+act+","+view+");"
 assert s.count(x)==1
 s=s.replace(x,y)
o=s.encode();b.write_bytes(o);print(sha256(o).hexdigest())
