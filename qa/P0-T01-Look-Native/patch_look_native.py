"""Apply targeted collection ACK correction to exact preceding P0 candidate."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='1b668475add858ab2ed84f59787473980c913b9b6a3ea122ba09995a50b6eb2e'
i=b.index(b'function km3134Change(');j=b.index(b'// Lightweight original vector accessories',i)
f=b[i:j]
a=f.index(b'const old=');z=f.index(b" if(op==='unlock')")
head=f[:a].replace(b'function ',b'async function ',1)+b'const owner=state,d=km3134San(owner.look134),bag=wing?d.wings:d.costumes,staged={...owner,look134:d,player:{...owner.player}};\n'
body=f[z:f.index(b' state.look134=d;')].replace(b'km213WalletApply(state',b'km213WalletApply(staged').replace(b'km29Take(state',b'km29Take(staged')
s=b.index(b'async function km1103Craft(');e=b.index(b'function km1103Box(',s);prev=b[s:e]
a=prev.index(b'  kmP0DropWorld=staged');z=prev.index(b'  if(!ok)return',a);stage=prev[a:z]
stage=stage.replace(b'   raw=save(',b'   state=staged;try{baseStats();}finally{state=owner;}\n   raw=save(')
stage=stage.replace(b'owner.jade110=staged.jade110;',b'owner.look134=d;owner.mat29=staged.mat29;Object.assign(owner.player,staged.player);')
preview=""" if(KM220_PREVIEW){
  const old={look134:owner.look134,mat29:owner.mat29,coins:owner.coins,materials:owner.materials};
  const player={...owner.player};Object.assign(owner,{look134:d,mat29:staged.mat29,coins:staged.coins,materials:staged.materials});baseStats();
  if(!save(false,null,true)){Object.assign(owner,old);Object.assign(owner.player,player);notify('Kayıt başarısız; işlem iptal.');return false;}
 }else{
  if(!km328Db||!kmCanWriteSave()||km3178Resetting){notify('Kayıt doğrulanamadı; işlem iptal.');return false;}
  const wasPaused=owner.paused;
""".encode()
tail="""  if(!ok){notify('Kayıt doğrulanamadı; işlem iptal.');return false;}
 }
 try{syncUI()}catch(e){}notify('Koleksiyon güncellendi');return true;
}
""".encode()
b=b[:i]+head+body+preview+stage+tail+b[j:]
a=b"b.onclick=()=>{km3134Change(kind,b.dataset.lookact,id);km3134UI(kind)}"
p=b"""b.onclick=async()=>{const screen=b.closest('.km3134screen');const buttons=[...screen.querySelectorAll('[data-lookact], #km3144Hide')].filter(el=>!el.disabled);buttons.forEach(el=>el.disabled=true);try{await km3134Change(kind,b.dataset.lookact,id);}finally{buttons.forEach(el=>el.disabled=false);if(screen.isConnected&&!modal.classList.contains('hidden')&&!km390Entering)km3134UI(kind);}}"""
assert b.count(a)==1;b=b.replace(a,p);dst.write_bytes(b);print(hashlib.sha256(b).hexdigest())
