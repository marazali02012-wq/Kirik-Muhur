// Oyunun çalışan veri tablolarını oyunun kendi sabitlerinden dışa aktarır (V29b paketi 05 §Gerçek veri).
const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const [html, seed, out] = process.argv.slice(2);
(async()=>{const fx=JSON.parse(fs.readFileSync(seed,'utf8'));const save=typeof fx.save==='string'?fx.save:JSON.stringify(fx.save);
const br=await chromium.launch();const c=await br.newContext({viewport:{width:393,height:852}});
await c.addInitScript(([k,v])=>{if(!localStorage.getItem('__s')){localStorage.setItem(k,v);localStorage.setItem('__s','1')}},[fx.key,save]);
const t=await c.newPage();const errs=[];t.on('pageerror',e=>errs.push(String(e)));
await t.goto('file://'+path.resolve(html));await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted",null,{timeout:90000});
await t.locator('#km3114Start').click();await t.waitForFunction("state.mode==='game'");await t.waitForTimeout(500);
const r=await t.evaluate(()=>{const J=x=>JSON.parse(JSON.stringify(x,(k,v)=>typeof v==='function'?undefined:v));

 // Monte Carlo: oyunun kendi km27Loot işlevi, tohumlu üreteç (mulberry32), her boss için N örnek.
 const N=10000,mc=[];for(const def of KM27_DEFS){let a=0x9E3779B9^def.level^(def.bz.charCodeAt(0)<<8);const u=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
  const c={n:N,gear:0,rar:[0,0,0,0,0,0],stars:[0,0,0,0,0,0],slot:{},mats:{},gold:0,dust:0,tier:0};
  for(let i=0;i<N;i++){const r=km27Loot(def,u);c.gold+=r.gold;c.dust+=r.dust;for(const m of r.mats)c.mats[m]=(c.mats[m]||0)+1;if(r.slot){c.gear++;c.rar[r.rarity]++;c.stars[r.stars]++;c.slot[r.slot]=(c.slot[r.slot]||0)+1;c.tier=r.tier}}
  mc.push({id:def.id,fam:def.fam,bz:def.bz,level:def.level,...c});}
 return {bosses:J(KM3102_BOSSES),rules:J(KM3101_RULES),fam:J(KM27_FAM),loot27:J(KM27_LOOT),star27:J(KM27_STAR),starmin27:J(KM27_STARMIN),
  extra27:J(KM27_EXTRA),reg27:J(KM27_REG),b2x:J(KM29_B2X),mat29:J(KM29_MAT),tier:J(KM332_TIER),slots:J(KM332_SLOTS),rar:J(KM332_RAR),
  req:J(Array.from({length:KM332_TIER.length},(_,i)=>i?km3163Req(i):null)),stars3164:J(KM3164_STARS),starNames:J(KM_GEAR_STAR_NAMES),starColors:J(KM_GEAR_STAR_COLORS),
  mc,forgeFormula:'gold=20*(l+1)*tier, toz=1+l (km335Cost)',towerGear:'km3163DailyGear: kule ≥5 kat → günde 1 parça, kademe=min(Sv, en yüksek kat Sv), yuva gün sırasıyla döner, nadirlik 3 ya da yıldızlıysa 5',gem:{types:J(KM3133_TYPES),max:KM3133_MAX},comp:J(KM337),cmax:KM334_CMAX,wings:J(KM3134_W),seal:J(KM1103),tickets:{daily:KM3103_DAILY_TICKETS,cost:KM3103_COST},
  daily:{tasks:J(KM3131_TASKS),rewards:J(KM3131_REWARDS)},lvrew:J(KM335_LVREW),bagRules:J(KM200_RULES),bagCap:KM332_CAP,depotCap:KM364_DEPOT_CAP,
  diff:J(KM3132_DIFF),offline:J(KM121),fly:J(KM1010),stones:J(KM3146_STONES),nodes:J(KM3149_NODES),spirit:J(KM3151_ITEMS),ranks:J(KM3135_RANKS)}});
r.pageErrors=errs;fs.writeFileSync(out,JSON.stringify(r,null,1));console.log('boss',r.bosses.length,'kademe',r.tier.length-1,'hata',errs.length);await br.close()})();
