// Synthetic XP dungeon only: first scene through native wave 1→2, one durable frame at a time.
const KM_XPD_CLOCK=KM_QA_BRIDGE&&new URL(location.href).searchParams.get('clock')==='natural';
let kmXpdClockOn=false,kmXpdClockBusy=false,kmXpdClockTimer=0,kmXpdClockEpoch=0,kmXpdClockPageGone=false;
function kmXpdClockStamp(){
 const r=km388Run;
 return kmQaCopy({frame:r.qaFrame||0,seed:r.qaSeed,clock:r.left,wave:r.wave,player:state.player,
  foes:state.enemies,target:state.targetId,battle:r.combat,moveTarget,path,pathDestination,
  pending:kmNormalCast?[kmNormalCast.e?.id,kmNormalCast.extra?.id||null]:null,
  shots:km329Shots,manual:state.manual156??null,dir:km347V.dir,attackDir:km347V.attackDir,kind:km347V.kind});
}
function kmXpdClockValid(x,world){
 try{
  return KM_XPD_CLOCK&&x.phase==='clock-active'&&x.id===x.start?.id&&x.world===world&&x.used===x.start.used&&
   x.reservedAt===x.start.reservedAt&&kmQaValidRow(x.start,world)&&x.start.phase==='initial'&&
   x.start.startLevel===4&&x.start.used===1&&x.start.scene.xp===17&&
   x.start.scene.classId==='guardian'&&x.start.scene.gender==='m'&&Number.isSafeInteger(x.frame)&&
   x.frame>=1&&x.frame<=880&&[1,2].includes(x.wave)&&x.stamp?.wave===x.wave&&x.stamp.frame===x.frame&&
   Number.isSafeInteger(x.stamp.seed)&&x.stamp.seed>0&&x.stamp.seed<=0xffffffff&&
   Math.abs(x.stamp.clock-(150-.04*x.frame))<1e-7;
 }catch(_){return false;}
}
async function kmXpdClockAttackReady(){
 // Normal attack chooses delayed impact only when its atlas is ready. Use the real atlas before either path.
 if(km347Ready('attack'))return true;
 try{await KM347_IMAGES.attack?.decode();return km347Ready('attack');}
 catch(_){return false;}
}
function kmXpdClockStep(){
 const r=km388Run,old=Math.random;
 if(!KM_XPD_CLOCK||!km347Ready('attack')||r.def!==KM3132_XPD||r.wave!==1||r.status!=='active'||r.qaFinishObserved||
  (r.qaFrame||0)>=880||state.player.hp<=20||km395Suspended())throw Error('unsupported wave frame');
 try{
  kmXpdStepping=true;state.paused=false;state.autoBattle=true;state.autoPath=false;state.skillAuto=[];
  Math.random=()=>{let x=r.qaSeed>>>0;x^=x<<13;x^=x>>>17;x^=x<<5;r.qaSeed=x>>>0;return r.qaSeed/4294967296;};
  if(!km388Tick(.04))tick(.04);
  r.qaFrame=(r.qaFrame||0)+1;
  if(r.status!=='active'||r.qaFinishObserved||state.player.hp<=20||r.wave>2||
   kmMageCast||kmNovaCast||kmSpinCast||kmJumpCast||km329Shots.length)throw Error('unsupported checkpoint state');
 }finally{Math.random=old;kmXpdStepping=false;state.paused=true;}
}
function kmXpdClockRestore(x){
 for(let i=0;i<x.frame;i++)kmXpdClockStep();
 if(JSON.stringify(kmXpdClockStamp())!==JSON.stringify(x.stamp))throw Error('checkpoint replay differs');
 km388Hud();syncUI();
}
function kmXpdClockPaint(message){
 const el=document.getElementById('kmXpdClockControl');
 if(el){el.disabled=!!message;el.textContent=message||(kmXpdClockOn?'QA: Duraklat':'QA: Zindan saatini başlat');}
}
function kmXpdClockStop(message){
 kmXpdClockOn=false;++kmXpdClockEpoch;clearTimeout(kmXpdClockTimer);kmXpdClockPaint(message);
}
function kmXpdClockVisible(){
 return KM_XPD_CLOCK&&!kmXpdClockPageGone&&document.visibilityState==='visible'&&!km395Suspended()&&kmQaEligible();
}
async function kmXpdClockSave(epoch){
 const r=km388Run;
 kmXpdClockBusy=true;
 try{
  const prior=await kmQaRead(),x=prior?.entry;
  if(epoch!==kmXpdClockEpoch||!kmXpdClockVisible())return 'stopped';
  if(!x||prior.reset||!['initial','clock-active'].includes(x.phase)||!kmQaValidRow(x,prior.world)||
   x.id!==r.qaInitial||km388Run!==r||(x.frame||0)!==(r.qaFrame||0)||
   (x.stamp?.seed??x.seed)!==r.qaSeed)throw Error('stale checkpoint');
  const initial=x.start??x;
  const local=localStorage.getItem(SAVE_V32);
  if(local!==null&&local!==x.world&&local!==initial.oldLocal)throw Error('local conflict');
  kmXpdClockStep();
  const next={phase:'clock-active',id:x.id,world:x.world,used:x.used,reservedAt:x.reservedAt,
   frame:r.qaFrame,wave:r.wave,start:initial,stamp:kmXpdClockStamp()};
  if(!kmXpdClockValid(next,x.world))throw Error('invalid frame');
  const ok=await new Promise(resolve=>{
   let tx;
   try{
    tx=km328Db.transaction(KM328_STORE,'readwrite',{durability:'strict'});
    if(tx.durability!=='strict'){tx.abort();return resolve(false);}
    const s=tx.objectStore(KM328_STORE),w=s.get(SAVE_V32),p=s.get(KM_QA_SLOT),reset=s.getKey(KM328_RESET_INTENT);
    kmQaStatus={phase:'clock-queued',frame:next.frame};
    reset.onsuccess=()=>{
     try{
      if(!kmXpdClockVisible()||km388Run!==r||w.result!==x.world||
       JSON.stringify(p.result)!==JSON.stringify(x)||reset.result!==undefined||
       localStorage.getItem(SAVE_V32)!==local)throw Error('checkpoint conflict');
      s.put(next,KM_QA_SLOT);
     }catch(_){try{tx.abort();}catch(__){}}
    };
    tx.onerror=()=>{};tx.onabort=()=>resolve(false);
    tx.oncomplete=()=>{kmQaBootRow=next;kmQaStatus={phase:'clock-committed',frame:next.frame,wave:next.wave};resolve(true);};
   }catch(_){try{tx?.abort();}catch(__){}resolve(false);}
  });
  if(!ok)throw Error('checkpoint aborted');
  if(globalThis.__kmXpdClockAfter)await globalThis.__kmXpdClockAfter;
  km388Hud();syncUI();return 'ok';
 }catch(_){
  if(r)r.qaTainted=true;
  kmQaStatus={phase:'clock-refused',frame:r?.qaFrame||0};
  kmXpdClockStop('QA: Son kaydı yeniden aç');return 'error';
 }finally{kmXpdClockBusy=false;}
}
function kmXpdClockSchedule(epoch,at){
 kmXpdClockTimer=setTimeout(async()=>{
  if(epoch!==kmXpdClockEpoch||!kmXpdClockOn)return;
  if(!kmXpdClockVisible()){kmXpdClockStop();return;}
  if(performance.now()<at){kmXpdClockSchedule(epoch,at);return;}
  const start=performance.now(),out=await kmXpdClockSave(epoch);
  if(epoch!==kmXpdClockEpoch)return;
  if(out!=='ok'||!kmXpdClockOn){kmXpdClockStop();return;}
  if(km388Run?.wave===2){kmXpdClockStop('QA: Dalga 2 kaydedildi');return;}
  kmXpdClockSchedule(epoch,Math.max(start+40,performance.now()));
 },Math.ceil(Math.max(0,at-performance.now())));
}
function kmXpdClockInstall(){
 if(!KM_XPD_CLOCK||!km388Run?.qaInitial||state.classId!=='guardian'||state.gender!=='m'||state.level!==4||state.xp!==17)return;
 document.getElementById('kmXpdClockControl')?.remove();
 const el=document.createElement('button');el.id='kmXpdClockControl';el.type='button';
 el.style.cssText='position:fixed;right:8px;bottom:23%;z-index:9999;padding:6px 10px;font:12px system-ui;color:#f1f8ff;background:#233645;border:1px solid #7894ad;border-radius:7px';
 el.onclick=async()=>{
  if(kmXpdClockOn){kmXpdClockStop();return;}
  if(kmXpdClockBusy||!kmXpdClockVisible()||km388Run?.status!=='active'||km388Run.qaTainted||km388Run.wave!==1)return;
  const e=++kmXpdClockEpoch;
  kmXpdClockPaint('QA: Animasyon yükleniyor');
  const ready=await kmXpdClockAttackReady();
  if(e!==kmXpdClockEpoch)return;
  if(!ready){kmXpdClockStop('QA: Saldırı animasyonu yüklenemedi');return;}
  if(!kmXpdClockVisible()){kmXpdClockStop();return;}
  kmXpdClockOn=true;kmXpdClockPaint();kmXpdClockSchedule(e,performance.now()+40);
 };
 document.body.append(el);kmXpdClockPaint(km388Run.wave===2?'QA: Dalga 2 kaydedildi':'');
}
if(KM_XPD_CLOCK){
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState!=='visible')kmXpdClockStop();});
 addEventListener('pagehide',()=>{kmXpdClockPageGone=true;kmXpdClockStop();});
 addEventListener('pageshow',()=>{kmXpdClockPageGone=false;});
}
