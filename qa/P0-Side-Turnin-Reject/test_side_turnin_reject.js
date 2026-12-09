const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
function cut(a,b){let i=html.indexOf(a),j=html.indexOf(b,i+1);assert(i>=0&&j>i&&html.indexOf(a,i+1)===-1,a);return html.slice(i,j)}
const defs=cut('const KM327_SIDE=[','function km327Accept(q){');
const turn=cut('function km327TurnIn(q){','function km327Route(id){');
const wallet=cut('function km213Amount(n){','function km209Funds(');
const award=cut('function questAward(id,coin,xp,mat){','function enemiesFor(');
function setup(coins,materials){const c=vm.createContext({coins,materials});vm.runInContext(`
let state={coins,materials,level:4,questRewards:[],sq:{moss:{st:'active',n:3}},km3125Side:'moss',km3132LastQuestXP:0};
let queued=[], notices=[], saved=[], stopped=0,xp=0;const KM326_NPCS={forest:[]},performance={now:()=>100};
const km3140NearNpc=()=>true,km324Power=()=>1,km203HasMission=()=>true,km3131Count=()=>{},km331Gain=()=>{},notify=x=>notices.push(x),syncUI=()=>{},stopMissionMovement=()=>stopped++,km325QueueReward=x=>queued.push(x);
const save=()=>saved.push(JSON.stringify(state)),earnXP=n=>{xp+=n;save();return n};
`,c);vm.runInContext(defs+wallet+award+turn+'\nconst q=KM327_SIDE.find(q=>q.id==="moss");',c);return c;}
let passed=0, failed=0;function test(name,fn){try{fn();console.log('PASS',name);passed++}catch(e){console.log('FAIL',name,e.message);failed++}}
const run=(c,x)=>vm.runInContext(x,c);
for(const [label,g,d] of [['gold limit',Number.MAX_SAFE_INTEGER,0],['dust limit',0,Number.MAX_SAFE_INTEGER]]){
 test(label+' rejection keeps active and retriable',()=>{let c=setup(g,d);assert.equal(run(c,'km327TurnIn(q)'),false);assert.equal(run(c,`state.sq.moss.st==='active'&&state.sq.moss.n===3&&state.questRewards.length===0&&state.coins===coins&&state.materials===materials&&state.km3125Side==='moss'&&queued.length===0&&saved.length===0&&stopped===0&&xp===0`),true);run(c,'state.coins=10;state.materials=10');assert.equal(run(c,'km327TurnIn(q)'),true);assert.equal(run(c,`state.coins===80&&state.materials===12&&xp===90&&state.sq.moss.st==='done'&&state.questRewards.length===1&&queued.length===1&&stopped===1`),true);});
}
test('normal reward exactly once',()=>{let c=setup(10,10);assert.equal(run(c,'km327TurnIn(q)'),true);assert.equal(run(c,'km327TurnIn(q)'),false);assert.equal(run(c,`state.coins===80&&state.materials===12&&xp===90&&state.questRewards.length===1&&queued.length===1&&state.sq.moss.st==='done'&&saved.every(raw=>JSON.parse(raw).sq.moss.st==='done')`),true);});
test('already recorded reward is never granted again',()=>{let c=setup(10,10);run(c,"state.questRewards=['side327-moss']");assert.equal(run(c,'km327TurnIn(q)'),true);assert.equal(run(c,`state.coins===10&&state.materials===10&&xp===0&&queued.length===0&&state.questRewards.length===1&&state.sq.moss.st==='done'`),true);});
test('incomplete count not paid',()=>{let c=setup(10,10);run(c,'state.sq.moss.n=2');assert.equal(run(c,'km327TurnIn(q)'),false);assert.equal(run(c,'state.sq.moss.st==="active"&&state.questRewards.length===0&&saved.length===0'),true);});
console.log(`${passed}/${passed+failed} PASS`);process.exitCode=failed?1:0;
