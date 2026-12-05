const L=require('./lib.js');
(async()=>{
 const {b,p}=await L.start(360,800);
 await p.evaluate(()=>{window.__f=0;window.__ft=[];let l=performance.now();const f=n=>{window.__f++;window.__ft.push(n-l);if(window.__ft.length>4000)window.__ft.shift();l=n;requestAnimationFrame(f)};requestAnimationFrame(f)});
 const cdp=await p.context().newCDPSession(p);
 const samples=[];
 for(let i=0;i<12;i++){
  for(const bt of await p.$$('button:visible')){const t=await bt.textContent();if(/DEVAM/.test(t)){try{await bt.click({timeout:300})}catch(e){}}}
  await p.waitForTimeout(5000);
  await cdp.send('HeapProfiler.collectGarbage');
  const m=await cdp.send('Runtime.getHeapUsage');
  const s=await p.evaluate(()=>{const ft=window.__ft.slice(-250).sort((a,b)=>a-b);return {frames:window.__f,p50:ft[Math.floor(ft.length/2)]?.toFixed(1),p95:ft[Math.floor(ft.length*.95)]?.toFixed(1),max:ft[ft.length-1]?.toFixed(1),part:state.particles.length,drops:state.drops.length,en:state.enemies.length,dom:document.getElementsByTagName('*').length,lvl:state.level,kills:state.kills,q:state.quest+':'+state.questPhase}});
  samples.push({t:(i+1)*5,heapMB:(m.usedSize/1048576).toFixed(1),...s});
  console.log(JSON.stringify(samples[samples.length-1]));
 }
 console.log('errs',p.errs);
 await b.close();
})();
