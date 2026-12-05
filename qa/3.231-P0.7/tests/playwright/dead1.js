const L=require('./lib.js');
const openers=['bagBtn','characterBtn','skillsBtn','questsBtn','mapBtn','flowerMenu'];
const H=`(()=>{let h=0;const s=JSON.stringify(state)+document.body.innerHTML.length+document.getElementById('modal').className+(document.getElementById('toast')?.textContent||'')+(document.querySelector('#modalBody')?.innerHTML.length||0);for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))|0;return h})()`;
(async()=>{
 const {b,p}=await L.start(360,800);
 await p.evaluate(()=>{state.paused=true}); // freeze world for stable hash
 const report=[];
 for(const op of openers){
  const open=async()=>{await p.evaluate(()=>{document.getElementById('modal')?.classList.add('hidden')});await p.click('#'+op,{timeout:2000}).catch(()=>{});await p.waitForTimeout(500)};
  await open();
  const labels=await p.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().width>0&&!b.disabled).map(b=>(b.id||'')+'|'+b.textContent.trim().replace(/\s+/g,' ').slice(0,24)));
  console.log(op,labels.length);
  for(let i=0;i<Math.min(labels.length,45);i++){
    const lab=labels[i]; if(/^(bagBtn|characterBtn|skillsBtn|questsBtn|mapBtn|flowerMenu|km3118|trackBtn)/.test(lab)&&!/^$/.test(lab.split('|')[0])&&lab.split('|')[0]!==''&&['bagBtn','characterBtn','skillsBtn','questsBtn','mapBtn','flowerMenu','km3118QuestFold','trackBtn'].includes(lab.split('|')[0]))continue;
    await open();
    const cur=await p.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().width>0&&!b.disabled));
    const idx=(await p.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().width>0&&!b.disabled).map(b=>(b.id||'')+'|'+b.textContent.trim().replace(/\s+/g,' ').slice(0,24)))).indexOf(lab);
    if(idx<0){report.push([op,lab,'GONE']);continue}
    const h0=await p.evaluate(H);const e0=p.errs.length;
    await p.evaluate(i=>{const bs=[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().width>0&&!b.disabled);bs[i].click()},idx);
    await p.waitForTimeout(350);
    const h1=await p.evaluate(H);
    report.push([op,lab,h0===h1?'NOOP':'ok',p.errs.length>e0?'ERR '+p.errs.slice(e0).join(';').slice(0,120):'']);
  }
 }
 report.filter(r=>r[2]!=='ok'||r[3]).forEach(r=>console.log(r.join(' | ')));
 console.log('total clicks',report.length,'errs',p.errs.length,p.errs.slice(0,5));
 await b.close();
})();
