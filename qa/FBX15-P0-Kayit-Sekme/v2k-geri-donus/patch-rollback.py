"""Build a separate V2 rollback-only compatibility candidate; leave original V2/V4 immutable."""
from pathlib import Path
import hashlib,sys
src,dst=map(Path,sys.argv[1:])
old=src.read_bytes()
assert hashlib.sha256(old).hexdigest()=='880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213'
s=old.decode();edits=[]
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);edits.append((a,b))
edit('function km328ReadIdb(){','''// Rollback compatibility: decline ownership writes until the shared V4 reset journal is checked.
const KM328_ROLLBACK_INTENT=SAVE_V32+'.resetIntent.v1';
let km328RollbackReady=false;
function km328ReadIdb(){''')
edit("const rq=tx.objectStore(KM328_STORE).get(SAVE_V32);let value;rq.onsuccess=()=>{value=rq.result};tx.oncomplete=()=>finish({ok:true,raw:value===undefined?null:value});tx.onabort=tx.onerror=rq.onerror=()=>finish({ok:false})",
     "const store=tx.objectStore(KM328_STORE),rq=store.get(SAVE_V32),intent=store.getKey(KM328_ROLLBACK_INTENT);tx.oncomplete=()=>finish({ok:true,raw:rq.result??null,pending:intent.result!==undefined});tx.onabort=tx.onerror=rq.onerror=intent.onerror=()=>finish({ok:false})")
edit("else{let raw=null,ls=null,bad=false,fresh=false,localOK=true;try{raw=localStorage.getItem(SAVE_V32);",
     """else if(result.pending)km3177Block('Yeni sürümde bir sıfırlama bekliyor. Kayıt korunuyor. Bu sekmeyi kapat ve yeni sürümü aç.');
  else if(!kmCanWriteSave())km3177Block('Diğer sekme kayıt işlemini devraldı. Kayıt korunuyor; tekrar kontrol et.');
  else{km328RollbackReady=true;let raw=null,ls=null,bad=false,fresh=false,localOK=true;try{raw=localStorage.getItem(SAVE_V32);""")
edit("function save(checkpoint=false,world=null,strict=false){if(!KM220_PREVIEW&&!kmCanWriteSave())", "function save(checkpoint=false,world=null,strict=false){if(!KM220_PREVIEW&&(!km328RollbackReady||!kmCanWriteSave()))")
edit("function km328Mirror(js){if(KM220_PREVIEW||km3178Resetting||!kmCanWriteSave())", "function km328Mirror(js){if(KM220_PREVIEW||!km328RollbackReady||km3178Resetting||!kmCanWriteSave())")
edit("function km3178RecoverAmbiguous(){if(!kmCanWriteSave())", "function km3178RecoverAmbiguous(){if(!km328RollbackReady||!kmCanWriteSave())")
# Do not offer the older reset implementation through this separate interim rollback build:
edit("function km328Reset(){if(typeof KM220_PREVIEW", "function km328Reset(){if(!KM220_PREVIEW){notify('Bu geri dönüş testinde Yeni Oyun kapalı. Sıfırlamak için güncel sürümü kullan.');return false;}if(typeof KM220_PREVIEW")
back=s
for a,b in reversed(edits):back=back.replace(b,a,1)
assert back.encode()==old
with dst.open('xb') as f:f.write(s.encode())
print(hashlib.sha256(s.encode()).hexdigest())
