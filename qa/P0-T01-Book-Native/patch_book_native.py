"""Persist learned passive book IDs before applying their effects."""
from pathlib import Path
from hashlib import sha256
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='682651497e24146a74c3fefdce1074757d96a5f4e46e7f0cede76217250487e8'
s=raw.decode()
i=s.index('function km194Learn(id)');j=s.index('\n',i);old=s[i:j]
k=s.index('async function km3165Ascend(){');e=s.index('\nfunction km3165AscendPreview',k)
new=s[k:e].replace('async function km3165Ascend(){','async function km194Learn(id){').replace(
" if(!km3134Can()||state.level!==500||km3165San(state).lv)return false;\n if(KM220_PREVIEW)return km3165AscendPreview();",
" if(!km3134Can()||km395Suspended()||km325RewardOpen)return false;\n const b=KM194_BOOKS.find(x=>x.id===id),known=km194San();if(!km194Eligible(b)||known.includes(id))return false;\n if(KM220_PREVIEW)return km194LearnPreview(id);").replace(
'Kayıt doğrulanamadı; Peri dönüşümü yapılmadı. Sv500 korundu.','Kayıt doğrulanamadı; kitap öğrenme iptal.').replace(
'peri165:{lv:1,xp:0,legacyLevel:0}','book194:[...known,id]').replace(
'owner.peri165=staged.peri165','owner.book194=staged.book194').replace(
"notify('Peri dönüşümü tamamlandı')","notify(b.n+' öğrenildi')")
assert 'km3165' not in new and 'known.includes(id)' in new
s=s[:i]+new+'\n'+old.replace('function km194Learn(','function km194LearnPreview(',1)+s[j:]
x="$('km193Learn').onclick=()=>{b.id==='echo'?km193Learn():km194Learn(b.id);km193BookUI(body)}"
y="$('km193Learn').onclick=async(e)=>{if(b.id==='echo'){km193Learn();km193BookUI(body);return;}const btn=e.currentTarget;btn.disabled=true;try{if(await km194Learn(b.id)&&!$('modal').classList.contains('hidden')&&body.querySelector('.km193Books'))km193BookUI(body);}finally{if(btn.isConnected)btn.disabled=false;}}"
assert s.count(x)==1
b.write_bytes(s.replace(x,y).encode())
