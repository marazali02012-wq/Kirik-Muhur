const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const [html, seed, w, shot] = process.argv.slice(2);
(async()=>{const fx=JSON.parse(fs.readFileSync(seed,'utf8'));const save=typeof fx.save==='string'?fx.save:JSON.stringify(fx.save);
const br=await chromium.launch();const c=await br.newContext({viewport:{width:+w,height:+w===320?568:915},hasTouch:true,isMobile:true});
await c.addInitScript(([k,v])=>{if(!localStorage.getItem('__s')){localStorage.setItem(k,v);localStorage.setItem('__s','1')}},[fx.key,save]);
const t=await c.newPage();await t.goto('file://'+path.resolve(html));await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted",null,{timeout:90000});
await t.locator('#km3114Start').tap();await t.waitForFunction("state.mode==='game'");await t.waitForTimeout(500);
await t.evaluate(()=>{for(let i=0;i<20;i++){if(typeof km325RewardOpen!=='undefined'&&km325RewardOpen&&$('km325RewardOk'))$('km325RewardOk').click()}closeModal()});
await t.evaluate(`km27Menu("${process.env.TAB||"2"}")`);await t.waitForTimeout(300);
const info=await t.evaluate(()=>{const out=[];let e=$('modalBody');const pt=document.elementFromPoint(innerWidth/2,200);
for(const el of [$('modal'),e]){const cs=getComputedStyle(el),b=getComputedStyle(el,'::before'),a=getComputedStyle(el,'::after');out.push({id:el.id,cls:el.className,bg:cs.backgroundImage.slice(0,80),bgc:cs.backgroundColor,before:b.content+' '+b.backgroundImage.slice(0,60),after:a.content+' '+a.backgroundImage.slice(0,60),has:el.matches('#modalBody.km3106body:has(.km27tabs)')})}
out.push({hit:pt.tagName+'#'+pt.id+'.'+pt.className,parentChain:[...(function*(x){while(x){yield x.tagName+'#'+x.id+'.'+(x.className||'');x=x.parentElement}})(pt)].slice(0,5)});return out});
console.log(JSON.stringify(info,null,1));if(shot)await t.screenshot({path:shot,quality:70,type:'jpeg'});await br.close();})();
