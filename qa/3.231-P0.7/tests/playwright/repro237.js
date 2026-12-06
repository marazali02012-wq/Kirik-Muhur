const L=require('./lib.js');
(async()=>{
 const file=process.argv[2]||'/home/claude/src/full/index.html';
 const {b,p}=await L.start(360,800,{file});
 const r=await p.evaluate(()=>{
  const out={};state.paused=true;
  const cls=state.classId;
  const wid=state.equipment.weapon; out.cur=wid; out.lvl=state.level;
  // make a second valid weapon
  const mk=(n)=>{state.gearSeq=Math.max(state.gearSeq,10);return km332Make('weapon',1,2,0)};
  for(const where of ['dupInv','depot','mail']){
    const id=mk(); 
    state.inv.push(id);
    if(where==='dupInv')state.inv.push(id); else if(where==='depot')state.depot.push(id); else state.mail200.push(id);
    const before=state.equipment.weapon;
    const ret=km332Equip(id);
    out[where]={ret,equippedNow:state.equipment.weapon===id,replaced:state.equipment.weapon!==before,atk:state.player.attack};
    state.equipment.weapon=before; baseStats();
  }
  out.compareFn=typeof km237Compare;
  return out;});
 console.log(JSON.stringify(r)); console.log('errs',p.errs); await b.close();
})();
