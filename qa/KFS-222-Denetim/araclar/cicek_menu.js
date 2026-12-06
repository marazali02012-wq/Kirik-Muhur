const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const [html, seed] = process.argv.slice(2);
(async()=>{const fx=JSON.parse(fs.readFileSync(seed,'utf8'));const save=typeof fx.save==='string'?fx.save:JSON.stringify(fx.save);
const br=await chromium.launch();const c=await br.newContext({viewport:{width:393,height:852},hasTouch:true,isMobile:true});
await c.addInitScript(([k,v])=>{if(!localStorage.getItem('__s')){localStorage.setItem(k,v);localStorage.setItem('__s','1')}},[fx.key,save]);
const t=await c.newPage();await t.goto('file://'+path.resolve(html));await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted",null,{timeout:90000});
await t.locator('#km3114Start').tap();await t.waitForFunction("state.mode==='game'");await t.waitForTimeout(800);
await t.evaluate(()=>{for(let i=0;i<30;i++){const b=document.getElementById('km325RewardOk');if(b)b.click();else break}});
const grab=()=>t.evaluate(()=>{const b=document.getElementById('modalBody');if(!b||b.closest('.hidden'))return '(modal yok)';
  return b.innerText.replace(/\s+/g,' ').slice(0,2500)+' || BTN: '+[...b.querySelectorAll('button')].map(x=>x.innerText.trim().replace(/\s+/g,' ').slice(0,30)).join(' ; ')});
const ensureFlower=()=>t.evaluate(()=>{const q=document.getElementById('quickBtn');if(!q||!q.offsetParent)document.getElementById('flowerMenu').click()});
for(const id of ['km365ForgeBtn','quickBtn','km3122GrowthBtn']){
  await t.evaluate(()=>{try{closeModal()}catch(e){}});await ensureFlower();await t.waitForTimeout(300);
  await t.evaluate(id=>document.getElementById(id).click(),id);await t.waitForTimeout(600);console.log('\n##',id,await grab());}
await t.evaluate(()=>{try{closeModal()}catch(e){}});await ensureFlower();await t.waitForTimeout(300);
await t.evaluate(()=>{const b=[...document.querySelectorAll('button')].find(x=>/OYUN GÜNLÜĞÜ/.test(x.innerText));if(b)b.click()});await t.waitForTimeout(600);
console.log('\n## gunluk',await grab());
await br.close()})();
