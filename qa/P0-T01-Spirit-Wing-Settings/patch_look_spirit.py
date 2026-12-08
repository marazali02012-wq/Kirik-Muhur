"""Reuse durable progression publishing for spirit gear and wing preferences."""
from hashlib import sha256
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='383013a46833e458987a5315348089ba9305c7d037402c1e7f96a57acebdac88'
s=raw.decode()
assert s.count('km3148CommitGrowth')==3
s=s.replace('km3148CommitGrowth','kmP0CommitGrowthLook').replace('async function kmP0CommitGrowthLook(key,next,gold,dust,msg){','async function kmP0CommitGrowthLook(key,next,gold,dust,msg,stats=true){')
i=s.index('async function kmP0CommitGrowthLook');j=s.index('function km3148CanChange',i)
h=s[i:j].replace('state=staged;try{baseStats();}finally{state=owner;}','if(stats){state=staged;try{baseStats();}finally{state=owner;}}').replace('Object.assign(owner.player,staged.player);','if(stats)Object.assign(owner.player,staged.player);').replace('syncUI();notify(msg);','syncUI();if(msg)notify(msg);')
s=s[:i]+h+s[j:]
check='!km3134Can()||km395Suspended()||km325RewardOpen'
updates={
'km3151Change': """function km3151Change(i,op){
 if("""+check+"""||!km3151Open()||!Number.isInteger(i)||!KM3151_ITEMS[i])return false;
 if(KM220_PREVIEW)return km3151ChangePreview(i,op);
 const d=km3151San(),l=d.lv[i];if(!l)return false;let gold=0,dust=0;
 if(op==='equip')d.worn[i]=!d.worn[i];
 else if(op==='upgrade'){const c=km3151Cost(l);if(l>=KM3151_CAP||km3151Fragments(d)<c.frag||state.coins<c.gold||state.materials<c.dust)return false;d.lv[i]++;gold=c.gold;dust=c.dust;}
 else return false;
 return kmP0CommitGrowthLook('spirit151',d,gold,dust,op==='upgrade'?'Ruh donanımı güçlendi':d.worn[i]?'Ruh donanımı kuşanıldı':'Ruh donanımı çıkarıldı');
}""",
'km3157Shape': """function km3157Shape(id,shape){
 if("""+check+"""||!kmHasOwn(KM3134_W,id)||!['base','crest'].includes(shape))return false;
 if(KM220_PREVIEW)return km3157ShapePreview(id,shape);
 const d=km3134San(state.look134);
 if(!d.wings[id]||d.wings[id]<3||state.level<KM3134_W[id].lv)return false;
 if(shape==='crest')d.wingShape[id]='crest';else delete d.wingShape[id];
 return kmP0CommitGrowthLook('look134',d,0,0,null,false);
}""",
'km3144Hidden': """function km3144Hidden(){
 if("""+check+""")return false;
 if(KM220_PREVIEW)return km3144HiddenPreview();
 const d=km3134San(state.look134);if(!d.wing)return false;
 d.wingHidden=!d.wingHidden;
 return kmP0CommitGrowthLook('look134',d,0,0,null,false);
}"""
}
for name,new in updates.items():
 i=s.index('function '+name+'(');j=s.index('\n',i);old=s[i:j]
 s=s[:i]+new+'\n'+old.replace('function '+name+'(', 'function '+name+'Preview(',1)+s[j:]
items=[
("$('km3151Equip').onclick=()=>{if(km3151Change(km3151Pick,'equip'))km3151UI()};","$('km3151Equip').onclick=e=>km3148RunAction(e.currentTarget,body,()=>km3151Change(km3151Pick,'equip'),()=>km3151UI());"),
("$('km3151Up').onclick=()=>{if(km3151Change(km3151Pick,'upgrade'))km3151UI()};","$('km3151Up').onclick=e=>km3148RunAction(e.currentTarget,body,()=>km3151Change(km3151Pick,'upgrade'),()=>km3151UI());"),
("$('km3144Hide').onclick=()=>{km3144Hidden();km3134UI('wing')};","$('km3144Hide').onclick=e=>km3148RunAction(e.currentTarget,body,km3144Hidden,()=>km3134UI('wing'));"),
("extra.querySelectorAll('[data-shape157]').forEach(b=>b.onclick=()=>{const body=$('modalBody'),pos=body.scrollTop;km3157Shape(id,b.dataset.shape157);km3134UI('wing');body.scrollTop=pos;});","extra.querySelectorAll('[data-shape157]').forEach(b=>b.onclick=()=>km3148RunAction(b,$('modalBody'),()=>km3157Shape(id,b.dataset.shape157),()=>km3134UI('wing')));")
]
for x,y in items:
 assert s.count(x)==1,x
 s=s.replace(x,y)
o=s.encode();b.write_bytes(o);print(sha256(o).hexdigest())
