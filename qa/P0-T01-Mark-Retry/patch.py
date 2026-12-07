from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()=='9648ab8bead1bcf7bd9e93f0256a01457d040a9a0ee17e79e81971fcf244512d'
s=raw.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
rep('function kmP0BattleSnapshot(r){','function kmP0BattleSnapshot(r,onDone=null){')
rep("if(typeof js!=='string')return false;\n if(KM220_PREVIEW)return true;","if(typeof js!=='string'){onDone?.(false);return false;}\n if(KM220_PREVIEW){onDone?.(true);return true;}")
rep('if(!km328Db){km3178MirrorFailed=true;km3180Show();return false;}','if(!km328Db){km3178MirrorFailed=true;km3180Show();onDone?.(false);return false;}')
rep('kmWriteSnapshot(js).then(ok=>{\n  if(!kmCanWriteSave()','kmWriteSnapshot(js).then(ok=>{\n  if(ok)r.kmP0MarkConfirmed=true;onDone?.(ok);\n  if(!kmCanWriteSave()')
rep('}).catch(()=>{if(kmCanWriteSave()&&!km3178Resetting&&km3180Latest===js){km3178MirrorFailed=true;km3180Show();}});','}).catch(()=>{onDone?.(false);if(kmCanWriteSave()&&!km3178Resetting&&km3180Latest===js){km3178MirrorFailed=true;km3180Show();}});')
a=s.index('function km1104Mark(){');b=s.index('function km1104Boot(',a)
s=s[:a]+'''function km1104Mark(){
 const r=km388Run;if(!r||r.status!=='active'||r.kmP0MarkConfirmed||r.kmP0MarkPending||performance.now()<(r.kmP0MarkRetryAt||0))return;
 const e=r.snapshot&&r.snapshot.entry1104;if(!e)return;
 const p=state.player;if(!r.km1104&&!(p.hp<p.maxHp||state.enemies.some(x=>x.dead||x.hp<x.maxHp)))return;
 r.km1104=true;e.fought=1;r.kmP0MarkPending=true;
 kmP0BattleSnapshot(r,ok=>{r.kmP0MarkPending=false;if(ok)r.kmP0MarkConfirmed=true;else r.kmP0MarkRetryAt=performance.now()+1000;});
}
'''+s[b:]
rep('function km1105Apply(r,L){r.km1104=true;','function km1105Apply(r,L){r.km1104=true;r.kmP0MarkConfirmed=true;')
out=s.encode('utf-8');assert hashlib.sha256(out).hexdigest()=='7aa259fe9bc8113d9853345a577b344faf3fbb72adea3e3ca100f78a75be7691';Path(sys.argv[2]).write_bytes(out);print(hashlib.sha256(out).hexdigest())
