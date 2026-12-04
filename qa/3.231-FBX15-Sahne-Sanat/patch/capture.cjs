const {chromium}=require('../../forge-f01-speed-study/local-live/full-lab/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const exe=path.resolve('forge-f01-speed-study/local-live/full-lab/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell');
(async()=>{const which=process.argv[2]||'base',w=+(process.argv[3]||393),h=w===320?568:852;
const b=await chromium.launch({executablePath:exe,args:['--no-sandbox']});const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:true,hasTouch:true});let errors=[];p.on('pageerror',e=>errors.push(String(e)));
const file=which==='base'?'km-scene/base.html':'km-scene/release/index.html';
await p.goto('file://'+path.resolve(file));await p.locator('#km3114Start').waitFor();
await p.screenshot({path:'km-scene/'+which+'-'+w+'-menu.png'});
const tabs=await p.evaluate(()=>({keys:Object.keys(names),size:[W,H],actors:Object.keys(obstacles),start:document.querySelector('#km3114Start').getBoundingClientRect().toJSON()}));
assert(tabs.start.width>=44&&tabs.start.height>=44);
const points={village:[680,558],forest:[622,540],arena:[710,418],ashpass:[660,520],mistvale:[700,500],crystalruins:[720,460],ironterrace:[720,500]};
for(const z of tabs.keys){
 if(w===320&&!['village','forest','arena'].includes(z))continue;
 await p.evaluate(({z,points})=>{
  state.mode='game';state.classId='guardian';state.gender='f';state.level=45;state.paused=true;state.missionIndex=40;state.player.hp=125;state.autoPath=false;state.autoBattle=false;state.equipment={};baseStats();closeModal();$('app').dataset.kmScreen='world';$('modal').classList.add('hidden');
  enterZone(z,...points[z]);state.paused=true;state.camera.shake=0;state.moving=false;state.walkPhase=0;state.portalCd=0;syncUI();draw();
 },{z,points});
 await p.waitForTimeout(500);await p.screenshot({path:'km-scene/'+which+'-'+w+'-'+z+'.png'});
}
if(w!==320){
 const ins=await p.evaluate(async()=>{state.bossWallet=null;state.bossLife={};state.autoBattle=false;const ok=await km388Start(KM388_DUNGEON);if(!ok)return {ok,access:km3102Access(KM388_DUNGEON)};state.paused=true;state.autoBattle=false;state.camera.shake=0;draw();return {ok,kind:km388Run.def.kind,id:km388Run.def.id,foes:state.enemies.length,health:state.enemies[0]?.hp,phase:km388Run.status};});
 assert(ins.ok,JSON.stringify(ins));assert.equal(ins.kind,'individual');assert(ins.foes>0);
 await p.waitForTimeout(200);await p.screenshot({path:'km-scene/'+which+'-'+w+'-instance.png'});await p.evaluate(()=>{state.camera.y=-15;state.camera.x=465;draw();});await p.screenshot({path:'km-scene/'+which+'-'+w+'-instance-wall.png'});
 fs.writeFileSync('km-scene/'+which+'-instance-qa.json',JSON.stringify(ins,null,2));await p.evaluate(()=>{km388Run=null;});
}
const m=await p.evaluate(()=>({obstacles:JSON.stringify(obstacles),gates:JSON.stringify(KM326_GATES),canvas:[canvas.width,canvas.height],props:typeof KM_SCENE_DECOR==='undefined'?null:Object.keys(KM_SCENE_DECOR)}));
assert.deepEqual(errors,[]);fs.writeFileSync('km-scene/'+which+'-'+w+'-qa.json',JSON.stringify({tabs,m,errors},null,2));await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
