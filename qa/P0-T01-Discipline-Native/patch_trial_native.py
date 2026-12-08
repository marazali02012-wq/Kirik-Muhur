"""Commit discipline unlock and apply its bonus only after browser storage confirms."""
from pathlib import Path
from hashlib import sha256
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='e45ea878d12659513a83bc0ebaa2ce49e3275771d280108b111e1438f7bf2603'
s=raw.decode()
i=s.index('function km3166Claim(expected)');j=s.index('\n',i);old=s[i:j]
k=s.index('async function km3165Ascend(){');e=s.index('\nfunction km3165AscendPreview',k)
new=s[k:e].replace('async function km3165Ascend(){','async function km3166Claim(expected){').replace(
" if(!km3134Can()||state.level!==500||km3165San(state).lv)return false;\n if(KM220_PREVIEW)return km3165AscendPreview();",
" if(!km3134Can())return false;\n const a=km3166Access();if(!a.ready||expected!==a.i)return false;\n if(KM220_PREVIEW)return km3166ClaimPreview(expected);").replace(
'Peri dönüşümü yapılmadı. Sv500 korundu.','Mühür Disiplini açılmadı. Tekrar dene.').replace(
'peri165:{lv:1,xp:0,legacyLevel:0}','trial166:{cleared:a.i+1}').replace(
'owner.peri165=staged.peri165','owner.trial166=staged.trial166').replace(
"notify('Peri dönüşümü tamamlandı')","notify(a.r.n+' öğrenildi')")
assert 'km3165' not in new and 'expected!==a.i' in new
s=s[:i]+new+'\n'+old.replace('function km3166Claim(','function km3166ClaimPreview(',1)+s[j:]
x="$('km3166Claim').onclick=()=>{if(km3166Claim(a.i))km3166UI()}"
y="$('km3166Claim').onclick=async(e)=>{const b=e.currentTarget;b.disabled=true;try{if(await km3166Claim(a.i)&&b.isConnected&&!$('modal').classList.contains('hidden'))km3166UI();}finally{if(b.isConnected)b.disabled=false;}}"
assert s.count(x)==1
b.write_bytes(s.replace(x,y).encode())
