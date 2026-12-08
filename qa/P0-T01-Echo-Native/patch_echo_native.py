"""Persist Mühür Yankısı before enabling its combat passive."""
from pathlib import Path
from hashlib import sha256
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='9e9c5b693bcf35f6be9bf1b39f83f57c30a3e7f9917fd00528ee7e2d095412f6'
s=raw.decode()
i=s.index('function km193Learn(){');j=s.index('\n',i);old=s[i:j]
k=s.index('async function km194Learn(id){');e=s.index('\nfunction km194LearnPreview',k)
new=s[k:e].replace('async function km194Learn(id){','async function km193Learn(){').replace(
" if(!km3134Can()||km395Suspended()||km325RewardOpen)return false;\n const b=KM194_BOOKS.find(x=>x.id===id),known=km194San();if(!km194Eligible(b)||known.includes(id))return false;\n if(KM220_PREVIEW)return km194LearnPreview(id);",
" if(!km3134Can()||km395Suspended()||!km193BookReady()||km193Learned())return false;\n if(KM220_PREVIEW)return km193LearnPreview();").replace(
'book194:[...known,id],player:{...owner.player}','book193:true,player:{...owner.player}').replace(
'   state=staged;try{baseStats();}finally{state=owner;}\n','').replace(
'owner.book194=staged.book194;Object.assign(owner.player,staged.player);','owner.book193=true;').replace(
"notify(b.n+' öğrenildi')","notify('Mühür Yankısı öğrenildi')")
assert 'km194' not in new and 'owner.book193=true' in new
s=s[:i]+new+'\n'+old.replace('function km193Learn(','function km193LearnPreview(',1)+s[j:]
x="if(b.id==='echo'){km193Learn();km193BookUI(body);return;}const btn=e.currentTarget;btn.disabled=true;try{if(await km194Learn(b.id)&&"
y="const btn=e.currentTarget;btn.disabled=true;try{if(await (b.id==='echo'?km193Learn():km194Learn(b.id))&&"
assert s.count(x)==1
b.write_bytes(s.replace(x,y).encode())
