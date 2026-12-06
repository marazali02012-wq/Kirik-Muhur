// QA only: actual XP dungeon wave transitions over a seeded bounded stepper.
// No progress writes, terminal settlement, or autonomous timer.
let kmXpdStepping=false;
function kmXpdScan(budget){
 const r=km388Run;
 if(!KM_QA_BRIDGE||!r?.qaInitial||r.def!==KM3132_XPD||r.status!=='active'||r.wave>2||
    state.classId!=='guardian'||state.gender!=='m'||!kmQaEligible()||km395Suspended()||
    !Number.isSafeInteger(budget)||budget<1||budget>900)throw Error('unsupported seed fixture');
 const oldRandom=Math.random,timeline=[];
 const rand=()=>{let x=r.qaSeed>>>0;x^=x<<13;x^=x>>>17;x^=x<<5;r.qaSeed=x>>>0;return r.qaSeed/4294967296;};
 const sample=()=>({wave:r.wave,step:r.qaFrame||0,clock:r.left,seed:r.qaSeed,avatar:kmQaCopy(state.player),foes:kmQaCopy(state.enemies),
  target:state.targetId,ai:kmQaCopy(r.combat),walk:{target:moveTarget,path,pathDestination},
  pending:kmNormalCast?{enemy:kmNormalCast.e?.id,extra:kmNormalCast.extra?.id||null,sameList:kmNormalCast.wave===state.enemies}:null,
  casts:[!!kmMageCast,!!kmNovaCast,!!kmSpinCast,!!kmJumpCast],shots:kmQaCopy(km329Shots),death:kmQaCopy(deathFX)});
 const first=sample();
 try{
  kmXpdStepping=true;state.paused=false;state.autoBattle=true;state.autoPath=false;state.skillAuto=[];Math.random=rand;
  for(let i=0;i<budget;i++){
   if(r.wave!==first.wave||r.left<20||state.player.hp<=20||r.status!=='active'||r.qaFrame>=1200)break;
   const alive=state.enemies.filter(x=>!x.dead).length;
   if(r.wave===2&&alive<=1)break; // do not enter wave 3 in this probe
   km388Tick(.04);tick(.04);r.qaFrame=(r.qaFrame||0)+1;
   if(state.enemies.filter(x=>!x.dead).length!==alive||r.wave!==first.wave)timeline.push(sample());
  }
 }finally{Math.random=oldRandom;kmXpdStepping=false;state.paused=true;}
 km388Hud();syncUI();
 return {first,last:sample(),timeline,worldXP:r.snapshot.xp,used:r.snapshot.bossLife.xp_dungeon.used};
}
