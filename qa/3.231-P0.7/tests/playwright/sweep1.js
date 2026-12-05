const L=require('./lib.js');
const sizes=[[320,568],[360,800],[393,852],[412,915]];
const openers=['mapBtn','bagBtn','characterBtn','skillsBtn','questsBtn','km3106BossBtn','km3106DungeonBtn','km3124ArenaBtn','km3124EventBtn','flowerMenu'];
(async()=>{
 const res=[];
 for(const [w,h] of sizes){
  const {b,p}=await L.start(w,h);
  for(const id of openers){
    const before=p.errs.length;
    try{
      const el=await p.$('#'+id+':visible'); if(!el){res.push([w,id,'NOT VISIBLE']);continue}
      await el.click({timeout:2000}); await p.waitForTimeout(700);
      const m=await p.evaluate(()=>{const vw=innerWidth,vh=innerHeight;const bad=[];let small=0,n=0;document.querySelectorAll('button,[role=button],input,select').forEach(e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);if(!e.offsetParent||r.width===0||r.height===0||cs.visibility==='hidden'||+cs.opacity===0)return;n++;if(r.right>vw+1||r.left<-1)bad.push((e.id||e.textContent.trim().slice(0,12))+':'+Math.round(r.left)+'-'+Math.round(r.right));if(Math.min(r.width,r.height)<32)small++;});return {sw:document.documentElement.scrollWidth,vw,over:bad.slice(0,6),small,n,btns:[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().width>0).length}});
      await p.screenshot({path:`shots/sw_${w}_${id}.png`});
      res.push([w,id,JSON.stringify(m),'errs+'+(p.errs.length-before)]);
      // close
      const closers=await p.$$('button:visible');let closed=false;
      for(const c of closers){const t=(await c.textContent()||'').trim();if(/^(✕|×|X)$|Kapat|Geri/i.test(t)){try{await c.click({timeout:800});closed=true;break}catch(e){}}}
      if(!closed){await p.keyboard.press('Escape');}
      await p.waitForTimeout(400);
    }catch(e){res.push([w,id,'EXC '+e.message.split('\n')[0]])}
  }
  res.push([w,'ERRS',JSON.stringify(p.errs)]);
  await b.close();
 }
 res.forEach(r=>console.log(r.join(' | ')));
})();
