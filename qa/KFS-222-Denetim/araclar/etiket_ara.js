// Oyuncunun gördüğü HER merkez ekranında (kategori × sekme + açılış yolu + plan listeleri) bir başlığın yanındaki durum metnini arar.
const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const [html, seed, ...ara] = process.argv.slice(2);
(async()=>{const fx=JSON.parse(fs.readFileSync(seed,'utf8'));const save=typeof fx.save==='string'?fx.save:JSON.stringify(fx.save);
const br=await chromium.launch();const c=await br.newContext({viewport:{width:360,height:800}});
await c.addInitScript(([k,v])=>{if(!localStorage.getItem('__s')){localStorage.setItem(k,v);localStorage.setItem('__s','1')}},[fx.key,save]);
const t=await c.newPage();await t.goto('file://'+path.resolve(html));await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted",null,{timeout:90000});
await t.locator('#km3114Start').click();await t.waitForFunction("state.mode==='game'");await t.waitForTimeout(500);
await t.evaluate(()=>{for(let i=0;i<30;i++){const b=document.getElementById('km325RewardOk');if(b)b.click();else break}});
const views=await t.evaluate(()=>{const v=[];for(const k of Object.keys(KM3124_GROUPS))KM3124_GROUPS[k].tabs.forEach((_,i)=>v.push(['cat',k,i]));v.push(['fn','km3145UI']);v.push(['fn','km3128Plan']);return v});
const hits=[];
for(const v of views){const txt=await t.evaluate(v=>{try{closeModal()}catch(e){}try{if(v[0]==='cat')km3124Category(v[1],v[2]);else if(typeof window[v[1]]==='function')window[v[1]]();else return null}catch(e){return 'ERR '+e}
  const b=document.getElementById('modalBody');if(!b||b.closest('.hidden'))return null;return [...b.querySelectorAll('button,[data-km3124-id],[data-km3128plan],li,div')].filter(x=>x.children.length<8).map(x=>x.innerText.replace(/\s+/g,' ').trim()).filter(Boolean)},v);
  if(!txt||typeof txt==='string')continue;for(const a of ara){for(const x of txt)if(x.includes(a)&&x.length<160)hits.push(v.join('/')+' :: '+x)}}
console.log([...new Set(hits)].join('\n')||'(bulunamadı)');await br.close()})();
