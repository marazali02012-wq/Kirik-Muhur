const {chromium}=require('playwright');
exports.start=async function(w=360,h=800,opts={}){
 const b=await chromium.launch();
 const c=await b.newContext({viewport:{width:w,height:h},hasTouch:true,isMobile:true,deviceScaleFactor:opts.dsf||1});
 const p=await c.newPage(); p.errs=[];
 p.on('pageerror',e=>p.errs.push('PE:'+e.message)); p.on('console',m=>{if(m.type()==='error')p.errs.push('CE:'+m.text().slice(0,200))});
 p.on('dialog',d=>{p.dlg=(p.dlg||[]);p.dlg.push(d.message());d.accept()});
 await p.goto('file://'+(opts.file||process.env.KM_FILE||'/home/claude/src/full/index.html'),{waitUntil:'load',timeout:120000});
 await p.waitForTimeout(2000);
 await p.click('#km3114Start'); await p.waitForTimeout(600);
 await p.click('#km329Next'); await p.waitForTimeout(400);
 await p.click('#km329Next'); await p.waitForTimeout(400);
 await p.fill('#km329Name','Test'); await p.click('#km329Next'); await p.waitForTimeout(1200);
 if(await p.$('#km185Skip:visible')){await p.click('#km185Skip');await p.waitForTimeout(600);}
 return {b,c,p};
};
exports.vis=(p)=>p.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();return b.offsetParent&&r.width>0&&r.height>0}).map(b=>(b.id||'?')+'|'+b.textContent.trim().replace(/\s+/g,' ').slice(0,22)));
