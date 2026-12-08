"""Keep pet and mount upgrade data staged until the native save commits."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='f5d4abbd82c7656c6c4a07ffb4479080286c51691b8b3f3a754d416cdae7de49'
s=b.decode()
i=s.index('function km334PetUp(');j=s.index('let km334LvTimer=',i)
prev=s[i:j];h=prev[:prev.index(' const before=')]
preview=prev.replace('function km334PetUp(', 'function km334PetUpPreview(',1)
a=s.index('async function km3134Change(');z=s.index('// Lightweight original vector accessories',a)
nf=s[a:z];nf=nf[nf.index('  kmP0DropWorld='):nf.index('  if(!ok){notify')]
nf=nf.replace('owner.look134=d;', 'owner[key]=staged[key];')
start=h.replace('function km334PetUp(kind){', 'function km334PetUp(kind){if(KM220_PREVIEW)return km334PetUpPreview(kind);',1)
start+="""
 const owner=state,staged={...owner,player:{...owner.player}};
 const failed=()=>{notify('Kayıt başarısız • yükseltme iptal.');return false;};
 if(!km328Db||!kmCanWriteSave()||km3178Resetting)return failed();
 if(!km213WalletApply(staged,plan)||ess&&!km29Take(staged,mk)||c.ess&&!km29Take(staged,mk,c.ess))return false;
 staged[key]=l+1;
 return (async()=>{const wasPaused=owner.paused;
"""
end="""  if(!ok)return failed();
  notify(nm+' Sv'+(l+1));km331Banner(nm.toLocaleUpperCase('tr-TR')+' SV'+(l+1));syncUI();return true;
 })();
}
"""
s=s[:i]+start+nf+end+preview+s[j:]
pairs=[
("$('km334PetUp').onclick=()=>{km334PetUp('pet');re()}", "$('km334PetUp').onclick=async()=>{await km334PetUp('pet');re()}"),
("$('km334MountUp').onclick=()=>{km334PetUp('mount');re()}", "$('km334MountUp').onclick=async()=>{await km334PetUp('mount');re()}"),
("$('km3129Up').onclick=()=>{if(km334PetUp(kind))km3129Comp(kind)}", "$('km3129Up').onclick=async e=>{const b=e.currentTarget;b.disabled=true;try{const ok=await km334PetUp(kind);if(ok&&b.isConnected&&!$('modal').classList.contains('hidden'))km3129Comp(kind);}finally{if(b.isConnected)b.disabled=!km334CanUp(kind);}}"),
("$('petBtn').onclick=()=>{if(km388Run)return;", "$('petBtn').onclick=()=>{if(km388Run||km390Entering)return;"),
("$('mountBtn').onclick=()=>{if(km388Run)return;", "$('mountBtn').onclick=()=>{if(km388Run||km390Entering)return;"),
]
for a,z in pairs:assert s.count(a)==1,a;s=s.replace(a,z)
raw=s.encode();dst.write_bytes(raw);print(hashlib.sha256(raw).hexdigest())
