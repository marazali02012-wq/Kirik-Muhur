// Kontrast denetimi: açık modal içindeki her görünür metin öğesi için yazı rengi / etkin zemin kontrastı (WCAG).
const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const [html, seed, out, W] = process.argv.slice(2); fs.mkdirSync(out,{recursive:true});
const SCREENS=JSON.parse(fs.readFileSync(process.env.SCREENS,'utf8'));
(async()=>{const fx=JSON.parse(fs.readFileSync(seed,'utf8'));const save=typeof fx.save==='string'?fx.save:JSON.stringify(fx.save);
const br=await chromium.launch();const width=+(W||360);const c=await br.newContext({viewport:{width,height:{320:568,360:800,393:852,412:915}[width]},hasTouch:true,isMobile:true});
await c.addInitScript(([k,v])=>{if(!localStorage.getItem('__s')){localStorage.setItem(k,v);localStorage.setItem('__s','1')}},[fx.key,save]);
const t=await c.newPage();const errs=[];t.on('pageerror',e=>errs.push(String(e)));
await t.goto('file://'+path.resolve(html));await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted",null,{timeout:90000});
await t.locator('#km3114Start').tap();await t.waitForFunction("state.mode==='game'");await t.waitForTimeout(600);
const clean=async()=>{await t.evaluate(()=>{for(let i=0;i<30;i++){const b=document.getElementById('km325RewardOk');if(b)b.click();else break}try{closeModal()}catch(e){}});await t.waitForTimeout(200)};
const report={};let total=0;
for(const [name,steps] of SCREENS){await clean();
 try{for(const s of steps){if(s.startsWith('#'))await t.locator(s).first().tap({timeout:3000});else await t.evaluate(s);await t.waitForTimeout(350);}}catch(e){report[name]={error:String(e).slice(0,160)};continue}
 await t.screenshot({path:`${out}/${name}-${width}.jpg`,quality:70,type:'jpeg'});
 const bad=await t.evaluate(()=>{
  const P=s=>{const m=s.match(/rgba?\(([^)]+)\)/);if(!m)return null;const a=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [a[0],a[1],a[2],a.length>3?a[3]:1]};
  const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
  const CR=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
  const mixc=(top,bot)=>[0,1,2].map(i=>top[i]*top[3]+bot[i]*(1-top[3]));
  function bgOf(el){const layers=[];window.__prov=null;for(let e=el;e;e=e.parentElement){const cs=getComputedStyle(e);const bi=cs.backgroundImage;
     if(bi&&bi!=='none'&&bi.includes('gradient')){const cols=[...bi.matchAll(/rgba?\([^)]+\)/g)].map(m=>P(m[0])).filter(c=>c&&c[3]>.5);if(cols.length){window.__prov=window.__prov||e;const avg=[0,1,2].map(i=>cols.reduce((s,c)=>s+c[i],0)/cols.length);layers.push([...avg,1]);break}}
     const b=P(cs.backgroundColor);if(b&&b[3]>0){if(b[3]>.5)window.__prov=window.__prov||e;layers.push(b);if(b[3]>=.98)break}}
    let col=[255,255,255];if(!layers.length||layers[layers.length-1][3]<.98)col=[30,30,30];for(let i=layers.length-1;i>=0;i--)col=mixc(layers[i],col);return col}
  const root=document.getElementById('modalBody');const res=[];if(!root||root.closest('.hidden'))return [{nomodal:1}];
  const vis=e=>{const r=e.getBoundingClientRect();if(r.width<2||r.height<2)return false;const cs=getComputedStyle(e);return cs.visibility!=='hidden'&&cs.display!=='none'&&+cs.opacity>.2&&r.bottom>0&&r.top<innerHeight};
  root.querySelectorAll('*').forEach(e=>{const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>0);if(!own||!vis(e))return;
   const cs=getComputedStyle(e);const fg=P(cs.color);if(!fg||fg[3]<.05)return;const bg=bgOf(e);const prov=window.__prov;const fgm=mixc(fg,bg);const r=CR(fgm,bg);
   const big=parseFloat(cs.fontSize)>=18||(parseFloat(cs.fontSize)>=14&&+cs.fontWeight>=700);const need=big?3:4.5;
   if(r<need){const id=e.id?'#'+e.id:'';const cl=(typeof e.className==='string'&&e.className)?'.'+e.className.trim().split(/\s+/).join('.'):'';
    const par=e.parentElement;const pp=par?(par.id?'#'+par.id:'')+(typeof par.className==='string'&&par.className?'.'+par.className.trim().split(/\s+/)[0]:''):'';
    const pv=prov?(prov.tagName.toLowerCase()+(prov.id?'#'+prov.id:'')+(typeof prov.className==='string'&&prov.className.trim()?'.'+prov.className.trim().split(/\s+/).join('.'):'')):'';res.push({prov:pv,sel:pp+' > '+e.tagName.toLowerCase()+id+cl,txt:e.textContent.trim().slice(0,28),cr:+r.toFixed(2),need,fg:cs.color,bg:'rgb('+bg.map(Math.round).join(',')+')'});}});
  return res});
 const cls=await t.evaluate(()=>{const m=document.getElementById('modal'),b=document.getElementById('modalBody');return (m?m.className:'')+' | '+(b?b.className:'')});report[name]=bad;(report.__cls=report.__cls||{})[name]=cls;total+=bad.filter(x=>!x.nomodal).length;}
fs.writeFileSync(`${out}/kontrast-${width}.json`,JSON.stringify({total,errors:errs,report},null,1));
console.log('width',width,'toplam düşük kontrast',total,'pageerrors',errs.length);
for(const [k,v] of Object.entries(report))if(k!=='__cls')console.log(k,Array.isArray(v)?v.length:v.error);
await br.close();})();
