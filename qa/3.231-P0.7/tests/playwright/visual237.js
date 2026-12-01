const L=require('./lib.js');
const sizes=[[320,568],[360,800],[393,852],[412,915]];
(async()=>{
 for(const tag of ['base','new']){
  const file=tag==='base'?'/home/claude/src/full/index.html':'/home/claude/build/index.html';
  for(const [w,h] of sizes){
   const {b,p}=await L.start(w,h,{file,dsf:1});
   await p.evaluate(()=>{state.paused=true;state.level=20;baseStats();state.gearSeq=Math.max(state.gearSeq,10);const id=km332Make('weapon',3,4,2);state.inv.push(id);window.__id=id});
   await p.click('#bagBtn');await p.waitForTimeout(600);
   const t=await p.evaluate(()=>{km364Detail(window.__id,'bag',document.getElementById('modalBody'));const c=document.querySelector('.km3128compare');const sh=document.querySelector('.km364detail');const r=sh.getBoundingClientRect();return {cmp:c?c.innerText.replace(/\n/g,' / '):null,sw:document.documentElement.scrollWidth,vw:innerWidth,box:[Math.round(r.left),Math.round(r.right),Math.round(r.top),Math.round(r.bottom)],vh:innerHeight}});
   await p.waitForTimeout(300);
   await p.screenshot({path:`shots/v237_${tag}_${w}.png`});
   console.log(tag,w,JSON.stringify(t),'errs',p.errs.length);
   await b.close();
  }
 }
})();
