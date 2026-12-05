"""Hash-gated FBX15 P0 patch: atomic confirmed New Game intent.

Root cause (RED 28c1826): km328Reset deleted the IndexedDB save, and only the
JS completion handler cleared localStorage. If the old tab died between the
native IndexedDB commit and that handler, the next owner mirrored the old local
hero back. This patch writes a reset intent record in the SAME IndexedDB
transaction as the delete, so both commit or neither does. On the next boot,
under the single save owner, the intent is finished only when:
  * the IndexedDB save is still absent (no later save superseded the reset), and
  * the local save is absent or is byte-for-byte the copy recorded at reset.
Any mismatch keeps the hero (conflict -> no data loss). Unreadable storage keeps
the intent for a later attempt and lets the existing blocked-boot path guard.
Every successful IndexedDB save write also deletes a stale intent atomically.

usage: python3 patch_reset_intent.py <base index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path

BASE = '880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213'
src, out = map(Path, sys.argv[1:3])
b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'

pairs = [
# 1. intent key + generic single-key IndexedDB helper + boot finisher
("""let km3178Resetting=false,km3178MirrorFailed=false,km3178Ambiguous=null;
""", """let km3178Resetting=false,km3178MirrorFailed=false,km3178Ambiguous=null;
// FBX15-P0: confirmed New Game intent, committed atomically with the IndexedDB delete.
const KM_RESET_KEY=SAVE_V32+'.sifirlamaNiyeti';
function km328Key(key,mode){return new Promise(res=>{let settled=false,tx;const finish=r=>{if(settled)return;settled=true;clearTimeout(timer);res(r)};const timer=setTimeout(()=>{try{tx?.abort()}catch(e){}finish({ok:false})},5000);try{tx=km328Db.transaction(KM328_STORE,mode==='get'?'readonly':'readwrite');const st=tx.objectStore(KM328_STORE);let value;if(mode==='get'){const rq=st.get(key);rq.onsuccess=()=>{value=rq.result}}else st.delete(key);tx.oncomplete=()=>finish({ok:true,raw:value===undefined?null:value});tx.onabort=tx.onerror=()=>finish({ok:false})}catch(e){finish({ok:false})}})}
async function km328ResetFinish(result){
 const mark=await km328Key(KM_RESET_KEY,'get');
 if(!mark.ok){km3177Block('Yeni oyun kaydı doğrulanamadı. Eski ilerleme korunuyor; tekrar kontrol et.');return;}
 const intent=mark.raw;if(intent===null)return;
 if(result.raw!==null){await km328Key(KM_RESET_KEY,'delete');return;}
 let cur;try{cur=localStorage.getItem(SAVE_V32)}catch(e){return;}
 const want=intent&&typeof intent==='object'&&intent.v===1&&(typeof intent.local==='string'||intent.local===null)?intent.local:undefined;
 if(want===undefined||(cur!==null&&cur!==want)){await km328Key(KM_RESET_KEY,'delete');notify('Yeni oyun kaydı mevcut kahramanla eşleşmedi. İlerleme korundu.');return;}
 let done=false;try{localStorage.setItem('kirikMuhurV324Fresh','1');localStorage.removeItem(SAVE_V32);done=localStorage.getItem(SAVE_V32)===null&&localStorage.getItem('kirikMuhurV324Fresh')==='1';}catch(e){}
 await km328Key(KM_RESET_KEY,'delete');
 if(!done)notify('Yeni oyun tamamlanamadı. Mevcut kayıt korunuyor.');
}
"""),
# 2. reset: record intent in the same transaction as the delete
("""km3178Resetting=true;const wasBlocked=km325SaveBlocked;km325SaveBlocked=true;km328Pending=null;let settled=false;""",
 """km3178Resetting=true;const wasBlocked=km325SaveBlocked;km325SaveBlocked=true;km328Pending=null;let settled=false,prior=null;"""),
(""" try{const tx=km328Db.transaction(KM328_STORE,'readwrite');tx.objectStore(KM328_STORE).delete(SAVE_V32);tx.onabort=fail;""",
 """ try{prior=localStorage.getItem(SAVE_V32)}catch(e){fail();return false}
 try{const tx=km328Db.transaction(KM328_STORE,'readwrite'),st=tx.objectStore(KM328_STORE);st.put({v:1,at:Date.now(),local:prior},KM_RESET_KEY);st.delete(SAVE_V32);tx.onabort=fail;"""),
# 3. every successful IndexedDB save write supersedes a stale intent
(""" try{const tx=km328Db.transaction(KM328_STORE,'readwrite');tx.objectStore(KM328_STORE).put(v,SAVE_V32);tx.oncomplete=()=>done(true);""",
 """ try{const tx=km328Db.transaction(KM328_STORE,'readwrite'),st=tx.objectStore(KM328_STORE);st.put(v,SAVE_V32);st.delete(KM_RESET_KEY);tx.oncomplete=()=>done(true);"""),
("""            tx.objectStore(KM328_STORE).put(snapshot, SAVE_V32);""",
 """            const st = tx.objectStore(KM328_STORE);
            st.put(snapshot, SAVE_V32);
            st.delete(KM_RESET_KEY);"""),
# 4. boot: finish or discard the intent before choosing a save copy
(""" else{const result=await km328ReadIdb();
  if(!result.ok)km3177Block(""", """ else{const result=await km328ReadIdb();
  if(result.ok)await km328ResetFinish(result);
  if(km3177BootUnsafe){}else if(!result.ok)km3177Block("""),
]

for old, new in pairs:
    a, c = old.encode(), new.encode()
    assert b.count(a) == 1, old[:90]
    b = b.replace(a, c, 1)
back = b
for old, new in reversed(pairs):
    assert back.count(new.encode()) == 1, new[:90]
    back = back.replace(new.encode(), old.encode(), 1)
assert back == src.read_bytes(), 'patch is not reversible'
out.write_bytes(b)
print(hashlib.sha256(b).hexdigest(), len(b))
