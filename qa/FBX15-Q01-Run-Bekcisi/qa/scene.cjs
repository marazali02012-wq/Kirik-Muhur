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
  const atlas='run-bekcisi',ids=['terraceRune0','terraceRune1','terraceRune2'], x=608,y=768;
  state.mode='game';state.classId='guardian';state.gender='f';state.level=18;state.paused=true;state.missionIndex=39;const early=enemiesFor('ironterrace').filter(e=>e.type==='terraceRune').length;state.missionIndex=40;const unlocked=enemiesFor('ironterrace').filter(e=>e.type==='terraceRune').length;if(early!==0||unlocked!==3)throw Error('unlock drift');state.questPhase='hunt';state.missionKills=0;state.questRewards=Array.from({length:40},(_,i)=>'mission-'+i);state.equipment={};baseStats();state.player.hp=125;state.autoPath=false;state.autoBattle=false;
  $('app').dataset.kmScreen='world';closeModal();enterZone('ironterrace',x,y);state.paused=true;state.autoBattle=false;state.camera.shake=0;$('modal').classList.add('hidden');
  await Promise.all(Object.keys(KM355_ATLAS.mage).map(k=>km355Load('mage')[k].decode()));
  const terraceBlades=state.enemies.filter(e=>e.type==='terraceBlade').map(e=>({id:e.id,hp:e.hp,x:e.x,y:e.y,attack:e.attack,def:e.def,speed:e.speed}));
  if(terraceBlades.length!==4)throw Error('Unexpected blade IDs '+JSON.stringify(terraceBlades));
  const runes=state.enemies.filter(e=>e.type==='terraceRune').map(e=>({id:e.id,x:e.x,y:e.y,hp:e.hp,attack:e.attack,def:e.def,speed:e.speed}));if(runes.length!==3||!ids.every(id=>runes.some(e=>e.id===id)))throw Error('missing terrace runes');
  const art=KM_CAST_ART[atlas],images=new Set();let frames=0,inWorld=0,bound=0,bladeUntouched=0,unrelated=0,fallback=0,death=0,cornerSamples=1e9;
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
   await kmCastGet('demir-nobetcisi','idle').img.decode();
   const drawImage=ctx.drawImage,original=kmCastDraw;let group='world';const old=km355Load('mage').idle;
   ctx.drawImage=function(img,...args){
    if(images.has(img)){
      if(group==='world')inWorld++;if(group==='bound')bound++;if(group==='unrelated')unrelated++;if(group==='death')death++;
    }
    if(img===old&&group==='fallback')fallback++;
    return drawImage.call(this,img,...args);
   };
   try{
    draw();group='bound';
    for(const e of state.enemies.filter(e=>e.type==='terraceRune'))sprite(e,e.type);
    const e=state.enemies.find(e=>e.id==='terraceRune0');
    group='unrelated';const blade=state.enemies.find(e=>e.id==='terraceBlade0');
    const watch=kmCastDraw;kmCastDraw=(...a)=>{if(a[1]==='demir-nobetcisi')bladeUntouched++;return watch(...a);};
    try{sprite(blade,blade.type);}finally{kmCastDraw=watch;}sprite({...e,id:'challengeRune'},e.type);
    state.zone='forest';try{sprite(e,e.type);}finally{state.zone='ironterrace';}
    group='death';sprite({...e,deathPreview:true,t:.33,life:.74},e.type);
    group='fallback';kmCastDraw=(...args)=>args[1]===atlas?false:original(...args);sprite(e,e.type);
   }finally{ctx.drawImage=drawImage;kmCastDraw=original;}
  }
  draw();
  return {zone:state.zone,terraceBlades,runes,early,unlocked,frames,inWorld,bound,bladeUntouched,unrelated,fallback,death,minAlphaPixels:art?cornerSamples:null,scroll:document.documentElement.scrollWidth};
 });
 assert.equal(out.zone,'ironterrace');assert(out.scroll<=w);assert.deepEqual(errors,[]);
 if(stage==='release'){assert.equal(out.frames,144);assert(out.inWorld>=1);assert.equal(out.bound,3);assert.equal(out.bladeUntouched,1);assert.equal(out.unrelated,0);assert.equal(out.death,1);assert(out.fallback>0);}
 await page.screenshot({path:p.join(__dirname,`rune-${stage}-${w}.jpg`),quality:92});
 rows.push({stage,w,...out,errors});await page.close();
}
for(const r of rows){assert.deepEqual(r.terraceBlades,rows[0].terraceBlades);assert.deepEqual(r.runes,rows[0].runes);}
fs.writeFileSync(p.join(__dirname,'scene-results.json'),JSON.stringify(rows,null,2));console.log(JSON.stringify(rows.map(({stage,w,terraceBlades,frames,inWorld,bound,bladeUntouched,unrelated,fallback,death,minAlphaPixels})=>({stage,w,bladeCount:terraceBlades.length,frames,inWorld,bound,bladeUntouched,unrelated,fallback,death,minAlphaPixels}))));
} finally {await br.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
