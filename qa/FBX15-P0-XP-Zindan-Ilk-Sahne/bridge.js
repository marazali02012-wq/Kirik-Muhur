/* QA only: synthetic XP Dungeon transport of its actual prepared scene. No battle/settlement. */
const KM_QA_BRIDGE=new URL(location.href).searchParams.get('qa')==='xp-dungeon-initial',KM_QA_SLOT=SAVE_V32+'.xpDungeonSyntheticInitial.v1';
let kmQaStatus={phase:'idle'},kmQaBootRow=null;
function kmQaCopy(x){return JSON.parse(JSON.stringify(x))}
function kmQaEligible(){
 return KM_QA_BRIDGE&&!KM220_PREVIEW&&!km325SaveBlocked&&kmCanWriteSave()&&typeof km328Db?.transaction==='function';
}
function kmQaRead(){
 return new Promise(ok=>{
  try{
   const tx=km328Db.transaction(KM328_STORE,'readonly'),s=tx.objectStore(KM328_STORE),w=s.get(SAVE_V32),e=s.get(KM_QA_SLOT),r=s.getKey(KM328_RESET_INTENT);
   tx.onabort=()=>ok(null);tx.onerror=()=>{};
   tx.oncomplete=()=>ok({world:w.result??null,entry:e.result??null,reset:r.result!==undefined});
  }catch(_){ok(null)}
 });
}
function kmQaValidRow(r,world){
 try{
  if(!r||r.schema!==1||r.kind!=='xpdungeon'||r.phase!=='initial'||r.world!==world||
   typeof r.id!=='string'||r.id.length<12||r.id.length>80||!r.scene||r.scene.zone!==KM3132_XPD.zone||
   !r.clock||r.clock!==KM3132_XPD.time||r.wave!==1||r.battle?.cast!==null||
   !Number.isSafeInteger(r.seed)||r.seed<=0||r.seed>0xffffffff)return false;
  const w=JSON.parse(world);if(!km393CompleteSave(w)||w.dungeonInterrupted!==true||
    w.classId!==r.scene.classId||w.level!==r.scene.level||w.xp!==r.scene.xp||w.level!==r.startLevel||
    !w.bossLife?.xp_dungeon||w.bossLife.xp_dungeon.lastAt!==r.reservedAt||w.bossLife.xp_dungeon.used!==r.used||!Number.isInteger(r.used)||r.used<1||r.used>KM3132_XPD.daily)return false;
  const p=r.scene.player,enemy=r.scene.enemies;
  if(!p||!Number.isFinite(p.hp)||p.hp===0||p.hp!==p.maxHp||p.mp!==p.maxMp||
    !Array.isArray(enemy)||enemy.length!==2||
    enemy.some((e,i)=>!e||e.id!=='km3132-1-'+i||e.type!==['shade','sentinel'][i]||
      e.lvl!==r.startLevel||e.hp!==(74+r.startLevel*13)||e.hp!==e.maxHp||e.dead||blocked(r.scene.zone,e.x,e.y))||
    r.scene.targetId!==null||r.scene.autoBattle!==false)return false;
  return !blocked(r.scene.zone,p.x,p.y)
 }catch(_){return false}
}
async function kmQaAdmit(previous,x){
 if(globalThis.__kmQaBeforeWrite){kmQaStatus={phase:'waiting',id:x.id};await globalThis.__kmQaBeforeWrite;}
 const won=await new Promise(ok=>{
  let tx;
  try{
   if(!kmQaEligible()||previous?.reset||previous?.entry||!previous?.world||km328Writing||km328Pending||
    !kmQaValidRow(x,x.world))return ok(false);
   // Do not silently overwrite a local-only save. A stale equivalent copy remains recoverable.
   const local=localStorage.getItem(SAVE_V32);
   if(local!==null&&local!==previous.world)return ok(false);
   tx=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'});
   if(tx.durability!=='strict'){tx.abort();return ok(false)}
   const s=tx.objectStore(KM328_STORE),w=s.get(SAVE_V32),e=s.getKey(KM_QA_SLOT),r=s.getKey(KM328_RESET_INTENT);
   kmQaStatus={phase:'queued',id:x.id};
   r.onsuccess=()=>{
    try{
     if(!kmQaEligible()||w.result!==previous.world||e.result!==undefined||r.result!==undefined||
      localStorage.getItem(SAVE_V32)!==local){tx.abort();return;}
     kmQaStatus={phase:'writing',id:x.id};
     s.put(x.world,SAVE_V32);s.put(x,KM_QA_SLOT);
    }catch(_){try{tx.abort()}catch(__){}}
   };
   tx.oncomplete=()=>{kmQaStatus={phase:'committed',id:x.id};ok(true)};
   tx.onerror=()=>{};tx.onabort=()=>ok(false);
  }catch(_){try{tx?.abort()}catch(__){}ok(false)}
 });
 if(won&&globalThis.__kmQaHold)await globalThis.__kmQaHold;
 return won
}
function kmQaRuntime(){return {moveTarget,path,pathDestination,flash,deathFX,km329Shots,km329Glow,km336FightT,km336Rode,km337Chan,km330Bubble,km330Screen,km325SaveClock,km387People,km387InVillage,worldLog:km391LogSnapshot()};}
function kmQaFrozen(){if(!KM_QA_BRIDGE||km388Run?.def!==KM3132_XPD)return false;return !!km388Run.qaInitial;}
function kmQaDisplay(){
 closeModal();state.paused=true;state.autoBattle=false;attackHeld=false;km388Run.clockAt=null;
 flash=[];deathFX=[];km329Shots=[];km329Glow=0;keys={};padOff();moveTarget=null;path=[];pathDestination='';
 km3109Camera(0,true);syncUI();paintMiniMap();km388Hud();km398SyncGuard();km391LogRestore({lines:[],title:'✧ XP ZİNDANI / QA'});km391ToastClear();
}
function kmQaRollback(snapshot,runtime,paused){
 km388Run=null;km3110Cache=null;state=snapshot;state.paused=paused;state.lastTick=performance.now();
 ({moveTarget,path,pathDestination,flash,deathFX,km329Shots,km329Glow,km336FightT,km336Rode,km337Chan,km330Bubble,km330Screen,km325SaveClock,km387People,km387InVillage}=runtime);
 attackHeld=false;keys={};padOff();worldDragId=null;km337Sw=null;
 km355Zone(state.zone);km376Zone(state.zone);miniMapLast=-1000;syncUI();km391LogRestore(runtime.worldLog);km398SyncGuard();
}
async function kmQaResume(){
 if(!kmQaEligible()||km388Run||km390Entering)return false;
 const previous=await kmQaRead(),x=previous?.entry;
 if(!previous||previous.reset||!kmQaValidRow(x,previous.world))return false;
 let local;try{local=localStorage.getItem(SAVE_V32);}catch(_){return false}
 // The local mirror can be precisely the prior save, not a conflicting copy.
 if(local!==null&&local!==x.world&&local!==x.oldLocal)return false;
 if(state.xp!==x.scene.xp||state.level!==x.startLevel||state.bossLife?.xp_dungeon?.lastAt!==x.reservedAt||
   state.bossLife.xp_dungeon.used!==x.used)return false;
 const old=state;const runtime=kmQaRuntime();
 state=kmQaCopy(x.scene);
 km388Run={snapshot:old,runtime,def:KM3132_XPD,status:'active',left:x.clock,clockAt:null,
  combat:kmQaCopy(x.battle),wave:x.wave,startLevel:x.startLevel,qaInitial:x.id,qaSeed:x.seed};
 kmQaDisplay();kmQaStatus={phase:'restored',id:x.id};
 return true
}
async function kmQaButton(b){
 const a=await kmQaRead();
 if(!b?.isConnected||!KM_QA_BRIDGE)return;
 if(!a||a.reset||(a.entry&&!kmQaValidRow(a.entry,a.world))){b.disabled=true;b.textContent='QA kayıt doğrulanamadı';return;}
 if(a.entry){b.disabled=false;b.textContent='QA: Aynı sahneyi göster';b.onclick=()=>kmQaResume();}
}
