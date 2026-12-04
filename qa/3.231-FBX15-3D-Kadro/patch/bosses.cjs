const {chromium}=require('../../forge-f01-speed-study/local-live/full-lab/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const exe=path.resolve('forge-f01-speed-study/local-live/full-lab/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell');
(async()=>{const b=await chromium.launch({executablePath:exe,args:['--no-sandbox']});const proof=[];
for(const kind of ['individual','elite','world']){
const p=await b.newPage({viewport:{width:393,height:852},isMobile:true,hasTouch:true});let error=[];p.on('pageerror',e=>error.push(String(e)));
await p.goto('file://'+path.resolve('km-cast/release/index.html'));await p.locator('#km3114Start').waitFor();
const q=await p.evaluate(async(kind)=>{
 state.mode='game';state.classId='guardian';state.gender='f';state.level=45;state.paused=true;state.missionIndex=40;state.questRewards=Array.from({length:40},(_,i)=>'mission-'+i);state.player.hp=125;state.autoPath=false;state.autoBattle=false;state.equipment={};baseStats();$('app').dataset.kmScreen='world';closeModal();enterZone('village',790,590);state.bossWallet=null;state.bossLife={};
 const def={individual:KM388_DUNGEON,elite:KM3102_ELITE,world:KM3104_WORLD}[kind], m=kmCastBossName(kind);
 await kmCastGet(m,'idle').img.decode();
 km3106Menu('boss',kind);
 if($('km3106Portrait').dataset.castModel!==m)throw Error('wrong menu portrait '+kind);
 km325RewardOpen=false;km325RewardQueue.length=0;const ok=await km388Start(def);if(!ok)return {ok,allowed:km3102Access(def).allowed,kind,toast:$('toast').textContent,mode:state.mode,hp:state.player.hp,blockedEntry:blocked(def.zone,...def.entry),blockedBoss:blocked(def.zone,...def.boss)};state.paused=true;state.autoBattle=false;state.camera.shake=0;draw();
 return {ok,model:m,hp:state.enemies[0]?.hp,kind,actor:state.enemies[0]?.km3111Kind};
 },kind);
 assert(q.ok&&q.kind===q.actor,JSON.stringify(q));await p.waitForTimeout(100);await p.evaluate(()=>draw());
 await p.screenshot({path:'km-cast/boss-'+kind+'.png'});assert.deepEqual(error,[]);proof.push(q);await p.close();
}
fs.writeFileSync('km-cast/patch/boss-qa.json',JSON.stringify(proof,null,2));console.log(proof);await b.close();})().catch(e=>{console.error(e);process.exit(1)});
