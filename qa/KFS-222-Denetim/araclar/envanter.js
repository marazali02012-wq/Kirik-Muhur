// Oyun içi gerçek menü envanteri: ana düğmeler, alt sekmeler ve her ekrandaki görünür metin; state anahtarları.
const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const [html, seed, out] = process.argv.slice(2);
(async()=>{const fx=JSON.parse(fs.readFileSync(seed,'utf8'));const save=typeof fx.save==='string'?fx.save:JSON.stringify(fx.save);
const br=await chromium.launch();const c=await br.newContext({viewport:{width:393,height:852},hasTouch:true,isMobile:true});
await c.addInitScript(([k,v])=>{if(!localStorage.getItem('__s')){localStorage.setItem(k,v);localStorage.setItem('__s','1')}},[fx.key,save]);
const t=await c.newPage();const errs=[];t.on('pageerror',e=>errs.push(String(e)));
await t.goto('file://'+path.resolve(html));await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted",null,{timeout:90000});
await t.locator('#km3114Start').tap();await t.waitForFunction("state.mode==='game'");await t.waitForTimeout(800);
const clean=async()=>{await t.evaluate(()=>{for(let i=0;i<30;i++){const b=document.getElementById('km325RewardOk');if(b)b.click();else break}try{closeModal()}catch(e){}});await t.waitForTimeout(150)};
const res={hudButtons:[],screens:{},stateKeys:null,player:null};
res.hudButtons=await t.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();return r.width>4&&r.height>4&&!b.closest('#modal')}).map(b=>({id:b.id,txt:(b.innerText||b.title||b.getAttribute('aria-label')||'').trim().replace(/\s+/g,' ').slice(0,40)})));
const snap=()=>t.evaluate(()=>{const b=document.getElementById('modalBody');if(!b||b.closest('.hidden'))return null;return {cls:b.className,text:b.innerText.replace(/\s+/g,' ').slice(0,4000),buttons:[...b.querySelectorAll('button')].map(x=>x.innerText.trim().replace(/\s+/g,' ').slice(0,40)).filter(Boolean)}});
for(const h of res.hudButtons){if(!h.id)continue;await clean();
 try{await t.evaluate(id=>document.getElementById(id).click(),h.id);await t.waitForTimeout(400)}catch(e){continue}
 const s=await snap();if(!s)continue;res.screens[h.id]={main:s,subs:{}};
 const tabs=[...new Set(s.buttons)].filter(x=>x.length<24).slice(0,40);
 for(const tb of tabs){await clean();await t.evaluate(id=>document.getElementById(id).click(),h.id);await t.waitForTimeout(300);
  const ok=await t.evaluate(tb=>{const b=[...document.querySelectorAll('#modalBody button')].find(x=>x.innerText.trim().replace(/\s+/g,' ').slice(0,40)===tb);if(!b||b.disabled)return false;b.click();return true},tb);
  if(!ok)continue;await t.waitForTimeout(300);const s2=await snap();if(s2&&s2.text!==s.text)res.screens[h.id].subs[tb]=s2;}
}
await clean();
res.stateKeys=await t.evaluate(()=>{const o={};for(const k of Object.keys(state)){const v=state[k];o[k]=Array.isArray(v)?'array'+v.length:(v&&typeof v==='object')?'{'+Object.keys(v).slice(0,40).join(',')+'}':typeof v}return o});
res.player=await t.evaluate(()=>{const p=state.player||{};const o={};for(const k of Object.keys(p)){const v=p[k];o[k]=Array.isArray(v)?'array'+v.length:(v&&typeof v==='object')?'{'+Object.keys(v).slice(0,60).join(',')+'}':String(v).slice(0,30)}return o});
res.errors=errs;fs.writeFileSync(out,JSON.stringify(res,null,1));console.log('ekran',Object.keys(res.screens).length,'alt',Object.values(res.screens).reduce((a,s)=>a+Object.keys(s.subs).length,0),'hata',errs.length);await br.close();})();
