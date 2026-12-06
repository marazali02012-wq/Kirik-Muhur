// Synthetic QA only: settle exactly the engine-observed XP Dungeon final wave.
let kmXpdSettling=false;
function kmXpdTerminalWorld(prior,at){
 const w=JSON.parse(prior);
 if(!km393CompleteSave(w)||w.level!==4||w.xp!==17||w.dungeonInterrupted!==true||
    !Number.isSafeInteger(at)||at<=w.savedAt||km3101Day(at)!==km3101Day(w.bossLife.xp_dungeon.lastAt))throw Error('invalid prior world');
 const reward=km3132Award(w,km3132Prize(KM3132_XPD,w.level),KM3132_XPD.kind,at);
 if(reward.xp!==304||reward.levels!==0||w.xp!==321||w.xp>=95*w.level)throw Error('invalid award');
 w.bossLife=km3101Won(KM3132_XPD,w.bossLife,at);
 w.savedAt=at;w.dungeonInterrupted=false;
 return {world:JSON.stringify(w),reward};
}
function kmXpdValidTerminal(x,world){
 try{
  if(x?.schema!==1||x.phase!=='terminal'||x.kind!=='xpdungeon'||x.status!=='won'||
     x.world!==world||typeof x.id!=='string'||x.id.length!==36||
     !Number.isSafeInteger(x.fromFrame)||x.fromFrame<=163||x.observed?.wave!==3||
     !Number.isSafeInteger(x.observed.step)||x.observed.step<=x.fromFrame||x.observed.step>1200||
     Math.abs(x.observed.clock-(KM3132_XPD.time-.04*x.observed.step))>1e-6||!Number.isFinite(x.observed.clock)||
     x.observed.foes!==4||x.observed.alive!==0||!Number.isSafeInteger(x.observed.seed)||x.observed.seed<1||x.observed.seed>0xffffffff)return false;
  const prior=JSON.parse(x.priorWorld),row=prior.bossLife.xp_dungeon;
  if(row.used!==x.used||row.lastAt!==x.reservedAt||x.used!==1||typeof x.oldLocal!=='string'&&x.oldLocal!==null)return false;
  const v=kmXpdTerminalWorld(x.priorWorld,x.at);
  return v.world===world&&JSON.stringify(x.reward)===JSON.stringify(v.reward);
 }catch(_){return false}
}
async function kmXpdSettle(){
 const r=km388Run;
 if(kmXpdSettling||kmXpdWorking||!kmQaEligible()||km395Suspended()||r?.def!==KM3132_XPD||
    r.status!=='active'||!r.qaInitial||r.qaTainted||r.qaFinishObserved||r.wave!==3)return false;
 kmXpdSettling=true;
 let advanced=false;
 try{
  const previous=await kmQaRead(),x=previous?.entry;
  if(!x||previous.reset||x.phase!=='wave-third'||x.id!==r.qaInitial||
     !kmXpdValidBoundary(x,previous.world)||x.frame!==r.qaFrame||x.seed!==r.qaSeed||x.clock!==r.left||
     JSON.stringify(state.enemies)!==JSON.stringify(x.scene.enemies)||
     r.snapshot.xp!==x.scene.xp||r.snapshot.level!==x.startLevel||!km3159Qualified(KM3132_XPD,r.snapshot))return false;
  advanced=true;
  const last=kmXpdScan(880,false,true).last;
  if(last.terminalSeen!=='won'||last.avatar.hp<=0||last.foes.some(y=>!y.dead))throw Error('no natural win');
  const at=Math.max(Date.now(),JSON.parse(x.world).savedAt+1);
  const {world,reward}=kmXpdTerminalWorld(x.world,at);
  const record={schema:1,phase:'terminal',kind:'xpdungeon',id:x.id,status:'won',world,priorWorld:x.world,oldLocal:x.oldLocal,
    used:x.used,reservedAt:x.reservedAt,at,fromFrame:x.frame,reward,observed:{wave:last.wave,step:last.step,clock:last.clock,seed:last.seed,
    foes:last.foes.length,alive:last.foes.filter(y=>!y.dead).length}};
  if(!kmXpdValidTerminal(record,world))throw Error('receipt mismatch');
  if(globalThis.__kmXpdTerminalBefore){kmQaStatus={phase:'terminal-waiting',id:x.id};await globalThis.__kmXpdTerminalBefore;}
  const ok=await new Promise(done=>{
   let tx;
   try{
    if(!kmQaEligible()||km395Suspended()||km388Run!==r)return done(false);
    const local=localStorage.getItem(SAVE_V32);
    if(local!==null&&local!==x.world&&local!==x.oldLocal)return done(false);
    tx=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'});
    if(tx.durability!=='strict'){tx.abort();return done(false);}
    const s=tx.objectStore(KM328_STORE),w=s.get(SAVE_V32),e=s.get(KM_QA_SLOT),reset=s.getKey(KM328_RESET_INTENT);
    kmQaStatus={phase:'terminal-queued',id:x.id};
    reset.onsuccess=()=>{
     try{
      if(!kmQaEligible()||km395Suspended()||km388Run!==r||reset.result!==undefined||
         w.result!==x.world||JSON.stringify(e.result)!==JSON.stringify(x)||localStorage.getItem(SAVE_V32)!==local){tx.abort();return;}
      s.put(world,SAVE_V32);s.put(record,KM_QA_SLOT);
     }catch(_){try{tx.abort()}catch(__){}}
    };
    tx.onerror=()=>{};tx.onabort=()=>done(false);
    tx.oncomplete=()=>{kmQaBootRow=record;kmQaStatus={phase:'terminal-committed',id:x.id,award:reward.xp};done(true);};
   }catch(_){try{tx?.abort()}catch(__){}done(false);}
  });
  if(!ok)throw Error('terminal transaction refused');
  if(globalThis.__kmXpdTerminalAfter)await globalThis.__kmXpdTerminalAfter;
  const won=JSON.parse(world);
  Object.assign(r.snapshot,{level:won.level,xp:won.xp,bossLife:won.bossLife});
  r.reward=reward;r.status='won';r.combat.cast=null;r.combat.impact=0;
  state.autoBattle=false;state.paused=true;km388Panel();km398SyncGuard();return true;
 }catch(_){if(advanced)r.qaTainted=true;kmQaStatus={phase:'terminal-refused',id:r.qaInitial};return false;}
 finally{kmXpdSettling=false;}
}
