// Test actual candidate functions with controlled dependencies. Not an end-to-end test.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),test=require('node:test');
const s=fs.readFileSync(process.env.KM_HTML,'utf8');
function extract(name){const start=s.indexOf('function '+name+'(');assert(start>=0,name);const end=s.indexOf('\n}',start);assert(end>start,name);return s.slice(start,end+2);}
const code=[extract('km3132Settle'),extract('kmP0BossPersist')].join('\n');
function fixture({db=true,quota=false,first=true,level=true,serialFail=false}={}){
 const w={level:70,xp:50,coins:100,materials:5,bossLife:{wins:0},player:{hp:1,mp:1,maxHp:500,maxMp:100}};
 const battle={player:{hp:3}},r={snapshot:w,status:'won',def:{kind:'xpdungeon'}};
 const writes=[],notices=[];let cache='prior',awardCount=0,firstCount=0,statCount=0,serialCalls=0;
 const c=vm.createContext({state:battle,km388Run:r,KM220_PREVIEW:false,km328Db:db?{}:null,kmCanWriteSave:()=>true,km3178Resetting:false,km328Pending:null,km3180Track(){},km3180Show(){},SAVE_V32:'save',km3180Idb:false,km3178MirrorFailed:false,km3180Local:false,
 localStorage:{setItem(k,v){if(quota)throw Error('quota');cache=v},getItem(){return cache}},
 kmWriteSnapshot:v=>new Promise(resolve=>writes.push({v,resolve})),
 notify:v=>notices.push(v),km388Panel(){},km3132IsXP:()=>true,km3132DiffOf:()=>1,KM3132_DIFF:[{},{}],km1106Kills:()=>7,km1106RunPrize:()=>210,
 km3132Award:(x,xp)=>{awardCount++;x.level+=level?1:0;x.xp+=xp;return {xp,levels:level?1:0,capped:false}},
 km3101Won:(d,x)=>({...x,wins:x.wins+1}),km3132FirstDone:()=>!first,km1102First:()=>({gold:25,dust:3}),km213WalletPlan:()=>({}),km213WalletApply:x=>{firstCount++;x.coins+=25;x.materials+=3;return true},
 km3101San:x=>x,km3132FirstId:()=> 'first',baseStats:()=>{statCount++;assert.equal(c.state,w)},
 save:(checkpoint,x,strict,native)=>{serialCalls++;if(serialFail&&serialCalls===1)throw Error('serialize');assert.equal(native,true);return JSON.stringify(x)}});
 vm.runInContext(code,c);return {c,w,r,writes,notices,battle,cache:()=>cache,counts:()=>[awardCount,firstCount,statCount,serialCalls],settle:()=>c.km3132Settle(r),retry:()=>c.kmP0BossPersist(r)};
}
const tick=()=>new Promise(r=>setImmediate(r));
test('level transition and first-clear reward remain staged exactly once',async()=>{const f=fixture();assert.equal(f.settle(),true);assert.equal(f.cache(),'prior');assert.equal(f.r.kmP0BossCommit,'pending');assert.deepEqual(f.counts(),[1,1,1,1]);assert.equal(f.c.state,f.battle);assert.equal(f.w.level,71);assert.equal(f.w.player.hp,500);assert.equal(f.w.player.mp,100);assert.equal(f.w.coins,125);assert.equal(f.w.materials,8);assert.equal(f.w.bossLife.first.wins,1);assert.equal(f.settle(),false);f.writes[0].resolve(false);await tick();assert.equal(f.r.kmP0BossCommit,'failed');assert.equal(f.retry(),true);assert.equal(f.writes[0].v,f.writes[1].v);assert.deepEqual(f.counts(),[1,1,1,1]);f.writes[1].resolve(true);await tick();assert.equal(f.r.kmP0BossCommit,'confirmed');assert.equal(f.cache(),f.writes[1].v);assert.equal(f.notices.length,1)});
test('already earned first-clear reward not repeated',async()=>{const f=fixture({first:false,level:false});f.settle();assert.deepEqual(f.counts(),[1,0,0,1]);assert.equal(f.w.coins,100);assert.equal(f.r.reward.first,null);f.writes[0].resolve(true);await tick();assert.equal(f.r.kmP0BossCommit,'confirmed')});
test('database unavailable does not erase staged award',async()=>{const f=fixture({db:false});f.settle();assert.equal(f.r.kmP0BossCommit,'failed');assert.equal(f.cache(),'prior');f.c.km328Db={};assert.equal(f.retry(),true);assert.deepEqual(f.counts(),[1,1,1,1]);f.writes[0].resolve(true);await tick();assert.equal(f.r.kmP0BossCommit,'confirmed')});
test('serialization exception retry does not award twice',async()=>{const f=fixture({serialFail:true});f.settle();assert.equal(f.r.kmP0BossCommit,'failed');assert.equal(f.retry(),true);assert.deepEqual(f.counts(),[1,1,1,2]);f.writes[0].resolve(true);await tick();assert.equal(f.r.kmP0BossCommit,'confirmed')});
test('native success survives local quota failure',async()=>{const f=fixture({quota:true});f.settle();f.writes[0].resolve(true);await tick();assert.equal(f.r.kmP0BossCommit,'confirmed');assert.equal(f.c.km3180Idb,true);assert.equal(f.c.km3180Local,false);assert.equal(f.cache(),'prior')});
