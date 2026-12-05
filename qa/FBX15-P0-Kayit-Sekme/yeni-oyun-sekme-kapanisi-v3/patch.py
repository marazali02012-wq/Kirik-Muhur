from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);data=a.read_bytes()
assert hashlib.sha256(data).hexdigest()=='880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213'
s=data.decode(); edits=[]
def edit(old,new):
 global s
 assert s.count(old)==1,old[:150]
 s=s.replace(old,new,1);edits.append((old,new))
i=s.index('function km328ReadIdb()');j=s.index('let km325SaveBlocked=',i)
edit(s[i:j],"""const KM328_RESET_INTENT=SAVE_V32+'.resetIntent.v1';
const KM328_FRESH='kirikMuhurV324Fresh';
function km328ReadIdb(){return new Promise(res=>{
 let settled=false,tx;const finish=result=>{if(settled)return;settled=true;clearTimeout(timer);res(result)};
 const timer=setTimeout(()=>{try{tx?.abort()}catch(e){}finish({ok:false})},5000);
 try{tx=km328Db.transaction(KM328_STORE,'readonly');const o=tx.objectStore(KM328_STORE),row=o.get(SAVE_V32),intent=o.get(KM328_RESET_INTENT);
  tx.oncomplete=()=>finish({ok:true,raw:row.result??null,intent:intent.result??null});
  tx.onabort=tx.onerror=()=>finish({ok:false});
 }catch(e){finish({ok:false})}
})}
function km328ResetTx(){try{return km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'})}
 catch(e){return km328Db.transaction(KM328_STORE,'readwrite')}}
function km328IntentValid(x){
 if(!x||x.version!==1||typeof x.id!=='string'||!x.id||x.id.length>160||(x.oldMark!==null&&x.oldMark!=='1')||typeof x.mirrored!=='boolean'||typeof x.expected!=='string'||x.expected.length>2_000_000)return false;
 try{return km203ValidCandidate(JSON.parse(x.expected))}catch(e){return false}
}
// Close or undo only the exact committed intent. Never overwrite a newly present safe copy.
function km328CloseIntent(intent,rollback){return new Promise(res=>{
 let tx,settled=false;const finish=ok=>{if(settled)return;settled=true;clearTimeout(timer);res(ok)};
 const timer=setTimeout(()=>{try{tx?.abort()}catch(e){}finish(false)},5000);
 try{
  if(!kmCanWriteSave())return finish(false);
  tx=km328ResetTx();const o=tx.objectStore(KM328_STORE),q=o.get(KM328_RESET_INTENT),v=o.get(SAVE_V32);
  v.onsuccess=()=>{try{
   const x=q.result;
   if(!kmCanWriteSave()||v.result!==undefined||!km328IntentValid(x)||x.id!==intent.id||x.expected!==intent.expected||x.oldMark!==intent.oldMark||x.mirrored!==intent.mirrored){tx.abort();return}
   if(rollback&&x.mirrored)o.put(x.expected,SAVE_V32);
   o.delete(KM328_RESET_INTENT);
  }catch(e){try{tx.abort()}catch(_){} }};
  tx.oncomplete=()=>finish(true);tx.onabort=tx.onerror=()=>finish(false);
 }catch(e){try{tx?.abort()}catch(_){}finish(false)}
})}
async function km328FinishReset(intent){
 if(!kmCanWriteSave()||!km328IntentValid(intent))return 'block';
 try{
  const raw=localStorage.getItem(SAVE_V32), mark=localStorage.getItem(KM328_FRESH);
  if(raw===null&&mark==='1')return await km328CloseIntent(intent,false)?'done':'block';
  if(raw!==intent.expected||(mark!==intent.oldMark&&mark!=='1'))return 'block';
  localStorage.setItem(KM328_FRESH,'1');
  if(localStorage.getItem(KM328_FRESH)!=='1'||localStorage.getItem(SAVE_V32)!==raw)return 'block';
  localStorage.removeItem(SAVE_V32);
  if(localStorage.getItem(SAVE_V32)!==null)throw Error('reset-local');
 }catch(e){
  try{
   if(!kmCanWriteSave()||localStorage.getItem(SAVE_V32)!==intent.expected)return 'block';
   if(!await km328CloseIntent(intent,true))return 'block';
   if(localStorage.getItem(SAVE_V32)===intent.expected&&localStorage.getItem(KM328_FRESH)==='1'&&intent.oldMark===null){
    try{localStorage.removeItem(KM328_FRESH)}catch(_){}
   }
   return 'rollback';
  }catch(_){return 'block'}
 }
 return await km328CloseIntent(intent,false)?'done':'block';
}
function km328Reset(){if(typeof KM220_PREVIEW!=='undefined'&&KM220_PREVIEW){if(location.protocol==='content:'||location.protocol==='file:'){notify('İncelemeyi yeniden başlatmak için dosyayı yeniden aç. Kayıtların korunuyor.');return false;}location.reload();return true;}
 if(!kmCanWriteSave()||km3178Resetting||!km328Db)return false;
 km3178Resetting=true;const wasBlocked=km325SaveBlocked;km325SaveBlocked=true;km328Pending=null;let settled=false,tx;
 const message='Yeni oyun başlatılamadı. Mevcut kayıt korunuyor.';
 const fail=()=>{if(settled)return;settled=true;km3178Resetting=false;km325SaveBlocked=wasBlocked;notify(message);};
 try{
  const expected=localStorage.getItem(SAVE_V32),oldMark=localStorage.getItem(KM328_FRESH);
  const id=(globalThis.crypto?.randomUUID?.()||Date.now()+':'+Math.random());
  const intent={version:1,id,expected,oldMark,mirrored:false};if(!km328IntentValid(intent)){fail();return false;}
  tx=km328ResetTx();const o=tx.objectStore(KM328_STORE),q=o.get(KM328_RESET_INTENT),v=o.get(SAVE_V32);
  tx.onabort=fail;tx.onerror=()=>{};
  tx.oncomplete=async()=>{
   if(settled)return;
   const result=await km328FinishReset(intent);
   if(result==='done'){settled=true;location.reload();return;}
   if(result==='rollback'){fail();return;}
   settled=true;km3178Resetting=false;km3177Block(message);km3114Home();notify(message);
  };
  v.onsuccess=()=>{try{
   if(!kmCanWriteSave()||q.result!==undefined||(v.result!==undefined&&v.result!==expected)||localStorage.getItem(SAVE_V32)!==expected){tx.abort();return;}
   intent.mirrored=v.result!==undefined;o.put(intent,KM328_RESET_INTENT);o.delete(SAVE_V32);
  }catch(e){try{tx.abort()}catch(_){} }};
  return true;
 }catch(e){try{tx?.abort()}catch(_){}fail();return false;}
}
""")
edit("  if(!result.ok)km3177Block('Güvenli kayıt okunamadı. Kayıt yok sayılmadı; tekrar kontrol et.');\n  else{let raw=null","""  if(!result.ok)km3177Block('Güvenli kayıt okunamadı. Kayıt yok sayılmadı; tekrar kontrol et.');
  else if(result.intent!==null){
   const reset=result.raw===null?await km328FinishReset(result.intent):'block';
   if(reset!=='done')km3177Block('Yeni oyun işlemi doğrulanamadı. Kayıt korunuyor; otomatik açılış durduruldu.');
  }
  else{let raw=null""")
t=s
for old,new in reversed(edits):t=t.replace(new,old,1)
assert t.encode()==data
b.write_bytes(s.encode());print(hashlib.sha256(s.encode()).hexdigest())
