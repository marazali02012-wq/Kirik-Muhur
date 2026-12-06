// No database required: injected HTTP responses, actual client adapter.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const KMOnline = require('../client/km-online.js');
const reply = (status, body) => ({ok: status >= 200 && status < 300, status, json: async () => body});
const opts = fetch => ({enabled:true,url:'https://test.invalid',publishableKey:'test',accountId:'11111111-1111-4111-8111-111111111111',getAccessToken:async ()=>'e30.eyJzdWIiOiIxMTExMTExMS0xMTExLTQxMTEtODExMS0xMTExMTExMTExMTEifQ.mock',fetch,retries:0});
for (const status of [401,403,408,409,425,429,500,502,503,504]) {
  test('HTTP '+status+' retains receipt and freezes rewards', async () => {
    const c=KMOnline.create(opts(async()=>reply(status,{message:'KM_TEMP'})));
    await assert.rejects(c.claimMission('x',1), /KM_UNKNOWN/);
    assert.equal(c.pendingCount(),1);assert.equal(c.rewardsFrozen(),true);
  });
}
test('explicit domain rejection clears queue',async()=>{
  const c=KMOnline.create(opts(async()=>reply(400,{message:'KM_LOCKED'})));
  await assert.rejects(c.claimMission('x',1), /KM_LOCKED/);
  assert.equal(c.pendingCount(),0);
});
test('unreadable success retains receipt',async()=>{
  const c=KMOnline.create(opts(async()=>({ok:true,status:200,json:async()=>{throw Error('bad JSON')}})));
  await assert.rejects(c.claimMission('x',1), /KM_UNKNOWN/);
  assert.equal(c.pendingCount(),1);
});
test('null mutation success retains receipt',async()=>{
  const c=KMOnline.create(opts(async()=>reply(200,null)));
  await assert.rejects(c.claimMission('x',1), /KM_UNKNOWN/);assert.equal(c.pendingCount(),1);
});
test('receipt lookup resolves gateway failure without resending reward',async()=>{
  const seen=[];const c=KMOnline.create(opts(async(url,init)=>{
    seen.push([url,JSON.parse(init.body)]);
    return seen.length===1?reply(504,{}):reply(200,{ok:true,mission:1});
  }));
  await assert.rejects(c.claimMission('x',1), /KM_UNKNOWN/);
  await c.resolvePending();assert.equal(c.pendingCount(),0);assert.equal(c.rewardsFrozen(),false);
  assert.equal(seen[1][0].endsWith('km_receipt_lookup'),true);assert.equal(seen[0][1].p_idem,seen[1][1].p_idem);
});
test('retry reuses identical key',async()=>{
  const seen=[];const c=KMOnline.create({...opts(async(url,init)=>{seen.push(JSON.parse(init.body).p_idem);return seen.length===1?reply(503,{}):reply(200,{ok:true});}),retries:1});
  await c.claimMission('x',1);assert.equal(seen.length,2);assert.equal(seen[0],seen[1]);assert.equal(c.pendingCount(),0);
});
test('disabled does not queue or fetch',async()=>{
  const c=KMOnline.create({fetch:async()=>{throw Error('unexpected fetch')}});
  await assert.rejects(c.claimMission('x',1), /KM_OFFLINE/);assert.equal(c.pendingCount(),0);
});
test('pending operation freezes reward immediately',async()=>{
  let release;const c=KMOnline.create(opts(async()=>new Promise(r=>{release=r})));
  const first=c.claimMission('x',1);assert.equal(c.rewardsFrozen(),true);
  await Promise.resolve();release(reply(200,{ok:true}));await first;assert.equal(c.rewardsFrozen(),false);
  const second=c.claimMission('x',2);assert.equal(c.rewardsFrozen(),true);await Promise.resolve();release(reply(200,{ok:true}));await second;
});
test('missing token retains uncertain operation',async()=>{
  const c=KMOnline.create({...opts(async()=>{throw Error('unexpected fetch')}),getAccessToken:async()=>null});
  await assert.rejects(c.claimMission('x',1), /KM_UNKNOWN/);assert.equal(c.pendingCount(),1);
});
