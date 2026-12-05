/* Diagnostic XP Arena stepper for one synthetic guardian-only encounter. No terminal settlement. */
const KM_QA_STEP=.04;
let kmQaStepping=false,kmQaWorking=false;
function kmQaMotionPack(){
 const c=kmNormalCast;
 if(kmMageCast||kmNovaCast||kmSpinCast||kmJumpCast)throw Error('unsupported cast');
 if(c&&(!c.e||c.wave!==state.enemies||c.owner!==state.player||c.run!==km388Run))throw Error('wrong cast owner');
 return kmQaCopy({moveTarget,path,pathDestination,flash,deathFX,km329Shots,km329Glow,
   normal:c?{enemy:c.e.id,extra:c.extra?.id??null}:null,visual:{dir:km347V.dir,attackDir:km347V.attackDir,kind:km347V.kind}});
}
function kmQaMotionRestore(x){
 const m=kmQaCopy(x.motion);
 ({moveTarget,path,pathDestination,flash,deathFX,km329Shots,km329Glow}=m);
 Object.assign(km347V,m.visual,{last:null,deadAt:null});
 kmNormalCast=null;
 if(m.normal){
  const e=state.enemies.find(e=>e.id===m.normal.enemy),extra=state.enemies.find(e=>e.id===m.normal.extra)||null;
  kmNormalStart(state.player,e,state.enemies,extra);
 }
}
function kmQaValidProgress(r,world){
 try{
  if(!r||r.schema!==1||r.kind!=='xparena'||r.phase!=='progress'||r.world!==world||
   typeof r.id!=='string'||r.id.length!==36||r.wave!==1||!Number.isSafeInteger(r.frame)||r.frame<=0||r.frame>400||
   !Number.isSafeInteger(r.seed)||r.seed<=0||r.seed>0xffffffff||typeof r.clock!=='number'||
   Math.abs(r.clock-(KM3132_XPA.time-r.frame*KM_QA_STEP))>1e-7||r.battle?.cast!==null)return false;
  const w=JSON.parse(world),s=r.scene,m=r.motion,p=s?.player,e=s?.enemies?.[0];
  if(!km393CompleteSave(w)||w.dungeonInterrupted!==true||w.classId!=='guardian'||s.classId!==w.classId||
     s.gender!=='m'||s.zone!==KM3132_XPA.zone||s.mode!=='game'||!s.paused||s.autoPath||
     s.xp!==w.xp||s.level!==w.level||s.level!==r.startLevel||
     w.bossLife?.xp_arena?.lastAt!==r.reservedAt||w.bossLife.xp_arena.used!==r.used||
     s.enemies.length!==1||e?.id!=='km3132-1-0'||e.dead||e.type!=='sentinel'||
     ![p.hp,p.maxHp,p.mp,p.maxMp,p.x,p.y,p.cd,p.skillCd,p.skill2Cd,p.skill3Cd,p.healCd,e.x,e.y,e.hp,e.maxHp,e.cd].every(Number.isFinite)||
     p.hp<=0||p.hp>p.maxHp||p.mp<0||p.mp>p.maxMp||e.hp<=0||e.hp>e.maxHp||
     s.targetId!=null&&s.targetId!==e.id||!m||m.normal&&(m.normal.enemy!==e.id||m.normal.extra!==null))return false;
  if(!Array.isArray(m.path)||m.path.length>256||![m.flash,m.deathFX,m.km329Shots].every(x=>Array.isArray(x)&&x.length<=128)||
    !m.path.every(a=>Number.isFinite(a?.x)&&Number.isFinite(a?.y))||!m.visual||typeof m.pathDestination!=='string')return false;
  return !blocked(s.zone,p.x,p.y)&&!blocked(s.zone,e.x,e.y);
 }catch(_){return false}
}
function kmQaNextRand(run){
 let x=run.qaSeed>>>0;
 x^=x<<13;x^=x>>>17;x^=x<<5;
 run.qaSeed=x>>>0;
 return run.qaSeed/4294967296;
}
function kmQaStepCore(max){
 const run=km388Run;
 if(!KM_QA_BRIDGE||!run?.qaInitial||run.def!==KM3132_XPA||run.status!=='active'||state.classId!=='guardian'||
    state.gender!=='m'||!kmQaEligible()||km395Suspended()||!Number.isInteger(max)||max<1||max>180)throw Error('invalid synthetic step');
 const random=Math.random;
 try{
  kmQaStepping=true;Math.random=()=>kmQaNextRand(run);
  state.paused=false;state.autoBattle=true;state.autoPath=false;state.skillAuto=[];
  for(let i=0;i<max;i++){
   if(run.qaFrame>=400||state.player.hp<50||state.enemies[0].hp<100||run.left<10)break;
   km388Tick(KM_QA_STEP);tick(KM_QA_STEP);run.qaFrame++;
  }
 }finally{Math.random=random;kmQaStepping=false;state.paused=true;}
 km388Hud();syncUI();
}
async function kmQaCheckpointProgress(max){
 if(kmQaWorking||!kmQaEligible()||!km388Run?.qaInitial||km388Run.qaTainted)return false;
 kmQaWorking=true;
 try{
  const previous=await kmQaRead(),x=previous?.entry,run=km388Run;
  if(!x||previous.reset||!kmQaValidRow(x,previous.world)||x.id!==run.qaInitial||(x.frame||0)!==run.qaFrame)return false;
  kmQaStepCore(max);
  const next={...x,phase:'progress',frame:run.qaFrame,clock:run.left,seed:run.qaSeed,scene:kmQaCopy(state),
    battle:kmQaCopy(run.combat),motion:kmQaMotionPack()};
  if(next.frame<=(x.frame||0)||!kmQaValidProgress(next,previous.world))throw Error('snapshot refused');
  if(globalThis.__kmQaProgressBeforeWrite){kmQaStatus={phase:'progress-waiting',id:x.id};await globalThis.__kmQaProgressBeforeWrite;}
  const done=await new Promise(ok=>{
   let tx;
   try{
    if(!kmQaEligible())return ok(false);
    const local=localStorage.getItem(SAVE_V32);
    if(local!==null&&local!==x.world&&local!==x.oldLocal)return ok(false);
    tx=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'});
    if(tx.durability!=='strict'){tx.abort();return ok(false)}
    const s=tx.objectStore(KM328_STORE),w=s.get(SAVE_V32),p=s.get(KM_QA_SLOT),r=s.getKey(KM328_RESET_INTENT);
    kmQaStatus={phase:'progress-queued',id:x.id};
    r.onsuccess=()=>{
     try{
      if(!kmQaEligible()||r.result!==undefined||w.result!==x.world||JSON.stringify(p.result)!==JSON.stringify(x)||
         localStorage.getItem(SAVE_V32)!==local){tx.abort();return;}
      s.put(x.world,SAVE_V32);s.put(next,KM_QA_SLOT);
     }catch(_){try{tx.abort()}catch(__){}}
    };
    tx.onabort=()=>ok(false);tx.onerror=()=>{};
    tx.oncomplete=()=>{kmQaStatus={phase:'progress-committed',id:x.id,frame:next.frame};ok(true)};
   }catch(_){try{tx?.abort()}catch(__){}ok(false)}
  });
  if(!done){run.qaTainted=true;kmQaStatus={phase:'progress-refused',id:x.id};return false}
  if(globalThis.__kmQaProgressHold)await globalThis.__kmQaProgressHold;
  return true;
 }catch(_){if(km388Run)km388Run.qaTainted=true;kmQaStatus={phase:'progress-refused'};return false;}
 finally{kmQaWorking=false;}
}
