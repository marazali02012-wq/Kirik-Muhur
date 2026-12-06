// Synthetic test-only XP dungeon defeat/timeout journal. Normal game and prior win path unchanged.
const KM_QA_NEG=new URL(location.href).searchParams.get('negative')==='1';
let kmXpdNegWorking=false;
function kmXpdNegWorld(previous,at){
 const w=JSON.parse(previous),row=w.bossLife?.xp_dungeon;
 if(!km393CompleteSave(w)||w.level!==4||w.xp!==17||w.dungeonInterrupted!==true||row?.used!==1||
    !Number.isSafeInteger(at)||at<=w.savedAt||km3101Day(at)!==km3101Day(row.lastAt))throw Error('unsupported negative fixture');
 w.savedAt=at;w.dungeonInterrupted=false;
 return JSON.stringify(w);
}
function kmXpdNegValid(x,world){
 try{
  if(!KM_QA_NEG||x?.schema!==1||x.kind!=='xpdungeon'||x.phase!=='terminal-negative'||x.world!==world||
     typeof x.id!=='string'||x.id.length!==36||x.used!==1||typeof x.oldLocal!=='string'&&x.oldLocal!==null||
     x.reward?.xp!==0||x.reward?.levels!==0||!['lost','timeout'].includes(x.status))return false;
  const o=x.observed,w=JSON.parse(x.priorWorld);
  if(o?.status!==x.status||o.wave!==1||!Number.isInteger(o.frame)||o.frame<1||o.frame>3751||
     !Number.isInteger(o.seed)||o.seed<1||o.seed>0xffffffff||!Number.isFinite(o.hp)||!Number.isFinite(o.left)||
     o.alive!==2||x.reservedAt!==w.bossLife?.xp_dungeon?.lastAt)return false;
  if(x.status==='timeout'?(o.left!==0||o.hp<=0||o.frame!==3750):
    (o.hp!==0||o.left<=0||Math.abs(o.left-(KM3132_XPD.time-o.frame*.04))>1e-5))return false;
  return kmXpdNegWorld(x.priorWorld,x.at)===world;
 }catch(_){return false;}
}
function kmXpdNegSim(r,kind){
 const old=Math.random;
 try{
  kmXpdStepping=true;state.paused=false;state.autoPath=false;state.skillAuto=[];
  if(kind==='lost'){state.player.hp=1;state.player.healCd=1e6;}
  else {state.manual156=true;state.player.cd=state.player.healCd=1e6;for(const e of state.enemies)e.cd=1e6;}
  state.autoBattle=kind==='lost';
  Math.random=()=>{let x=r.qaSeed>>>0;x^=x<<13;x^=x>>>17;x^=x<<5;r.qaSeed=x>>>0;return r.qaSeed/4294967296;};
  for(let i=0;i<3751&&!r.qaFinishObserved;i++){
   if(!km388Tick(.04))tick(.04);
   r.qaFrame=(r.qaFrame||0)+1;
  }
 }finally{Math.random=old;kmXpdStepping=false;state.paused=true;state.autoBattle=false;}
 return {status:r.qaFinishObserved,frame:r.qaFrame,left:r.left,wave:r.wave,hp:state.player.hp,
   alive:state.enemies.filter(e=>!e.dead).length,seed:r.qaSeed};
}
async function kmXpdSettleNegative(kind){
 const r=km388Run;
 if(!KM_QA_NEG||!['lost','timeout'].includes(kind)||!kmQaEligible()||km395Suspended()||kmXpdNegWorking||kmXpdWorking||
    kmXpdSettling||r?.status!=='active'||r.def!==KM3132_XPD||!r.qaInitial||r.qaTainted||r.qaFrame||r.wave!==1||r.left!==150||
    r.qaFinishObserved||state.classId!=='guardian'||state.gender!=='m'||state.level!==4||state.xp!==17)return false;
 kmXpdNegWorking=true;let advanced=false;
 try{
  const prev=await kmQaRead(),x=prev?.entry;
  if(!x||prev.reset||x.phase!=='initial'||x.id!==r.qaInitial||x.seed!==r.qaSeed||!kmQaValidRow(x,prev.world)||
     r.snapshot.xp!==17||r.snapshot.level!==4||state.player.hp!==x.scene.player.hp||
     JSON.stringify(state.enemies)!==JSON.stringify(x.scene.enemies))return false;
  advanced=true;const observed=kmXpdNegSim(r,kind);
  if(observed.status!==kind)throw Error('native outcome differs');
  const at=Math.max(Date.now(),JSON.parse(x.world).savedAt+1),world=kmXpdNegWorld(x.world,at);
  const receipt={schema:1,phase:'terminal-negative',kind:'xpdungeon',id:x.id,status:kind,at,world,priorWorld:x.world,
    oldLocal:x.oldLocal,used:x.used,reservedAt:x.reservedAt,observed,reward:{xp:0,levels:0}};
  if(!kmXpdNegValid(receipt,world))throw Error('invalid loss/timeout receipt');
  if(globalThis.__kmNegBefore){kmQaStatus={phase:'negative-waiting',id:x.id};await globalThis.__kmNegBefore;}
  const stored=await new Promise(done=>{
   let tx;
   try{
    if(!kmQaEligible()||km395Suspended()||km388Run!==r)return done(false);
    const local=localStorage.getItem(SAVE_V32);
    if(local!==null&&local!==x.world&&local!==x.oldLocal)return done(false);
    tx=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'});
    if(tx.durability!=='strict'){tx.abort();return done(false);}
    const s=tx.objectStore(KM328_STORE),wo=s.get(SAVE_V32),st=s.get(KM_QA_SLOT),reset=s.getKey(KM328_RESET_INTENT);
    kmQaStatus={phase:'negative-queued',id:x.id};
    reset.onsuccess=()=>{
     try{
      if(!kmQaEligible()||km395Suspended()||km388Run!==r||reset.result!==undefined||
         wo.result!==x.world||JSON.stringify(st.result)!==JSON.stringify(x)||localStorage.getItem(SAVE_V32)!==local){tx.abort();return;}
      s.put(world,SAVE_V32);s.put(receipt,KM_QA_SLOT);
     }catch(_){try{tx.abort()}catch(__){}}
    };
    tx.oncomplete=()=>{kmQaBootRow=receipt;kmQaStatus={phase:'negative-committed',id:x.id,status:kind};done(true);};
    tx.onerror=()=>{};tx.onabort=()=>done(false);
   }catch(_){try{tx?.abort()}catch(__){}done(false);}
  });
  if(!stored)throw Error('negative transaction refused');
  if(globalThis.__kmNegAfter)await globalThis.__kmNegAfter;
  r.status=kind;r.reward=receipt.reward;r.combat.cast=null;r.combat.impact=0;
  state.autoBattle=false;state.paused=true;km388Panel();km398SyncGuard();return true;
 }catch(_){if(advanced)r.qaTainted=true;kmQaStatus={phase:'negative-refused',id:r.qaInitial};return false;}
 finally{kmXpdNegWorking=false;}
}
