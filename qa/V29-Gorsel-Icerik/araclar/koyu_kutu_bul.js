const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const [html, seed] = process.argv.slice(2); const SCREENS=JSON.parse(fs.readFileSync(process.env.SCREENS,'utf8'));
(async()=>{const fx=JSON.parse(fs.readFileSync(seed,'utf8'));const save=typeof fx.save==='string'?fx.save:JSON.stringify(fx.save);
const br=await chromium.launch();const c=await br.newContext({viewport:{width:360,height:800},hasTouch:true,isMobile:true});
await c.addInitScript(([k,v])=>{if(!localStorage.getItem('__s')){localStorage.setItem(k,v);localStorage.setItem('__s','1')}},[fx.key,save]);
const t=await c.newPage();await t.goto('file://'+path.resolve(html));await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted",null,{timeout:90000});
await t.locator('#km3114Start').tap();await t.waitForFunction("state.mode==='game'");await t.waitForTimeout(600);
const clean=async()=>{await t.evaluate(()=>{for(let i=0;i<30;i++){const b=document.getElementById('km325RewardOk');if(b)b.click();else break}try{closeModal()}catch(e){}});await t.waitForTimeout(200)};
const agg={};
for(const [name,steps] of SCREENS){await clean();try{for(const s of steps){if(s.startsWith('#'))await t.locator(s).first().tap({timeout:3000});else await t.evaluate(s);await t.waitForTimeout(350);}}catch(e){continue}
 const r=await t.evaluate(()=>{const P=s=>{const m=s.match(/rgba?\(([^)]+)\)/);if(!m)return null;const a=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [a[0],a[1],a[2],a.length>3?a[3]:1]};
  const lum=c=>(.2126*c[0]+.7152*c[1]+.0722*c[2])/255;const out=[];const root=document.getElementById('modalBody');if(!root)return out;
  [root,...root.querySelectorAll('*')].forEach(e=>{const rc=e.getBoundingClientRect();if(rc.width*rc.height<1500)return;const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden')return;
   let col=null;const bi=cs.backgroundImage;if(bi&&bi.includes('gradient')){const cols=[...bi.matchAll(/rgba?\([^)]+\)/g)].map(m=>P(m[0])).filter(c=>c&&c[3]>.4);if(cols.length)col=[0,1,2].map(i=>cols.reduce((s,c)=>s+c[i],0)/cols.length)}
   if(!col){const b=P(cs.backgroundColor);if(b&&b[3]>.4)col=b}
   if(col&&lum(col)<.33){const tag=e.tagName.toLowerCase();const k=(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className.trim()?'.'+e.className.trim().split(/\s+/).join('.'):'')||tag;out.push(tag+k+' L='+lum(col).toFixed(2)+' '+Math.round(rc.width)+'x'+Math.round(rc.height))}});return out});
 agg[name]=r;}
for(const [k,v] of Object.entries(agg)){console.log('==',k);[...new Set(v)].slice(0,40).forEach(x=>console.log('  ',x))}
await br.close();})();
