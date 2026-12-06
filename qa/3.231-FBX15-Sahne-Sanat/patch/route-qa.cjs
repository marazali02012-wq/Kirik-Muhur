const {chromium}=require('../../forge-f01-speed-study/local-live/full-lab/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const exe=path.resolve('forge-f01-speed-study/local-live/full-lab/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell');
(async()=>{const b=await chromium.launch({executablePath:exe,args:['--no-sandbox']});let x=[];
for (const [kind,f] of [['base','km-scene/base.html'],['new','km-scene/release/index.html']]){
const p=await b.newPage({viewport:{width:393,height:852},hasTouch:true,isMobile:true});await p.goto('file://'+path.resolve(f));await p.locator('#km3114Start').waitFor();
const t=await p.evaluate(()=>{
 state.zone='forest';
 const route=KM383_BRIDGES.map(([a,b])=>{const y=Math.round((a+b)/2);return {y,blockedMid:blocked('forest',622,y),route:findPath({x:505,y},{x:730,y})}});
 state.zone='arena';const blockedLamp=[[610,218],[813,218]].every(([x,y])=>blocked('arena',x,y));
 return {route,blockedLamp,blockedWater:blocked('forest',622,385)};
});
assert(t.route.every(t=>t.route.length&&!t.blockedMid));assert(t.blockedLamp&&t.blockedWater);x.push(t);await p.close();
}
assert.deepEqual(x[0],x[1]);fs.writeFileSync('km-scene/patch/route-qa.json',JSON.stringify(x[1],null,2));console.log('Two real forest routes identical, water and old lamp collision unchanged');await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
