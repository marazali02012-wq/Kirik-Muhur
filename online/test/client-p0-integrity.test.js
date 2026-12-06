'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const KM=require('../client/km-online.js');
const reply=(body)=>({ok:true,status:200,json:async()=>body});
const opt=(fetch,storage)=>({enabled:true,url:'test',publishableKey:'test',accountId:'11111111-1111-4111-8111-111111111111',getAccessToken:async()=> 'e30.eyJzdWIiOiIxMTExMTExMS0xMTExLTQxMTEtODExMS0xMTExMTExMTExMTEifQ.mock',fetch,retries:0,storage});
const store=(initial)=>{const m=new Map([[KM.PENDING_KEY,initial]]);return {getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),value:()=>m.get(KM.PENDING_KEY)};};
test('corrupt pending JSON is preserved; no network',async()=>{
 const s=store('{bad');let n=0;const c=KM.create(opt(async()=>{n++;return reply({ok:true})},s));
 await assert.rejects(c.claimMission('x',1),/KM_STORAGE/);assert.equal(n,0);assert.equal(s.value(),'{bad');assert.equal(c.rewardsFrozen(),true);
});
test('invalid queue shape is rejected without overwriting',async()=>{
 const s=store('[]');const c=KM.create(opt(async()=>reply({ok:true}),s));
 await assert.rejects(c.claimMission('x',1),/KM_STORAGE/);assert.equal(s.value(),'[]');
});
test('invalid success object cannot discard pending',async()=>{
 const c=KM.create(opt(async()=>reply({foo:1})));await assert.rejects(c.claimMission('x',1),/KM_UNKNOWN/);assert.equal(c.pendingCount(),1);
});
test('invalid receipt lookup never replays mutation',async()=>{
 let n=0;const c=KM.create(opt(async()=>{n++;if(n===1)throw Error('network');return reply({ok:false,error:'KM_AUTH'})}));
 await assert.rejects(c.claimMission('x',1),/KM_UNKNOWN/);await assert.rejects(c.resolvePending(),/KM_UNKNOWN/);assert.equal(n,2);assert.equal(c.pendingCount(),1);
});
test('explicit missing receipt permits same-key replay',async()=>{
 let n=0;const c=KM.create(opt(async()=>{n++;if(n===1)throw Error('network');return reply(n===2?{ok:false,error:'KM_UNKNOWN'}:{ok:true})}));
 await assert.rejects(c.claimMission('x',1),/KM_UNKNOWN/);await c.resolvePending();assert.equal(n,3);assert.equal(c.pendingCount(),0);
});
test('new reward blocked while receipt unresolved',async()=>{
 let n=0;const c=KM.create(opt(async()=>{n++;throw Error('network')}));
 await assert.rejects(c.claimMission('x',1),/KM_UNKNOWN/);await assert.rejects(c.claimMission('x',2),/KM_UNKNOWN/);assert.equal(n,1);assert.equal(c.pendingCount(),1);
});
test('parallel receipt lookup is coalesced',async()=>{
 let n=0;const c=KM.create(opt(async()=>{n++;if(n===1)throw Error('network');return reply({ok:true})}));
 await assert.rejects(c.claimMission('x',1),/KM_UNKNOWN/);await Promise.all([c.resolvePending(),c.resolvePending()]);assert.equal(n,2);assert.equal(c.pendingCount(),0);
});
test('resolve during active send never replays in-flight request',async()=>{
 let n=0,release;const c=KM.create(opt(async()=>{n++;return new Promise(r=>{release=r})}));
 const p=c.claimMission('x',1);await Promise.resolve();await c.resolvePending();assert.equal(n,1);assert.equal(c.rewardsFrozen(),true);release(reply({ok:true}));await p;
});
test('parallel checkpoints send each event once',async()=>{
 let n=0,k=0;const c=KM.create(opt(async(_,init)=>{n++;const a=JSON.parse(init.body);k+=a.p_events.length;return reply({ok:true,accepted:a.p_events.length,kills:k})}));
 const t=c.runTracker('run');t.push({w:1,i:0,t:1});await Promise.all([t.flush(),t.flush()]);assert.equal(n,1);assert.equal(t.acked,1);
});
test('finish waits for checkpoint and coalesces repeated finish',async()=>{
 let n=0;const c=KM.create(opt(async(url,init)=>{n++;const a=JSON.parse(init.body);return reply(url.endsWith('checkpoint')?{ok:true,accepted:a.p_events.length,kills:a.p_events.length}:{ok:true})}));
 const t=c.runTracker('run');t.push({w:1,i:0,t:1});const p=t.flush();await Promise.all([p,t.finish('victory'),t.finish('victory')]);assert.equal(n,2);
});
test('finish refuses to silently drop more than 400 events',async()=>{
 let n=0;const c=KM.create(opt(async()=>{n++;return reply({ok:true})}));const t=c.runTracker('run');
 for(let i=0;i<401;i++)t.push({w:1,i,t:i});await assert.rejects(t.finish('victory'),/KM_RUN_FLUSH_REQUIRED/);assert.equal(n,0);
});
test('malformed checkpoint does not corrupt ack counter',async()=>{
 const c=KM.create(opt(async()=>reply({ok:true,accepted:999,kills:999})));const t=c.runTracker('run');t.push({w:1,i:0,t:1});await assert.rejects(t.flush(),/KM_UNKNOWN/);assert.equal(t.acked,0);
});
