const {chromium}=require('playwright');
const fs=require('fs');
(async()=>{
 const dir='/tmp/claude-0/-home-claude/a4945f3f-6242-5e4f-8f31-64002b202881/scratchpad/prof1'; fs.rmSync(dir,{recursive:true,force:true});
 const ctx=await chromium.launchPersistentContext(dir,{viewport:{width:360,height:800},hasTouch:true,isMobile:true});
 const p=ctx.pages()[0]||await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('dialog',d=>{console.log('DLG',d.message());d.accept()});
 const url='file:///home/claude/src/full/index.html';
 await p.goto(url); await p.waitForTimeout(2000);
 await p.click('#km3114Start');await p.waitForTimeout(500);await p.click('#km329Next');await p.waitForTimeout(300);await p.click('#km329Next');await p.waitForTimeout(300);await p.fill('#km329Name','Kayit');await p.click('#km329Next');await p.waitForTimeout(1200);
 if(await p.$('#km185Skip:visible'))await p.click('#km185Skip');
 for(let i=0;i<4;i++){
  for(const bt of await p.$$('button:visible')){const t=await bt.textContent();if(/DEVAM/.test(t)){try{await bt.click({timeout:400})}catch(e){}}}
  await p.evaluate(()=>{for(let k=0;k<600;k++){state.lastTick=performance.now();tick(0.05)}});
 }
 const snap=()=>p.evaluate(()=>JSON.stringify({lvl:state.level,xp:state.xp,coins:state.coins,q:state.quest,mi:state.missionIndex,qp:state.questPhase,rw:state.questRewards.length,inv:Object.keys(state.inv||{}).length,name:state.heroName}));
 const before=await snap(); console.log('before',before);
 await p.evaluate(()=>{try{save(true)}catch(e){window.__se=e.message}}); await p.waitForTimeout(1500);
 console.log('saveErr',await p.evaluate(()=>window.__se||null));
 console.log('LS keys',await p.evaluate(()=>Object.keys(localStorage).map(k=>k+':'+localStorage.getItem(k).length)));
 await p.reload(); await p.waitForTimeout(3000);
 console.log('after reload vis',await p.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().width>0).map(b=>b.id+'|'+b.textContent.trim().slice(0,25))));
 await p.screenshot({path:'shots/reload.png'});
 await p.click('#km3114Start');await p.waitForTimeout(2500);for(const bt of await p.$$('button:visible')){const t=await bt.textContent();if(/DEVAM/.test(t)){try{await bt.click({timeout:400})}catch(e){}}}
 console.log('after',await snap());console.log('LS',await p.evaluate(()=>Object.keys(localStorage)));
 console.log('errs',errs);
 await ctx.close();
})();
