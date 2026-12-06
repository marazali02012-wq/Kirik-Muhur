const {chromium}=require('../../forge-f01-speed-study/local-live/full-lab/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const exe=path.resolve('forge-f01-speed-study/local-live/full-lab/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell');
(async()=>{const b=await chromium.launch({executablePath:exe,args:['--no-sandbox']});let tests=[];for(const [kind,w] of [['once',393],['sonra',393],['sonra',320]]){
const p=await b.newPage({viewport:{width:w,height:w===320?568:852},deviceScaleFactor:1,isMobile:true,hasTouch:true});let errors=[];p.on('pageerror',e=>errors.push(String(e)));
await p.goto('file://'+path.resolve(kind==='once'?'km-detail/base.html':'km-detail/release/index.html'));await p.locator('#km3114Start').waitFor();
const start=await p.evaluate(async()=>{
 state.mode='game';state.classId='guardian';state.gender='f';state.level=24;state.paused=true;state.missionIndex=12;state.questRewards=Array.from({length:12},(_,i)=>'mission-'+i);state.equipment={};baseStats();state.player.hp=125;state.autoPath=false;state.autoBattle=false;
 $('app').dataset.kmScreen='world';closeModal();enterZone('village',808,610);state.paused=true;state.pet=true;state.petOpen=true;state.moving=true;km3155PetPos={zone:'village',x:state.player.x-54,y:state.player.y+12,dir:1,frame:3};
 for(const a of ['idle','walk'])await kmCastGet('ruh-tilkisi',a).img.decode();
 km325RewardOpen=false;km325RewardQueue.length=0;$('modal').classList.add('hidden');draw();
 return{pet:state.pet,petOpen:state.petOpen,petModel:KM_CAST_ART['ruh-tilkisi'].role};
});
assert(start.pet&&start.petOpen&&start.petModel==='pet');
await p.screenshot({path:'km-detail/'+kind+'-'+w+'-tilki.png'});
const fight=await p.evaluate(async()=>{
 state.pet=false;state.autoBattle=false;state.bossWallet=null;state.bossLife={};km325RewardOpen=false;km325RewardQueue.length=0;
 const m='muhur-kolosu';await kmCastGet(m,'idle').img.decode();km3106Menu('boss','individual');
 const art=$('km3106Portrait').dataset.castModel;km325RewardOpen=false;km325RewardQueue.length=0;
 const ok=await km388Start(KM388_DUNGEON);if(!ok)return{ok,toast:$('toast').textContent};
 state.paused=true;state.autoBattle=false;state.camera.shake=0;draw();
 return{ok,art,hp:state.enemies[0].hp,id:km388Run.def.id,foes:state.enemies.length,status:km388Run.status};
});
assert(fight.ok&&fight.art==='muhur-kolosu',JSON.stringify(fight));await p.screenshot({path:'km-detail/'+kind+'-'+w+'-kolos.png'});
const frames=await p.evaluate(async()=>{
 const a=document.createElement('canvas');a.width=240;a.height=250;const g=a.getContext('2d');let checked=0;
 for(const k of ['muhur-kolosu','ruh-tilkisi'])for(const [act,[n]] of Object.entries(KM_CAST_ART[k].a)){
  const item=kmCastGet(k,act);await item.img.decode();
  for(let dd=0;dd<8;dd++){
   g.clearRect(0,0,a.width,a.height);
   if(!kmCastDraw(g,k,act,dd,n-1,120,175,152,null,.88))throw Error('frame not drawn '+k+act+dd);
   let width=a.width,h=a.height;const d=g.getImageData(0,0,width,h).data;let count=0;
   for(let i=3;i<d.length;i+=4)if(d[i]>40)count++;
   if(count<100)throw Error('empty view '+k+act+dd);checked++;
  }
 }
 return{checked,viewportWidth:document.documentElement.scrollWidth,artBudget:kmCastPixels};
});
assert.equal(frames.checked,64);assert(frames.viewportWidth<=w);assert(frames.artBudget<=3400000);
assert.deepEqual(errors,[]);
tests.push({kind,w,fight,frames,errors});
await p.close();
}
assert.deepEqual(tests[0].fight,tests[1].fight);assert.deepEqual(tests[0].fight,tests[2].fight);
fs.writeFileSync('km-detail/patch/ui-qa.json',JSON.stringify(tests,null,2));console.log(tests);await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
