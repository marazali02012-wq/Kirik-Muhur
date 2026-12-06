// Oyunun kendi giriş listesi (km3124Entries) ve her girişin oyunun kendi durum işleviyle durumu.
const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const [html, seed, out] = process.argv.slice(2);
(async()=>{const fx=JSON.parse(fs.readFileSync(seed,'utf8'));const save=typeof fx.save==='string'?fx.save:JSON.stringify(fx.save);
const br=await chromium.launch();const c=await br.newContext({viewport:{width:393,height:852}});
await c.addInitScript(([k,v])=>{if(!localStorage.getItem('__s')){localStorage.setItem(k,v);localStorage.setItem('__s','1')}},[fx.key,save]);
const t=await c.newPage();await t.goto('file://'+path.resolve(html));await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted",null,{timeout:90000});
await t.locator('#km3114Start').click();await t.waitForFunction("state.mode==='game'");await t.waitForTimeout(500);
const r=await t.evaluate(()=>{const seen=new Set();return km3124Entries().filter(e=>{const id=e.id||e[2];if(seen.has(id))return false;seen.add(id);return true}).map(e=>{const o=Array.isArray(e)?{tab:e[0],group:e[1],id:e[2],title:e[3],detail:e[4]}:e;
  return {id:o.id,title:o.title,group:o.group||'',tab:o.tab||'',mode:o.mode||null,open:!!o.open,status:km3126Status(o),detail:o.detail||''}})});
fs.writeFileSync(out,JSON.stringify(r,null,1));
const by={};for(const e of r)(by[e.status]=by[e.status]||[]).push(e.id+(e.mode?'('+e.mode+')':''));
for(const [k,v] of Object.entries(by))console.log(k,v.length,':',v.join(', '));
await br.close()})();
