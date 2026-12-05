// KK01: KayKit Mühür Devi. Kullanım: node test_kk01.cjs <v17.html> <v19.html> <genişlik> <çıktı.json> <görsel klasörü>
const {chromium}=require('playwright');// v17 vs v19
const fs=require('fs');const {pathToFileURL}=require('url');
const [,,V17,V18,W,OUT,IMG]=process.argv;const w=+W,h={320:568,393:852,412:915}[w]||800;
const results=[];const ok=(name,c,info)=>{results.push({name,pass:!!c,info});};
async function run(file,tag){
 const b=await chromium.launch();const page=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:true,hasTouch:true});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(file).href);
 await page.locator('#km3114Start').click();for(let i=0;i<3;i++)await page.locator('#km329Next').click();
 const pre=await page.evaluate(()=>{state.missionIndex=12;state.questRewards=Array.from({length:12},(_,i)=>'mission-'+i);
  state.level=40;state.questPhase='ready';state.autoPath=false;state.autoBattle=false;
  let won={};for(let i=0;i<4;i++)won=km3101Won(KM3105_TOWER[i],won);state.bossLife=won;baseStats();state.player.hp=state.player.maxHp;
  km3106Menu('tower');const d=KM3105_TOWER[4];
  return {allowed:km3102Access(d).allowed,visual:d.visual,large:d.large,guardian:d.guardian,overflow:document.documentElement.scrollWidth>innerWidth};});
 await page.locator('#km3106Challenge').click();
 await page.waitForFunction(()=>km388Run?.def.id==='tower_5');
 const out=await page.evaluate(async()=>{
  state.paused=true;state.autoBattle=false;state.camera.shake=0;const e=state.enemies[0],def=km388Run.def;
  e.km3111Dir=0;e.facing='down';e.moving=false;e.attackAnim=0;e.hurtAnim=0;
  const stats={id:e.id,kind:e.km3111Kind,name:e.name,hp:e.maxHp,attack:e.attack,def:e.def,speed:e.speed,x:e.homeX,y:e.homeY,n:state.enemies.length};
  const has=typeof KM_CAST_ART!=='undefined'&&!!KM_CAST_ART['muhur-devi'];const r={stats,has};
  const orig=kmCastDraw;let calls=[];kmCastDraw=(...a)=>{calls.push(a[1]);return orig(...a);};
  const paint=(ent)=>{calls=[];const ok=km3111Paint(ent,'boss');return {ok,calls:calls.slice()};};
  try{
   if(has){let frames=0,minVis=1e9;const c=document.createElement('canvas');c.width=c.height=300;const g=c.getContext('2d');
    for(const [act,[n]] of Object.entries(KM_CAST_ART['muhur-devi'].a)){const im=kmCastGet('muhur-devi',act).img;await im.decode();
     for(let d=0;d<8;d++)for(let f=0;f<n;f++){g.clearRect(0,0,300,300);if(!orig(g,'muhur-devi',act,d,f,150,240,229,null))throw Error('frame '+act);
      const px=g.getImageData(0,0,300,300).data;let v=0;for(let j=3;j<px.length;j+=4)v+=px[j]>48;minVis=Math.min(minVis,v);frames++;}}
    r.frames=frames;r.minVis=minVis;}
   r.boss=paint(e);
   r.otherId=paint({...e,id:'baska'});
   km388Run.def={...def};r.copyDef=paint(e);km388Run.def=def;
   km388Run.def=KM3105_TOWER[9];r.floor10=paint({...e,km3111Kind:'individual'});km388Run.def=def;
   km388Run.def=KM3105_TOWER[2];r.floor3=paint({...e,km3111Kind:'soldier:mage'});km388Run.def=def;
   km388Run.def=KM3105_TOWER[0];r.floor1=paint({...e,km3111Kind:'soldier:minion'});km388Run.def=def;
   r.towerGiantDefs=KM3105_TOWER.filter(x=>x.large&&x.visual==='tower').map(x=>x.floor);
   if(typeof kmGiantTowerDef==='function')r.scope=KM3105_TOWER.filter(kmGiantTowerDef).map(x=>x.floor);
   const og=kmCastDraw;kmCastDraw=(...a)=>a[1]==='muhur-devi'?false:orig(...a);r.fallback=km3111Paint(e,'boss');kmCastDraw=og;
   // aksiyonlar: her biri muhur-devi ile çizilmeli
   r.actions={};for(const [k,set] of [['walk',()=>{e.moving=true}],['attack',()=>{e.attackAnim=.3}],['hit',()=>{e.hurtAnim=.2}]]){e.moving=false;e.attackAnim=0;e.hurtAnim=0;set();r.actions[k]=paint(e).calls;}
   e.moving=false;e.attackAnim=0;e.hurtAnim=0;
   const cb=km388Run.combat,oc=cb.cast,oi=cb.impact;cb.cast={left:.3,total:.6};cb.impact=0;r.actions.cast=paint(e).calls;cb.cast=oc;cb.impact=oi;
  }finally{kmCastDraw=orig;}
  draw();return r;});
 await page.waitForTimeout(400);await page.evaluate(()=>draw());
 const shot=`${IMG}/${tag}-${w}.png`;await page.screenshot({path:shot});
 // titreme: 10 sn gerçek otomatik savaş; ilk hazır 3D kareden sonra eski kod modeli hiç çizilmemeli
 const flick=await page.evaluate(async()=>{if(typeof KM_CAST_ART==='undefined'||!KM_CAST_ART['muhur-devi'])return null;const om=km3111Model,oc=kmCastDraw;let first=false,old=0,cast=0;
  km3111Model=(...a)=>{if(a[0]==='tower'&&first)old++;return om(...a)};kmCastDraw=(...a)=>{const ok=oc(...a);if(a[1]==='muhur-devi'&&ok){first=true;cast++}return ok};
  const e=state.enemies[0],hp=e.hp;state.player.maxHp=state.player.hp=1e7;const atk=state.player.attack;state.player.attack=1;state.paused=false;state.autoBattle=true;
  try{await new Promise(r=>setTimeout(r,10000));}finally{km3111Model=om;kmCastDraw=oc;state.player.attack=atk;state.paused=true;}return {old,cast}});
 // gerçek öldürme yolu
 const kill=await page.evaluate(()=>{const e=state.enemies[0],w0=km388Run.snapshot.coins;let devi=0;const orig=kmCastDraw;kmCastDraw=(...a)=>{if(a[1]==='muhur-devi'&&a[2]==='death')devi++;return orig(...a);};
  try{state.paused=false;state.player.attack=1e6;state.targetId=e.id;deal(e,6);const d=deathFX.find(x=>x.id==='km388-boss');if(d)d.t=.7;
   e.deathPreview=true;e.t=e.life*.5;draw();km3111Paint(e,'boss');}finally{kmCastDraw=orig;}
  return {status:km388Run.status,dead:!!e.dead,coins:km388Run.snapshot.coins-w0,deathDraws:devi};});
 await page.evaluate(()=>draw());const shot2=`${IMG}/${tag}-olum-${w}.png`;await page.screenshot({path:shot2});
 await b.close();return {pre,out,kill,errors,flick};
}
(async()=>{const a=await run(V17,'v17'),b=await run(V18,'v18');
 ok('Kat 5 Mühür Devi açılıyor (büyük, görsel tower)',b.pre.allowed&&b.pre.large&&b.pre.visual==='tower'&&b.pre.guardian==='Mühür Devi',b.pre);
 ok('lobide yatay taşma yok',!a.pre.overflow&&!b.pre.overflow);
 ok('V17: Mühür Devi 3D atlası yok, eski model çiziliyor',!a.out.has&&a.out.boss.ok&&a.out.boss.calls.length===0,a.out.boss);
 ok('boss istatistikleri V17 ile aynı',JSON.stringify(a.out.stats)===JSON.stringify(b.out.stats)&&b.out.stats.kind==='tower'&&b.out.stats.n===1,b.out.stats);
 ok('176 karenin hepsi dolu',b.out.frames===176&&b.out.minVis>800,{frames:b.out.frames,minVis:b.out.minVis});
 ok('V18: savaşta muhur-devi çiziliyor',b.out.boss.ok&&b.out.boss.calls.join()==='muhur-devi',b.out.boss);
 ok('yürüme/saldırı/darbe/büyü hazırlığı muhur-devi',Object.values(b.out.actions).every(c=>c.join()==='muhur-devi'),b.out.actions);
 ok('başka kimlik ve kopya tanım devi çizmiyor',b.out.otherId.calls.length===0&&b.out.copyDef.calls.length===0,{o:b.out.otherId,c:b.out.copyDef});
 ok('Kat 10 Mühür Kolosu, Kat 3 Rün Askeri, Kat 1 Kemik Nöbetçisi değişmedi',JSON.stringify([b.out.floor10,b.out.floor3,b.out.floor1])===JSON.stringify([a.out.floor10,a.out.floor3,a.out.floor1])&&b.out.floor10.calls.join()==='muhur-kolosu',{v17:[a.out.floor10,a.out.floor3,a.out.floor1],v18:[b.out.floor10,b.out.floor3,b.out.floor1]});
 ok('kapsam tam olarak 25 Mühür Devi katı',JSON.stringify(b.out.scope)===JSON.stringify(b.out.towerGiantDefs)&&b.out.scope.length===25&&b.out.scope[0]===5&&b.out.scope[24]===485,b.out.scope);
 ok('atlas yüklenemezse eski çizim devreye giriyor',b.out.fallback===true);
 ok('gerçek öldürme: zafer, tek ödül farkı V17 ile aynı, ölüm atlası çiziliyor',b.kill.status==='won'&&b.kill.dead&&b.kill.coins===a.kill.coins&&b.kill.deathDraws>=1,{v17:a.kill,v18:b.kill});
 ok('gerçek savaşta titreme yok: ilk 3D kareden sonra eski model 0 kez',b.flick&&b.flick.old===0&&b.flick.cast>100,b.flick);
 ok('sayfa hatası yok',a.errors.length===0&&b.errors.length===0,[a.errors,b.errors]);
 const pass=results.filter(r=>r.pass).length;fs.writeFileSync(OUT,JSON.stringify({width:w,pass,total:results.length,results},null,1));
 console.log(`${w}: PASS ${pass} / ${results.length}`);results.filter(r=>!r.pass).forEach(r=>console.log('FAIL',r.name,JSON.stringify(r.info).slice(0,400)));})();
