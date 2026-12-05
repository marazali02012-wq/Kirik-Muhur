const L=require('./lib.js');
(async()=>{
 const {b,p}=await L.start(360,800);
 const S=()=>p.evaluate(()=>JSON.stringify({mode:state.mode,hp:state.player.hp,zone:state.zone,coins:state.coins,xp:state.xp,lvl:state.level,paused:state.paused,auto:[state.autoBattle,state.autoPath],q:state.quest+':'+state.questPhase,pos:Math.round(state.player.x)+','+Math.round(state.player.y),modal:!document.getElementById('modal').classList.contains('hidden'),rs:!!document.querySelector('#respawn')}));
 await p.waitForTimeout(5000);
 for(let r=0;r<3;r++){
  console.log('r'+r,'pre ',await S());
  await p.evaluate(()=>{const e=state.enemies.find(x=>!x.dead);if(e){e.attack=99999;e.x=state.player.x+10;e.y=state.player.y;e.cd=0}});
  await p.waitForTimeout(2500);
  console.log('r'+r,'dead',await S()); await p.screenshot({path:`shots/death2_${r}.png`});
  const rs=await p.$('#respawn:visible');
  if(rs){await rs.dblclick({timeout:1000}).catch(e=>console.log('dbl fail',e.message.slice(0,80)));}
  await p.waitForTimeout(3000);
  console.log('r'+r,'post',await S());
 }
 console.log('errs',p.errs);
 await b.close();
})();
