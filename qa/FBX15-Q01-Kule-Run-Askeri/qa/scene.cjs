const fs=require('node:fs'),p=require('node:path'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url');
const root=p.resolve(__dirname,'..'),lab=p.resolve(root,'../forge-f01-speed-study/local-live/full-lab');
const {chromium}=require(lab+'/node_modules/playwright');
(async()=>{const br=await chromium.launch({executablePath:lab+'/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell',args:['--no-sandbox']});const rows=[];
try{
for(const [stage,w] of [['base',393],['release',393],['release',320]]){
 const page=await br.newPage({viewport:{width:w,height:w===320?568:852},deviceScaleFactor:1,isMobile:true,hasTouch:true,offline:true}),errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(p.join(root,stage,'index.html')).href);
 await page.locator('#km3114Start').click();
 for(let i=0;i<3;i++)await page.locator('#km329Next').click();
 const pre=await page.evaluate(async()=>{
   state.missionIndex=10;state.questRewards=Array.from({length:10},(_,i)=>'mission-'+i);
   state.level=22;state.questPhase='ready';state.autoPath=false;state.autoBattle=false;
   state.bossLife=km3101Won(KM3105_TOWER[1],km3101Won(KM3105_TOWER[0],{}));baseStats();state.player.hp=state.player.maxHp;
   km3106Menu('tower');
   const d=KM3105_TOWER[2],following=KM3105_TOWER[3];
   return {allowed:km3102Access(d).allowed,nextAllowed:km3102Access(following).allowed,
      card: $('km3159PowerInfo').textContent.includes('Rün Askeri') && $('km3159Floors').querySelector('.current').textContent.includes('Kat 3'),
      canvasWidth:document.documentElement.scrollWidth,header:$('km3106Challenge').textContent};
 });
 assert(pre.allowed);assert(!pre.nextAllowed);assert(pre.canvasWidth<=w);
 assert(pre.card);
 await page.screenshot({path:p.join(__dirname,`runesoldier-${stage}-lobby-${w}.jpg`),quality:92});
 await page.locator('#km3106Challenge').click();
 await page.waitForFunction(()=>km388Run?.def.id==='tower_3');
 const out=await page.evaluate(async()=>{
   const n='kule-run-askeri',art=KM_CAST_ART[n];state.paused=true;state.autoBattle=false;state.camera.shake=0;
   const e=state.enemies[0],def=km388Run.def,world=km388Run.snapshot;
   if(e.id!=='km388-boss'||state.enemies.length!==1)throw Error('unexpected actor');
   e.km3111Dir=0;e.km352Dir=0;e.facing='down'; // Same front pose for old and new screenshots.
   const stats={id:e.id,kind:e.km3111Kind,name:e.name,hp:e.maxHp,attack:e.attack,defense:e.def,speed:e.speed,x:e.homeX,y:e.homeY,playerHP:state.player.maxHp};
   let frames=0,minPixels=1e9,inWorld=0,death=0,bound=0,unrelated=0,fallback=0,group='world';
   let original=kmCastDraw,di=ctx.drawImage,originalOld=km355Draw,imgs=new Set();
   if(art){
     const c=document.createElement('canvas');c.width=c.height=280;const g=c.getContext('2d');
     for(const [act,[count]] of Object.entries(art.a)){
       const im=kmCastGet(n,act).img;await im.decode();imgs.add(im);
       for(let d=0;d<8;d++)for(let f=0;f<count;f++){
         g.clearRect(0,0,280,280);if(!kmCastDraw(g,n,act,d,f,130,205,132,null))throw Error('frame missing');
         const px=g.getImageData(0,0,280,280).data;let vis=0;for(let j=3;j<px.length;j+=4)vis+=px[j]>48;
         if(vis<90)throw Error('empty frame');minPixels=Math.min(minPixels,vis);frames++;
       }
     }
     ctx.drawImage=function(img,...args){
       if(imgs.has(img)){if(group==='world')inWorld++;if(group==='bound')bound++;if(group==='unrelated')unrelated++;if(group==='death')death++;}
       return di.call(this,img,...args);
     };
     try{
       draw();group='bound';km3111Paint(e,'boss');
       let priorDraws=0,shadeDraws=0;kmCastDraw=(...a)=>{if(a[1]==='kemik-nobetcisi')priorDraws++;if(a[1]==='kule-golge-bicagi')shadeDraws++;return original(...a);};
       group='unrelated';km3111Paint({...e,id:'different'},'boss');km3111Paint({...e,km3111Kind:'soldier:minion'},'boss');
       km388Run.def=KM3105_TOWER[0];try{km3111Paint(e,'boss');km3111Paint({...e,km3111Kind:'soldier:minion'},'boss');
         km388Run.def=KM3105_TOWER[1];km3111Paint({...e,km3111Kind:'soldier:rogue'},'boss');
       }finally{km388Run.def=def;kmCastDraw=original;}
       if(priorDraws!==1||shadeDraws!==1)throw Error('previous Tower atlases did not run');
       group='cast';let castDraws=0;const combat=km388Run.combat,oldCast=combat.cast,impact=combat.impact;
       combat.cast={left:.3,total:.6};combat.impact=0;
       kmCastDraw=(...a)=>{if(a[1]===n&&a[2]==='attack')castDraws++;return original(...a);};
       try{km3111Paint(e,'boss');}finally{combat.cast=oldCast;combat.impact=impact;kmCastDraw=original;}
       if(castDraws!==1)throw Error('wind-up did not draw the original seal-book attack');
       km388Run.def=KM3167_GEAR;try{km3111Paint(e,'boss');}finally{km388Run.def=def;}
       group='fallback';kmCastDraw=(...args)=>args[1]===n?false:original(...args);
       km355Draw=(...args)=>{fallback++;return originalOld(...args);};
       try{km3111Paint(e,'boss');}finally{kmCastDraw=original;km355Draw=originalOld;}
     }finally{ctx.drawImage=di;}
     const canonical=KM3105_TOWER.filter(x=>x.visual==='soldier:mage');
     if(canonical.length<2||!canonical.every(kmRuneTowerDef)||KM3105_TOWER.some(x=>x.visual!=='soldier:mage'&&kmRuneTowerDef(x))||kmRuneTowerDef({...def})||kmRuneTowerDef(KM3167_GEAR))throw Error('bad family scope');
   }
   draw();
   window.runesoldierPoke=()=>{
     const before=world.coins;group='death';
     // Apply a large controlled player stat, then resolve via the actual deal and kill path.
     state.paused=false;state.player.attack=10000;state.targetId=e.id;
     if(art)ctx.drawImage=function(img,...args){if(imgs.has(img)&&group==='death')death++;return di.call(this,img,...args);};
     try{
       deal(e,6);
       if(km388Run.status!=='won'||!e.dead)throw Error('no actual won state');
       if(!deathFX.some(d=>d.id==='km388-boss'))throw Error('no real death effect');
       const a=deathFX.find(d=>d.id==='km388-boss');a.t=.7;
       draw();
     }finally{ctx.drawImage=di;}
     const after=world.coins, reward=km388Run.reward;
     const duplicateFinish=km388Finish('won'),duplicateGrant=km3107Grant(km388Run);
     return {before,after,delta:after-before,rewardGold:reward.gold,preserved:world.coins===after,
       winCount:km3101San(world.bossLife)[def.id].wins,next:km3105Next(world)?.id,death,duplicateFinish,duplicateGrant};
   };
   return {zone:state.zone,stats,frames,minPixels:art?minPixels:null,inWorld,bound,unrelated,fallback};
 });
 assert.equal(out.zone,'arena');assert.equal(out.stats.name,'Rün Askeri');
 if(stage==='release'){assert.equal(out.frames,144);assert(out.inWorld>=1);assert.equal(out.bound,1);assert.equal(out.unrelated,0);assert.equal(out.fallback,1);}
 await page.screenshot({path:p.join(__dirname,`runesoldier-${stage}-arena-${w}.jpg`),quality:92});
 const reward=await page.evaluate(()=>window.runesoldierPoke());
 assert.equal(reward.delta,reward.rewardGold);assert(reward.preserved);assert.equal(reward.winCount,1);assert.equal(reward.next,'tower_4');
 assert.equal(reward.duplicateFinish,false);assert.equal(reward.duplicateGrant,null);if(stage==='release')assert(reward.death>0);
 assert.deepEqual(errors,[]);
 await page.screenshot({path:p.join(__dirname,`runesoldier-${stage}-death-${w}.jpg`),quality:92});
 rows.push({stage,w,...pre,...out,...reward,errors});await page.close();
}
for(const r of rows){assert.deepEqual(r.stats,rows[0].stats);assert.equal(r.rewardGold,rows[0].rewardGold);}
fs.writeFileSync(p.join(__dirname,'scene-results.json'),JSON.stringify(rows,null,2));console.log(JSON.stringify(rows));
} finally {await br.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
