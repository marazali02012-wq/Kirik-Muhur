const {chromium}=require('../../forge-f01-speed-study/local-live/full-lab/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const exe=path.resolve('forge-f01-speed-study/local-live/full-lab/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell');
(async()=>{const which=process.argv[2]||'base',w=+(process.argv[3]||393),h=w===320?568:852;
const b=await chromium.launch({executablePath:exe,args:['--no-sandbox']});const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:true,hasTouch:true});const errors=[];p.on('pageerror',e=>errors.push(String(e)));
await p.goto('file://'+path.resolve(which==='base'?'km-cast/base.html':'km-cast/release/index.html'));await p.locator('#km3114Start').waitFor();
const snapshot=await p.evaluate(()=>({ids:Object.values(KM326_NPCS).flat().map(n=>[n.id,n.name,n.sprite]),roles:KM387_PATROLS.map(p=>[p.id,p.role]),map:Object.keys(KM326_CREATURES),worldBosses:KM3102_BOSSES.reduce((s,x)=>(s[x.kind]=(s[x.kind]||0)+1,s),{})}));
for(const [z,x,y,picture] of [['village',800,610,'koy'],['forest',1037,740,'orman']]){
 await p.evaluate(({z,x,y})=>{state.mode='game';state.classId='guardian';state.gender='f';state.level=45;state.paused=true;state.missionIndex=40;state.player.hp=125;state.autoPath=false;state.autoBattle=false;state.equipment={};state.pet=true;state.petOpen=true;baseStats();closeModal();$('app').dataset.kmScreen='world';$('modal').classList.add('hidden');enterZone(z,x,y);state.paused=true;state.camera.shake=0;state.moving=false;state.walkPhase=0;syncUI();draw();},{z,x,y});
 await p.waitForTimeout(500);await p.evaluate(()=>draw());await p.screenshot({path:'km-cast/'+which+'-'+w+'-'+picture+'.png'});
}
const ins=await p.evaluate(async()=>{state.bossWallet=null;state.bossLife={};state.autoBattle=false;const ok=await km388Start(KM388_DUNGEON);if(!ok)return{ok,access:km3102Access(KM388_DUNGEON)};state.paused=true;state.autoBattle=false;state.camera.shake=0;draw();return{ok,id:km388Run.def.id,foes:state.enemies.length,health:state.enemies[0]?.hp,phase:km388Run.status};});
assert(ins.ok,JSON.stringify(ins));await p.waitForTimeout(500);await p.evaluate(()=>draw());await p.screenshot({path:'km-cast/'+which+'-'+w+'-boss.png'});
await p.evaluate(()=>{km388Run=null;});
if(which==='new'){
 const qa=await p.evaluate(async()=>{
  const cv=document.createElement('canvas');cv.width=210;cv.height=240;const g=cv.getContext('2d');
  let tested=0, named=0,max=0;
  for(const actors of Object.values(KM326_NPCS))for(const n of actors){if(KM_CAST_ART[n.id]?.role!=='npc')throw Error(n.id+' unmapped');named++;}
  for(const [key,m] of Object.entries(KM_CAST_ART)){
   for(const [act,[n]] of Object.entries(m.a)){
    const r=kmCastGet(key,act);await r.img.decode();
    for(const dir of [0,2,4,6]){if(!kmCastDraw(g,key,act,dir,n-1,105,190,138))throw Error(key+act);tested++;}
    max=Math.max(max,kmCastPixels);if(kmCastPixels>3400000||KM_CAST_CACHE.size>12)throw Error('cache bound');
   }
  }
  const ui=document.createElement('canvas');ui.width=96;ui.height=120;document.body.append(ui);
  const portrait=kmCastGet('smith','idle');await portrait.img.decode();
  if(!kmCastPortrait(ui,'smith',1)||ui.dataset.castModel!=='smith')throw Error('wrong portrait');
  ui.remove();
  const walk=kmCastGet('ambient-guard','walk');await walk.img.decode();if(!kmCastDraw(g,'ambient-guard','walk',2,1,100,190,88))throw Error('ambient old model fallback');
  const el=$('app');if(el.scrollWidth>innerWidth)throw Error('viewport overflow');
  return{tested,named,max,cache:KM_CAST_CACHE.size,models:Object.keys(KM_CAST_ART).length};
 });
 assert.equal(qa.named,14);assert.equal(qa.models,21);assert.equal(qa.tested,172);
 snapshot.castQa=qa;
}
assert.deepEqual(errors,[]);
fs.writeFileSync('km-cast/'+which+'-'+w+'-qa.json',JSON.stringify({snapshot,ins,errors},null,2));console.log({which,w,ins,qa:snapshot.castQa});await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
