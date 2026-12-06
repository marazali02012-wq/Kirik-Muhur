let kmXpdWorking=false;
function kmXpdValidBoundary(x,world){
 try{
  const sc=x.scene,p=sc.player,w=JSON.parse(world),es=sc.enemies,m=x.motion,ai=x.battle;
  if(x.schema!==1||x.kind!=='xpdungeon'||x.phase!=='wave-boundary'||x.world!==world||x.wave!==2||
     typeof x.id!=='string'||x.id.length!==36||x.startLevel!==4||!Number.isSafeInteger(x.frame)||x.frame<1||x.frame>880||
     !Number.isSafeInteger(x.seed)||x.seed<=0||x.seed>0xffffffff||!Number.isFinite(x.clock)||
     Math.abs(x.clock-(KM3132_XPD.time-x.frame*.04))>1e-7||
     !km393CompleteSave(w)||!w.dungeonInterrupted||w.classId!=='guardian'||sc.classId!==w.classId||sc.gender!=='m'||
     sc.mode!=='game'||!sc.paused||sc.zone!==KM3132_XPD.zone||sc.xp!==w.xp||sc.level!==w.level||w.level!==x.startLevel||
     w.bossLife?.xp_dungeon?.used!==x.used||x.used!==1||w.bossLife.xp_dungeon.lastAt!==x.reservedAt||
     !p||![p.x,p.y,p.hp,p.mp,p.maxHp,p.maxMp,p.cd,p.skillCd,p.skill2Cd,p.skill3Cd,p.healCd].every(Number.isFinite)||
     p.hp<=0||p.hp>p.maxHp||p.mp<0||p.mp>p.maxMp||blocked(sc.zone,p.x,p.y)||
     !Array.isArray(es)||es.length!==3||es.some((a,i)=>!a||a.dead||a.id!=='km3132-2-'+i||a.type!==['sentinel','wisp','shade'][i]||
       a.lvl!==x.startLevel||a.hp!==a.maxHp||a.hp!==145||![a.x,a.y,a.cd,a.attack,a.def].every(Number.isFinite)||blocked(sc.zone,a.x,a.y))||
     sc.targetId!==null||ai?.phase!==2||ai.cast!==null||ai.impact!==0||
     !m||!m.mark||![m.mark.dir,m.mark.attackDir].every(Number.isFinite)||!m.path?.every(a=>Number.isFinite(a?.x)&&Number.isFinite(a?.y))||
     m.path.length>256||typeof m.pathDestination!=='string'||![m.flash,m.deathFX,m.shots].every(v=>Array.isArray(v)&&v.length<=128)||
     m.shots.length!==0||!Number.isFinite(m.glow))return false;
  return true;
 }catch(_){return false}
}
function kmXpdMotion(){
 if(kmNormalCast||kmMageCast||kmNovaCast||kmSpinCast||kmJumpCast||km329Shots.length)throw Error('pending casts at wave boundary');
 return kmQaCopy({moveTarget,path,pathDestination,flash,deathFX,shots:km329Shots,glow:km329Glow,
  mark:{dir:km347V.dir,attackDir:km347V.attackDir,kind:km347V.kind}});
}
function kmXpdRestore(x){
 const o=kmQaCopy(x.motion);
 ({moveTarget,path,pathDestination,flash,deathFX}=o);km329Shots=o.shots;km329Glow=o.glow;
 Object.assign(km347V,o.mark,{last:null,deadAt:null});state.autoBattle=x.scene.autoBattle;
}
async function kmXpdCommitBoundary(){
 const r=km388Run;if(kmXpdWorking||!kmQaEligible()||!r?.qaInitial||r.qaTainted||r.def!==KM3132_XPD||r.wave!==1)return false;
 kmXpdWorking=true;
 try{
  const before=await kmQaRead(),x=before?.entry;
  if(!x||before.reset||x.phase!=='initial'||x.id!==r.qaInitial||!kmQaValidRow(x,before.world))return false;
  kmXpdScan(880);
  const next={...x,phase:'wave-boundary',wave:r.wave,frame:r.qaFrame,clock:r.left,seed:r.qaSeed,
   scene:kmQaCopy(state),battle:kmQaCopy(r.combat),motion:kmXpdMotion()};
  if(!kmXpdValidBoundary(next,before.world))throw Error('exact wave 2 not available');
  if(globalThis.__kmXpdBeforeWrite){kmQaStatus={phase:'wave-waiting',id:x.id};await globalThis.__kmXpdBeforeWrite;}
  const done=await new Promise(ok=>{
   let q;
   try{
    if(!kmQaEligible()||km395Suspended())return ok(false);
    const l=localStorage.getItem(SAVE_V32);
    if(l!==null&&l!==x.world&&l!==x.oldLocal)return ok(false);
    q=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'});
    if(q.durability!=='strict'){q.abort();return ok(false)}
    const m=q.objectStore(KM328_STORE),world=m.get(SAVE_V32),stage=m.get(KM_QA_SLOT),reset=m.getKey(KM328_RESET_INTENT);
    kmQaStatus={phase:'wave-queued',id:x.id};
    reset.onsuccess=()=>{
     try{
      if(!kmQaEligible()||km395Suspended()||world.result!==x.world||
         JSON.stringify(stage.result)!==JSON.stringify(x)||reset.result!==undefined||localStorage.getItem(SAVE_V32)!==l){q.abort();return;}
      m.put(x.world,SAVE_V32);m.put(next,KM_QA_SLOT);
     }catch(_){try{q.abort()}catch(__){}}
    };
    q.onerror=()=>{};q.onabort=()=>ok(false);
    q.oncomplete=()=>{kmQaStatus={phase:'wave-committed',id:x.id,frame:next.frame};ok(true)};
   }catch(_){try{q?.abort()}catch(__){}ok(false)}
  });
  if(!done){r.qaTainted=true;kmQaStatus={phase:'wave-refused',id:x.id};return false}
  if(globalThis.__kmXpdAfterCommit)await globalThis.__kmXpdAfterCommit;
  return true;
 }catch(_){r.qaTainted=true;kmQaStatus={phase:'wave-refused',id:r.qaInitial};return false}
 finally{kmXpdWorking=false;}
}
