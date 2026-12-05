const L=require('./lib.js');
(async()=>{
 const {b,p}=await L.start();
 const R=await p.evaluate(()=>{
  const out={};const snap=()=>({c:state.coins,x:state.xp,l:state.level,m:JSON.stringify(state.materials),r:state.questRewards.length});
  const t=(name,fn)=>{try{const s0=snap();const r=fn();out[name]={ret:r,before:s0,after:snap()}}catch(e){out[name]={exc:e.message}}};
  t('award-twice-a',()=>[questAward('probe-1',50,10,0),questAward('probe-1',50,10,0)]);
  t('award-neg-coin',()=>questAward('probe-2',-500,0,0));
  t('award-nan-coin',()=>questAward('probe-3',NaN,0,0));
  t('award-inf-coin',()=>questAward('probe-4',Infinity,0,0));
  t('award-str-coin',()=>questAward('probe-5','999',0,0));
  t('award-frac-coin',()=>questAward('probe-6',10.5,0,0));
  t('award-huge-coin',()=>questAward('probe-7',1e300,0,0));
  t('award-neg-xp',()=>questAward('probe-8',0,-100,0));
  t('award-xp-frac',()=>questAward('probe-9',0,10.7,0));
  t('award-mat-neg',()=>questAward('probe-10',0,0,-5));
  t('award-mat-str',()=>questAward('probe-11',0,0,'50'));
  t('award-mat-obj',()=>questAward('probe-12',0,0,{dust:5}));
  return out;});
 for(const k in R)console.log(k,JSON.stringify(R[k]));
 console.log('errs',p.errs);
 await b.close();
})();
