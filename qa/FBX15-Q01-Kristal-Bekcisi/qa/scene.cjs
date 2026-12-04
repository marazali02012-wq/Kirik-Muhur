const fs=require('node:fs'),p=require('node:path'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url');
const root=p.resolve(__dirname,'..'),lab=p.resolve(root,'../forge-f01-speed-study/local-live/full-lab');
const {chromium}=require(lab+'/node_modules/playwright');
(async()=>{const br=await chromium.launch({executablePath:lab+'/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell',args:['--no-sandbox']}); const rows=[];
try {
for(const [stage,w] of [['base',393],['release',393],['release',320]]){
 const page=await br.newPage({viewport:{width:w,height:w===320?568:852},deviceScaleFactor:1,isMobile:true,hasTouch:true,offline:true}), errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(p.join(root,stage,'index.html')).href);
 await page.locator('#km3114Start').waitFor();
 const out=await page.evaluate(async()=>{
  const atlas='kristal-bekcisi',ids=['crystalGolem0','crystalGolem1','crystalGolem2'], x=608,y=768;
  state.mode='game';state.classId='guardian';state.gender='f';state.level=18;state.paused=true;state.missionIndex=33;const early=enemiesFor('crystalruins').filter(e=>e.type==='crystalGolem').length;state.missionIndex=34;const unlocked=enemiesFor('crystalruins').filter(e=>e.type==='crystalGolem').length;if(early!==0||unlocked!==3)throw Error('unlock drift');state.questPhase='hunt';state.missionKills=0;state.questRewards=Array.from({length:34},(_,i)=>'mission-'+i);state.equipment={};baseStats();state.player.hp=125;state.autoPath=false;state.autoBattle=false;
  $('app').dataset.kmScreen='world';closeModal();enterZone('crystalruins',x,y);state.paused=true;state.autoBattle=false;state.camera.shake=0;$('modal').classList.add('hidden');
  await Promise.all(Object.keys(KM355_ATLAS.crystal154).map(k=>km355Load('crystal154')[k].decode()));
  const echoGuards=state.enemies.filter(e=>e.type==='echoGuard').map(e=>({id:e.id,hp:e.hp,x:e.x,y:e.y,attack:e.attack,def:e.def,speed:e.speed}));
  if(echoGuards.length!==4)throw Error('Unexpected echo IDs '+JSON.stringify(echoGuards));
  const golems=state.enemies.filter(e=>e.type==='crystalGolem').map(e=>({id:e.id,x:e.x,y:e.y,hp:e.hp,attack:e.attack,def:e.def,speed:e.speed}));if(golems.length!==3||!ids.every(id=>golems.some(e=>e.id===id)))throw Error('missing crystal golems');
  const art=KM_CAST_ART[atlas],images=new Set();let frames=0,inWorld=0,bound=0,echoUntouched=0,unrelated=0,fallback=0,death=0,cornerSamples=1e9;
  if(art){
   const c=document.createElement('canvas');c.width=c.height=280;const g=c.getContext('2d');
   for(const [act,[count]] of Object.entries(art.a)){
    const im=kmCastGet(atlas,act).img;await im.decode();images.add(im);
    for(let d=0;d<8;d++)for(let i=0;i<count;i++){
     g.clearRect(0,0,280,280);if(!kmCastDraw(g,atlas,act,d,i,140,204,132,null))throw Error(act+' no draw');
     const px=g.getImageData(0,0,280,280).data;let vis=0;
     for(let j=3;j<px.length;j+=4)vis+=px[j]>48;
     cornerSamples=Math.min(cornerSamples,vis);if(vis<90)throw Error(act+' empty');frames++;
    }
   }
   await kmCastGet('yanki-muhafizi','idle').img.decode();
   const drawImage=ctx.drawImage,original=kmCastDraw;let group='world';const old=km355Load('crystal154').idle;
   ctx.drawImage=function(img,...args){
    if(images.has(img)){
      if(group==='world')inWorld++;if(group==='bound')bound++;if(group==='unrelated')unrelated++;if(group==='death')death++;
    }
    if(img===old&&group==='fallback')fallback++;
    return drawImage.call(this,img,...args);
   };
   try{
    draw();group='bound';
    for(const e of state.enemies.filter(e=>e.type==='crystalGolem'))sprite(e,e.type);
    const e=state.enemies.find(e=>e.id==='crystalGolem0');
    group='unrelated';const echo=state.enemies.find(e=>e.id==='echoGuard0');
    let originalProbe=kmCastDraw;kmCastDraw=(...args)=>{if(args[1]==='yanki-muhafizi')echoUntouched++;return originalProbe(...args);};
    try{sprite(echo,echo.type);}finally{kmCastDraw=originalProbe;}sprite({...e,id:'challengeGolem'},e.type);
    state.zone='forest';try{sprite(e,e.type);}finally{state.zone='crystalruins';}
    group='death';sprite({...e,deathPreview:true,t:.33,life:.74},e.type);
    group='fallback';kmCastDraw=(...args)=>args[1]===atlas?false:original(...args);sprite(e,e.type);
   }finally{ctx.drawImage=drawImage;kmCastDraw=original;}
  }
  draw();
  return {zone:state.zone,echoGuards,golems,early,unlocked,frames,inWorld,bound,echoUntouched,unrelated,fallback,death,minAlphaPixels:art?cornerSamples:null,scroll:document.documentElement.scrollWidth};
 });
 assert.equal(out.zone,'crystalruins');assert(out.scroll<=w);assert.deepEqual(errors,[]);
 if(stage==='release'){assert.equal(out.frames,144);assert(out.inWorld>=1);assert.equal(out.bound,3);assert.equal(out.echoUntouched,1);assert.equal(out.unrelated,0);assert.equal(out.death,1);assert(out.fallback>0);}
 await page.screenshot({path:p.join(__dirname,`crystal-${stage}-${w}.jpg`),quality:92});
 rows.push({stage,w,...out,errors});await page.close();
}
for(const r of rows){assert.deepEqual(r.echoGuards,rows[0].echoGuards);assert.deepEqual(r.golems,rows[0].golems);}
fs.writeFileSync(p.join(__dirname,'scene-results.json'),JSON.stringify(rows,null,2));console.log(JSON.stringify(rows.map(({stage,w,echoGuards,frames,inWorld,bound,echoUntouched,unrelated,fallback,death,minAlphaPixels})=>({stage,w,echoCount:echoGuards.length,frames,inWorld,bound,echoUntouched,unrelated,fallback,death,minAlphaPixels}))));
} finally {await br.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
