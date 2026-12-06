const {chromium}=require('../../forge-f01-speed-study/local-live/full-lab/node_modules/playwright');
const fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
const exe=path.resolve('forge-f01-speed-study/local-live/full-lab/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell');
const files={new:path.resolve('km-integrate/release/index.html'),old:'/tmp/km-fbx15.html'};
const levels=[[3,1],[4,2],[5,3],[12,4],[20,5],[10,3]];
const widths=[[320,568],[360,800],[393,852],[412,915]];
async function fixture(p,klass='guardian',gender='f'){
 return p.evaluate(({klass,gender,levels})=>{
  state.mode='game';state.paused=true;state.classId=klass;state.gender=gender;state.level=200;state.player.hp=100;state.equipment={};state.inv=[];km364Page='bag';km364Filter='gear';km325SaveBlocked=false;
  const ids=levels.map(([tier,n])=>km332Make('armor',tier,5,n));
  for(const k of KM332_SLOT_ORDER.filter(k=>k!=='armor')) ids.push(km332Make(k,5,5,3));
  state.inv=ids.slice();baseStats();
  $('app').dataset.kmScreen='world';openModal('inventory');
  return {ids,fixture:ids.map(id=>[id,itemdefs[id].tier,itemdefs[id].stars]),stateKeys:Object.keys(state.equipment)};
 },{klass,gender,levels});
}
(async()=>{const b=await chromium.launch({executablePath:exe,args:['--no-sandbox']});let runs=[];for(const [which,dims] of [['old',[[393,852]]],['new',widths]])for(const [width,height] of dims){
 const p=await b.newPage({viewport:{width,height},isMobile:true,hasTouch:true});let errors=[];p.on('pageerror',e=>errors.push(String(e)));
 await p.goto('file://'+files[which]);const q=await fixture(p);
 assert.equal(q.ids.length,15);
 const first=p.locator('.km364cell.full[data-source=bag]').first();await first.waitFor();
 const colors=await p.locator('.km364cell.full').evaluateAll(async cs=>{
  await Promise.all(cs.flatMap(c=>[...c.querySelectorAll('img')].map(i=>i.decode())));
  return cs.slice(0,6).map(c=>({star:c.getAttribute('data-km-s'),look:c.querySelector('img')?.dataset.gearLook??null,css:getComputedStyle(c).backgroundImage,width:c.offsetWidth}));
 });
 if(which==='new'){
  assert.deepEqual(colors.map(d=>d.star),['1','2','3','4','5','3']);
  assert(colors.filter((_,i)=>[0,1,2,5].includes(i)).every(d=>d.look==='kadin'));
  assert(colors[4].css.includes('rgb(255, 101, 128)'),JSON.stringify(colors));
  assert.equal(colors[2].css,colors[5].css);
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(await p.evaluate(()=>[1,2,3,4,5].map(i=>kmGearStar(i).name)),['Beyaz','Turuncu','Kırmızı','Yeşil','Çok renkli']);
  assert.equal(await p.evaluate(()=>km3164Star({tier:1,rarity:5,stars:3})),0); // existing valid-star rule unchanged
  const set=await p.locator('.km364cell.full').evaluateAll(cs=>cs.map(c=>c.querySelector('img')?.dataset.gearLook));
  assert(set.slice(6).every(s=>s==='kadin'));
 }
 if(width===393)await p.screenshot({path:'km-integrate/'+which+'-bag.png'});
 const third=p.locator('[data-grid=bag] .km364cell.full').nth(2);
 const before=await p.evaluate(()=>({attack:state.player.attack,def:state.player.def,inv:state.inv.slice(),preview:document.querySelector('#km364Hero').toDataURL()}));
 await third.click();
 const detail=p.locator('[role=dialog][aria-label="Eşya detayı"]');await detail.waitFor();
 if(which==='new'){assert.equal(await detail.locator('.iconbox').getAttribute('data-km-s'),'3');assert((await detail.innerText()).includes('Kırmızı'));if(width===393)await p.screenshot({path:'km-integrate/new-detail.png'});}
 const act=detail.getByRole('button',{name:'Kuşan',exact:true});assert(await act.isEnabled());
 await act.click();
 assert.equal(await p.evaluate(()=>state.equipment.armor),q.ids[2]);
 const equipped=p.locator('[data-km364slot=armor]');
 if(which==='new'){assert.equal(await equipped.getAttribute('data-km-s'),'3');assert.equal(await equipped.locator('img').getAttribute('data-gear-look'),'kadin');}
 const actual=await p.evaluate(()=>({def:state.player.def,atk:state.player.attack,inv:state.inv.slice()}));
 assert(actual.def>before.def);assert.deepEqual(actual.inv,before.inv);
 await p.waitForFunction(()=>typeof km378Ready==='function'&&(km378Ready('idle','plain')||km378Ready('idle','helm')),{},{timeout:12000});
 const after=await p.evaluate(()=>{km364Hero();return {preview:document.querySelector('#km364Hero').toDataURL(),overlay:km378Active()}});
 assert(after.overlay);assert.notEqual(after.preview,before.preview);
 if(width===393)await p.screenshot({path:'km-integrate/'+which+'-worn.png'});
 await equipped.click();await detail.getByRole('button',{name:'Çıkar',exact:true}).click();
 assert(!await p.evaluate(()=>state.equipment.armor));
 assert.equal(await p.evaluate(()=>state.player.def),before.def);
 if(which==='new'&&width===393) {
  for(const k of ['scout','weaver']){
   await fixture(p,k,'f');
   const weapon=p.locator('[data-grid=bag] .km364cell.full').nth(6);
   assert.equal(await weapon.locator('img').getAttribute('data-gear-look'),'kadin');
   await weapon.click();await detail.getByRole('button',{name:'Kuşan',exact:true}).click();
   assert(await p.evaluate(()=>!!state.equipment.weapon));
  }
  await fixture(p,'guardian','m');
  assert.equal(await p.locator('[data-grid=bag] .km364cell.full').first().locator('img').getAttribute('data-gear-look'),'sade');
 }
 assert.deepEqual(errors,[]);
 runs.push({which,width,height,colors,beforeDef:before.def,equipDef:actual.def,afterUnequipDef:await p.evaluate(()=>state.player.def),femaleGuardianEquip:true,unchangedInventory:true,existingWornLayer:true,errors});await p.close();
}await b.close();fs.writeFileSync('km-integrate/work/ui-qa.json',JSON.stringify(runs,null,2));console.log('UI cases passed:',runs.length)})().catch(e=>{console.error(e);process.exit(1)});
