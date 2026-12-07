from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()=='2c5c444ded1d8604586cd7c3c8ef560b79795e49fe8c5703bdb77b23a0396df5'
s=raw.decode('utf-8')
a=s.index('function km1104Mark(){');b=s.index('function km1104Boot(',a)
s=s[:a]+'''// Stage battle progress without requiring localStorage capacity. Native writes are ordered
// at submission; delayed callbacks must not publish an older battle over a final reward.
function kmP0BattleSnapshot(r){
 km1104Marking=true;let js=null;try{js=save(true,r.snapshot,false,true)}catch(err){}finally{km1104Marking=false;}
 if(typeof js!=='string')return false;
 if(KM220_PREVIEW)return true;
 km328Pending=null;km3180Track(js,false,false);
 if(!km328Db){km3178MirrorFailed=true;km3180Show();return false;}
 kmWriteSnapshot(js).then(ok=>{
  if(!kmCanWriteSave()||km3178Resetting||km3180Latest!==js)return;
  km3180Idb=ok;km3178MirrorFailed=!ok;
  if(ok){try{localStorage.setItem(SAVE_V32,js);km3180Local=localStorage.getItem(SAVE_V32)===js;if(km3180Local)localStorage.removeItem('kirikMuhurV324Fresh');}catch(err){km3180Local=false;}}
  km3180Show();
 }).catch(()=>{if(kmCanWriteSave()&&!km3178Resetting&&km3180Latest===js){km3178MirrorFailed=true;km3180Show();}});
 return true;
}
function km1104Mark(){if(!km388Run||km388Run.status!=='active'||km388Run.km1104)return;const e=km388Run.snapshot&&km388Run.snapshot.entry1104;if(!e)return;const p=state.player;if(!(p.hp<p.maxHp||state.enemies.some(x=>x.dead||x.hp<x.maxHp)))return;km388Run.km1104=true;e.fought=1;kmP0BattleSnapshot(km388Run);}
'''+s[b:]
a=s.index('function km1105Write(){');b=s.index('function km1105Tick(',a)
s=s[:a]+'''function km1105Write(){const r=km388Run;if(!r||r.status!=='active'||!km3132IsXP(r.def)||!r.km1104||state.player.hp<=0)return false;const e=r.snapshot&&r.snapshot.entry1104;if(!e)return false;e.fought=1;e.live=km1105Live();r.k1105=0;return kmP0BattleSnapshot(r);}
'''+s[b:]
out=s.encode('utf-8');assert hashlib.sha256(out).hexdigest()=='9648ab8bead1bcf7bd9e93f0256a01457d040a9a0ee17e79e81971fcf244512d';Path(sys.argv[2]).write_bytes(out);print(hashlib.sha256(out).hexdigest())
