/* Synthetic XP Arena only: validate and settle an actual terminal result once.
 * Durable world and terminal receipt share a strict native transaction.
 * No public/production flow, wall-clock run, or other save APIs change.
 */
const KM_QA_OUTCOMES=new Set(['won','lost','timeout']);
function kmQaTerminalIntent(r,status){
 if(!kmQaStepping||!r?.qaSettling||r.qaIntent||!KM_QA_OUTCOMES.has(status))return false;
 if(status==='won'&&(state.enemies.length!==1||!state.enemies[0].dead||state.player.hp<=0||
   !km3159Qualified(r.def,r.snapshot)))return false;
 if(status==='lost'&&state.player.hp!==0)return false;
 if(status==='timeout'&&r.left!==0)return false;
 r.qaIntent={status,frame:r.qaFrame+1,clock:r.left,pHp:state.player.hp,eHp:state.enemies[0]?.hp??null};
 return true;
}
function kmQaValidTerminal(r,world){
 try{
  if(!r||r.schema!==1||r.kind!=='xparena'||r.phase!=='terminal'||r.world!==world||!KM_QA_OUTCOMES.has(r.status)||
   typeof r.id!=='string'||r.id.length!==36||!Number.isSafeInteger(r.observed?.frame)||
   ![r.observed?.pHp,r.observed?.eHp,r.observed?.clock].every(Number.isFinite)||
   r.observed.frame<=r.fromFrame||r.observed.frame>2500||r.observed.status!==r.status||
   (r.status==='won'&&!(r.observed.eHp===0&&r.observed.pHp>0))||
   (r.status==='lost'&&r.observed.pHp!==0)||(r.status==='timeout'&&r.observed.clock!==0))return false;
  const pre=JSON.parse(r.priorWorld),out=JSON.parse(world);
  if(!km393CompleteSave(out)||!km393CompleteSave(pre)||pre.dungeonInterrupted!==true||out.dungeonInterrupted!==false||
   pre.bossLife.xp_arena.lastAt!==r.reservedAt||out.bossLife.xp_arena.lastAt!==r.reservedAt||
   pre.bossLife.xp_arena.used!==r.used||out.bossLife.xp_arena.used!==r.used||
   out.savedAt<=pre.savedAt||out.savedAt!==r.at)return false;
  const reward=r.status==='won'?km3132Award(pre,km3132Prize(KM3132_XPA,pre.level),KM3132_XPA.kind,r.at):{xp:0,levels:0};
  if(reward.xp!==r.reward?.xp||reward.levels!==r.reward?.levels||pre.xp!==out.xp||pre.level!==out.level)return false;
  if(r.status==='won')pre.bossLife.xp_arena.wins++;
  if(reward.levels){pre.hp=out.hp;pre.mp=out.mp;}
  pre.savedAt=r.at;pre.dungeonInterrupted=false;
  return JSON.stringify(pre)===world;
 }catch(_){return false;}
}
function kmQaTerminalRun(r,auto){
 const random=Math.random;
 try{
  kmQaStepping=true;r.qaSettling=true;Math.random=()=>kmQaNextRand(r);
  state.paused=false;state.autoBattle=auto;state.autoPath=false;state.skillAuto=[];
  for(;!r.qaIntent&&r.qaFrame<2252;){
   if(!km388Tick(KM_QA_STEP))tick(KM_QA_STEP);
   r.qaFrame++;
  }
 }finally{Math.random=random;r.qaSettling=false;kmQaStepping=false;state.paused=true;state.autoBattle=false;}
 return r.qaIntent;
}
async function kmQaTerminal(auto=true){
 if(kmQaWorking||typeof auto!=='boolean'||!kmQaEligible()||!km388Run?.qaInitial||km388Run.qaTainted||
    km388Run.status!=='active'||state.classId!=='guardian'||state.gender!=='m'||km395Suspended())return false;
 kmQaWorking=true;
 try{
  const prior=await kmQaRead(),x=prior?.entry,r=km388Run;
  if(!x||prior.reset||x.phase!=='progress'||!kmQaValidProgress(x,prior.world)||
     x.id!==r.qaInitial||x.frame!==r.qaFrame||r.qaIntent)return false;
  const observed=kmQaTerminalRun(r,auto);
  if(!observed)throw Error('No terminal outcome');
  const out=JSON.parse(prior.world),view=kmQaCopy(r.snapshot);
  const at=Math.max(Date.now(),out.savedAt+1),status=observed.status;
  const reward=status==='won'?km3132Award(view,km3132Prize(r.def,r.startLevel),r.def.kind,at):{xp:0,levels:0};
  if(status==='won'){
   out.bossLife.xp_arena.wins++;
   view.bossLife=kmQaCopy(out.bossLife);
   if(reward.levels){
    const active=state;try{state=view;baseStats();view.player.hp=view.player.maxHp;view.player.mp=view.player.maxMp;}finally{state=active;}
    out.hp=Math.round(view.player.hp);out.mp=Math.round(view.player.mp);
   }
  }
  out.level=view.level;out.xp=view.xp;out.savedAt=at;out.dungeonInterrupted=false;
  const world=JSON.stringify(out),receipt={schema:1,kind:'xparena',phase:'terminal',id:x.id,status,priorWorld:x.world,
   oldLocal:x.oldLocal,world,reservedAt:x.reservedAt,used:x.used,fromFrame:x.frame,at,observed,reward};
  if(!kmQaValidTerminal(receipt,world))throw Error('Terminal receipt refused');
  if(globalThis.__kmQaTerminalBefore){kmQaStatus={phase:'terminal-waiting',id:x.id};await globalThis.__kmQaTerminalBefore;}
  const ok=await new Promise(resolve=>{
   let tx;
   try{
    if(!kmQaEligible())return resolve(false);
    const local=localStorage.getItem(SAVE_V32);
    if(local!==null&&local!==x.world&&local!==x.oldLocal)return resolve(false);
    tx=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'});
    if(tx.durability!=='strict'){tx.abort();return resolve(false)}
    const s=tx.objectStore(KM328_STORE),a=s.get(SAVE_V32),b=s.get(KM_QA_SLOT),c=s.getKey(KM328_RESET_INTENT);
    kmQaStatus={phase:'terminal-queued',id:x.id};
    c.onsuccess=()=>{
     try{
      if(!kmQaEligible()||c.result!==undefined||a.result!==x.world||JSON.stringify(b.result)!==JSON.stringify(x)||
         localStorage.getItem(SAVE_V32)!==local){tx.abort();return}
      s.put(world,SAVE_V32);s.put(receipt,KM_QA_SLOT);
     }catch(_){try{tx.abort()}catch(__){}}
    };
    tx.onerror=()=>{};tx.onabort=()=>resolve(false);
    tx.oncomplete=()=>{kmQaBootRow=receipt;kmQaStatus={phase:'terminal-committed',id:x.id,award:reward.xp,status};resolve(true);};
   }catch(_){try{tx?.abort()}catch(__){}resolve(false)}
  });
  if(!ok){r.qaTainted=true;kmQaStatus={phase:'terminal-refused'};return false;}
  if(globalThis.__kmQaTerminalHold)await globalThis.__kmQaTerminalHold;
  r.snapshot=view;r.status=status;r.reward=reward;r.combat.cast=null;r.combat.impact=0;
  km388Panel();km398SyncGuard();return true;
 }catch(_){if(km388Run)km388Run.qaTainted=true;kmQaStatus={phase:'terminal-refused'};return false;}
 finally{kmQaWorking=false;}
}
