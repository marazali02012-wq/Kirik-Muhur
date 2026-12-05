/* Local synthetic XP Arena only. One strict transaction at a time; no hidden-tab catch-up. */
const KM_QA_NATURAL_MODE=KM_QA_BRIDGE&&new URL(location.href).searchParams.get('clock')==='natural';
const KM_QA_NATURAL=Symbol('syntheticXPClock');
let kmQaNaturalOn=false,kmQaNaturalTimer=0,kmQaNaturalEpoch=0;
function kmQaNaturalAvailable(){
 return KM_QA_NATURAL_MODE&&kmQaEligible()&&!km395Suspended()&&document.visibilityState==='visible'&&
  km388Run?.def===KM3132_XPA&&!!km388Run.qaInitial&&km388Run.status==='active'&&
  !km388Run.qaTainted&&state.classId==='guardian'&&state.gender==='m';
}
function kmQaNaturalPaint(msg){
 const b=document.getElementById('kmQaNaturalControl');
 if(!b)return;
 b.textContent=msg||(kmQaNaturalOn?'QA: Duraklat':'QA: Doğal süreyi başlat');
 b.disabled=!!msg;
}
function kmQaNaturalStop(msg){
 kmQaNaturalEpoch++;
 kmQaNaturalOn=false;
 clearTimeout(kmQaNaturalTimer);kmQaNaturalTimer=0;
 kmQaNaturalPaint(msg);
}
function kmQaNaturalWake(epoch,notBefore){
 kmQaNaturalTimer=setTimeout(async()=>{
  if(epoch!==kmQaNaturalEpoch||!kmQaNaturalOn)return;
  if(!kmQaNaturalAvailable()){kmQaNaturalStop();return;}
  if(kmQaWorking){kmQaNaturalWake(epoch,performance.now()+40);return;}
  if(performance.now()<notBefore){kmQaNaturalWake(epoch,notBefore);return;}
  const at=performance.now();
  const ok=await kmQaCheckpointProgress(1,KM_QA_NATURAL);
  if(epoch!==kmQaNaturalEpoch||!kmQaNaturalOn)return;
  if(!ok){kmQaNaturalStop('QA: Son kaydı yeniden aç');return;}
  if(km388Run?.status!=='active'){kmQaNaturalStop('QA: Sonuç kaydedildi');return;}
  kmQaNaturalWake(epoch,Math.max(at+40,performance.now()));
 },Math.ceil(Math.max(0,notBefore-performance.now())));
}
function kmQaNaturalInstall(){
 if(!KM_QA_NATURAL_MODE||!km388Run?.qaInitial||state.classId!=='guardian'||state.gender!=='m')return;
 const prev=document.getElementById('kmQaNaturalControl');if(prev)prev.remove();
 const b=document.createElement('button');b.id='kmQaNaturalControl';b.type='button';
 b.style.cssText='position:fixed;left:50%;bottom:10px;transform:translateX(-50%);z-index:9999;padding:6px 10px;font:12px system-ui;color:#f1f8ff;background:#233645;border:1px solid #7894ad;border-radius:7px';
 b.addEventListener('click',()=>{
  if(kmQaNaturalOn){kmQaNaturalStop();return;}
  if(kmQaWorking||!kmQaNaturalAvailable())return;
  kmQaNaturalOn=true;kmQaNaturalPaint();kmQaNaturalWake(++kmQaNaturalEpoch,performance.now()+40);
 });
 document.body.append(b);kmQaNaturalPaint();
}
if(KM_QA_NATURAL_MODE){
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState!=='visible')kmQaNaturalStop();});
 addEventListener('pagehide',()=>kmQaNaturalStop());
}
