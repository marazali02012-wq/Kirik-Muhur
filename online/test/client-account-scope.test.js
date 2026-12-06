'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const KM=require('../client/km-online.js');
const A='11111111-1111-4111-8111-111111111111',B='22222222-2222-4222-8222-222222222222';
const TA='e30.eyJzdWIiOiIxMTExMTExMS0xMTExLTQxMTEtODExMS0xMTExMTExMTExMTEifQ.mock',TB='e30.eyJzdWIiOiIyMjIyMjIyMi0yMjIyLTQyMjItODIyMi0yMjIyMjIyMjIyMjIifQ.mock';
const storage=()=>{const m=new Map();return {getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),m};};
const reply=body=>({ok:true,status:200,json:async()=>body});
const opt=(id,getAccessToken,fetch,s,url='https://project.test')=>({enabled:true,url,accountId:id,getAccessToken,fetch,storage:s,publishableKey:'test',retries:0});
test('A pending never replays as B; both accounts independently recover',async()=>{
 const s=storage();let n=0;
 const a=KM.create(opt(A,async()=>TA,async()=>{throw Error('network')},s));
 await assert.rejects(a.claimMission('a',1),/KM_UNKNOWN/);
 const b=KM.create(opt(B,async()=>TB,async()=>{n++;return reply({ok:true})},s));
 await b.resolvePending();assert.equal(n,0);await b.claimMission('b',1);assert.equal(n,1);assert.equal(a.pendingCount(),1);
 const a2=KM.create(opt(A,async()=>TA,async()=>reply({ok:true}),s));await a2.resolvePending();assert.equal(a2.pendingCount(),0);
});
test('retry with a different account token never sends request',async()=>{
 const s=storage();let n=0;
 const a=KM.create(opt(A,async()=>TB,async()=>{n++;return reply({ok:true})},s));
 await assert.rejects(a.claimMission('a',1),/KM_UNKNOWN/);assert.equal(n,0);assert.equal(a.pendingCount(),1);
});
test('account switch during successful response retains old account receipt',async()=>{
 let token=TA,n=0;const s=storage();
 const a=KM.create(opt(A,async()=>token,async()=>{n++;token=TB;return reply({ok:true})},s));
 await assert.rejects(a.claimMission('a',1),/KM_UNKNOWN/);assert.equal(n,1);assert.equal(a.pendingCount(),1);
 token=TA;await a.resolvePending().catch(()=>{}); // mock switches again; no deletion
 assert.equal(a.pendingCount(),1);
});
test('same account on different project has separate pending',async()=>{
 const s=storage();let n=0;
 const a=KM.create(opt(A,async()=>TA,async()=>{throw Error('network')},s,'https://p1'));
 await assert.rejects(a.claimMission('a',1),/KM_UNKNOWN/);
 const b=KM.create(opt(A,async()=>TA,async()=>{n++;return reply({ok:true})},s,'https://p2'));
 await b.resolvePending();assert.equal(n,0);assert.equal(a.pendingCount(),1);
});
test('legacy ownerless pending is preserved and blocked',async()=>{
 const s=storage(),legacy=JSON.stringify({k:{fn:'km_claim_mission',args:{p_idem:'k'},at:1}});
 s.setItem(KM.PENDING_KEY,legacy);let n=0;
 const a=KM.create(opt(A,async()=>TA,async()=>{n++;return reply({ok:true})},s));
 await assert.rejects(a.resolvePending(),/KM_LEGACY_PENDING/);assert.equal(n,0);assert.equal(s.getItem(KM.PENDING_KEY),legacy);
});
test('missing explicit identity cannot queue or send',async()=>{
 const s=storage();let n=0;const a=KM.create(opt(null,async()=>TA,async()=>{n++;return reply({ok:true})},s));
 await assert.rejects(a.claimMission('a',1),/KM_ACCOUNT/);assert.equal(n,0);assert.equal(s.m.size,0);
});
test('malformed token cannot send request',async()=>{
 let n=0;const a=KM.create(opt(A,async()=> 'not-a-jwt',async()=>{n++;return reply({ok:true})},storage()));
 await assert.rejects(a.claimMission('a',1),/KM_UNKNOWN/);assert.equal(n,0);
});
test('account switch between lookup and replay cannot replay as wrong user',async()=>{
 const s=storage();let token=TA,n=0;
 const a=KM.create(opt(A,async()=>token,async()=>{n++;throw Error('network')},s));
 await assert.rejects(a.claimMission('a',1),/KM_UNKNOWN/);
 const b=KM.create(opt(A,async()=>token,async()=>{n++;token=TB;return reply({ok:false,error:'KM_UNKNOWN'})},s));
 await assert.rejects(b.resolvePending(),/KM_ACCOUNT/);assert.equal(n,2);assert.equal(b.pendingCount(),1);
});
