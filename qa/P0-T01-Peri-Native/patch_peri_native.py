"""Only report Peri ascension after the canonical browser save succeeds."""
from pathlib import Path
from hashlib import sha256
import sys
a,b=map(Path,sys.argv[1:])
raw=a.read_bytes()
assert sha256(raw).hexdigest()=='902327c5ee0597f67d15f3c9f317856daeb7cd33663e3fd8d1abcdb4d60b7846'
s=raw.decode()
i=s.index('function km3165Ascend(){')
j=s.index('\n',i)
old=s[i:j]
start="""async function km3165Ascend(){
 if(!km3134Can()||state.level!==500||km3165San(state).lv)return false;
 if(KM220_PREVIEW)return km3165AscendPreview();
 const fail=()=>{notify('Kayıt doğrulanamadı; Peri dönüşümü yapılmadı. Sv500 korundu.');return false;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return fail();
 const owner=state,staged={...owner,peri165:{lv:1,xp:0,legacyLevel:0},player:{...owner.player}},wasPaused=owner.paused;
"""
lo=s.index('  kmP0DropWorld=staged;',s.index('async function km121Claim('))
hi=s.index(' if(!ok)return',lo)
block=s[lo:hi]
ox='if(r.levels){state=staged;try{baseStats();staged.player.hp=staged.player.maxHp;staged.player.mp=staged.player.maxMp;}finally{state=owner;}}'
oy='state=staged;try{baseStats();}finally{state=owner;}'
px='Object.assign(owner,{off121:staged.off121,jade110:staged.jade110,level:staged.level,xp:staged.xp,peri165:staged.peri165,cap106:staged.cap106,xp132:staged.xp132});Object.assign(owner.player,staged.player);owner.coins=staged.coins;owner.materials=staged.materials;'
py='owner.peri165=staged.peri165;Object.assign(owner.player,staged.player);'
assert block.count(ox)==block.count(px)==1
block=block.replace(ox,oy).replace(px,py)
after=""" if(!ok)return fail();
 syncUI();notify('Peri dönüşümü tamamlandı');return true;
}
"""
s=s[:i]+start+block+after+old.replace('function km3165Ascend(','function km3165AscendPreview(',1)+s[j:]
x="$('km3165Ascend').onclick=()=>{if(km3165Ascend())km3165UI()}"
y="$('km3165Ascend').onclick=async(e)=>{const b=e.currentTarget;b.disabled=true;try{if(await km3165Ascend()&&b.isConnected&&!$('modal').classList.contains('hidden'))km3165UI();}finally{if(b.isConnected)b.disabled=false;}}"
assert s.count(x)==1
b.write_bytes(s.replace(x,y).encode())
