from pathlib import Path
import sys,hashlib
base='8ba4e037da39661e3825766bc316cd5da0dfdd4630b78a201605ef85ec9f07e9'
raw=Path(sys.argv[1]).read_bytes(); assert hashlib.sha256(raw).hexdigest()==base, 'unexpected input'
s=raw.decode('utf-8')
def replace(a,b):
 global s
 assert s.count(a)==1,(a[:80],s.count(a)); s=s.replace(a,b,1)
replace('if(checkpoint!==true)km328Mirror(js);','if(checkpoint!==true)km328Mirror(js,strict);')
replace('km328Pending=null,km328Writing=false,','km328Pending=null,km328Writing=0,')
replace("if(km3180Local)return km3178MirrorFailed?'Güvenli kopya bekliyor. Yerel kayıt var.':'';","if(km3180Local)return km3178MirrorFailed?'Güvenli kopya bekliyor. Yerel kayıt var.':'Kayıt doğrulanıyor…';")
a=s.index('function km328Mirror('); b=s.index('function km328ReadIdb(',a)
s=s[:a]+'''// P0 durable queue: strict snapshots must enter the native transaction queue before returning.
function km328Mirror(js,urgent=false){
 if(KM220_PREVIEW||km3178Resetting||!kmCanWriteSave())return;
 km328Pending=js;if(!km328Db||(!urgent&&km328Writing))return;
 const v=km328Pending;km328Pending=null;km328Writing++;let settled=false;
 const done=ok=>{if(settled)return;settled=true;km328Writing--;
  if(!kmCanWriteSave()||km3178Resetting)return;
  if(v===km3180Latest){km3178MirrorFailed=!ok;km3180Idb=ok;km3180Show();}
  if(ok&&!KM220_PREVIEW){try{if(localStorage.getItem(SAVE_V32)===v)localStorage.removeItem('kirikMuhurV324Fresh')}catch(e){}}
  // Never replay an older failed transaction after a newer snapshot or checkpoint.
  if(!ok&&v===km3180Latest&&!km328Pending)km328Pending=v;
  if(!km328Writing&&km328Pending&&km328Pending!==v)km328Mirror(km328Pending);
 };
 try{let tx;try{tx=urgent?km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'}):km328Db.transaction(KM328_STORE,'readwrite')}catch(e){if(!urgent)throw e;tx=km328Db.transaction(KM328_STORE,'readwrite')}
  const st=tx.objectStore(KM328_STORE);st.put(v,SAVE_V32);st.delete(KM_RESET_KEY);tx.oncomplete=()=>done(true);tx.onabort=()=>done(false);tx.onerror=()=>{};
  if(urgent&&typeof tx.commit==='function'){try{tx.commit()}catch(e){}}
 }catch(e){done(false)}
}
''' +s[b:]
out=s.encode('utf-8')
assert hashlib.sha256(out).hexdigest()=='90c60c9a81a1e03c82a3d0aef974a7211294c07a731c1cda192c5208ddca07c2'
Path(sys.argv[2]).write_bytes(out);print(hashlib.sha256(out).hexdigest())
