const assert=require('node:assert/strict'), C=require(require('node:path').resolve(process.argv[2]));
(async()=>{
const ids=['i1','i2','i3','i4','i5'];
const state={inv:ids.slice(),coins:3000,gear:Object.fromEntries(ids.map(id=>[id,{tier:5,slot:'weapon',...C.recipe('red2_red3').input}]))};
const disk=structuredClone(state);
const guard={busy:false,tokens:new Set(),last:null};let rejectWrite;
const write=new Promise((_,reject)=>{rejectWrite=reject});const failure=write.catch(e=>e.message);
const result=C.fuse('red2_red3',ids,{item:id=>state.gear[id]},{
 snapshot:()=>structuredClone(state),restore:s=>Object.assign(state,s),
 pay:()=>{state.coins-=40;return true},consume:()=>{state.inv.length=0;state.gear={};},
 make:o=>{state.inv.push('new');state.gear.new=o;return 'new'},
 stamp:(id,r)=>{state.gear[id].receipt=r},now:()=>1711111111000,
 save:()=>!!write
},guard,'a');
assert.equal(result.ok,true,JSON.stringify(result));assert.equal(guard.busy,false);assert.deepEqual(state.inv,['new']);assert.equal(state.coins,2960);
rejectWrite(Error('controlled transaction abort'));assert.equal(await failure,'controlled transaction abort');assert.deepEqual(disk.inv,ids);assert.equal(disk.coins,3000);assert.equal(guard.last.id,result.receipt.id);
console.log('RED: current C01 accepts pending save, consumes 5, stamps 1 output; failed commit leaves durable snapshot unchanged.');
})().catch(e=>{console.error(e);process.exitCode=1;});
