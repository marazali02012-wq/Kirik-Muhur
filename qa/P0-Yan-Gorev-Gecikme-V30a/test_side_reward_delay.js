const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const html = fs.readFileSync(process.argv[2], 'utf8');
assert.equal(crypto.createHash('sha256').update(html).digest('hex'), 'ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f');
function extract(a,b) {
  const start = html.indexOf(a), end = html.indexOf(b,start+1);
  assert(start>=0 && end>start && html.indexOf(a,start+1)===-1,a);
  return html.slice(start,end);
}
const reward = extract('const kmP0RewardConfirmed=new Set();','function km325ShowReward(');
const collect = extract('function km327OnKill(type){','function km327TurnIn(q){');
const quest = extract('const KM327_SIDE=[','function km327Accept(q){');
const vmc = vm.createContext({console});
vm.runInContext("let now=0, notices=[], shown=[], saves=0, km388Run=null, km325RewardOpen=false, km325RewardShown=[], km325RewardQueue=[], km325CompanionAfterMission=[];\n"+
"const KM220_PREVIEW=false, performance={now:()=>now}, state={mode:'game',paused:false,autoPath:false,questPhase:'ready',questRewards:[],sq:{},zone:'forest',player:{x:0,y:0},npcs:[],km3125Side:null};\n"+
"const $=id=>id==='modal'?{classList:{contains:()=>true}}:null;\n"+
"const notify=x=>notices.push(x), km325ShowReward=r=>{shown.push(r.id);km325RewardShown.push(r.id);};\n"+
"const km203HasMission=()=>true, dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y), effect=()=>{}, flash=[], save=()=>{saves++}, km327NpcNameStub=()=>'', km3140SideZone=q=>q.zone, km327TurnIn=()=>{throw Error('unexpected NPC turn-in')};\n"+
"const KM326_NPCS={};",vmc);
vm.runInContext(quest+'\n'+collect+'\n'+reward,vmc);
let total=0;
function check(name,expr){assert.equal(vm.runInContext(expr,vmc),true,name);total++;console.log('PASS',name);}
vm.runInContext("const id='side327-moss'; state.questRewards=[id]; const r={id,kind:'sidequest',trackAckUntil:4500};km325QueueReward(r);km325QueueReward(r);",vmc);
check('duplicate queue prevented','km325RewardQueue.length===1');
check('hold at 4499ms','kmP0HoldStoryForTrackedReward(4499)');
check('release at 4500ms','!kmP0HoldStoryForTrackedReward(4500)');
check('no panel before native receipt','(km325RewardTick(),shown.length===0)');
check('unrelated native receipt ignored',"(kmP0ConfirmRewardReceipts('{\"questRewards\":[\"other\"]}'),km325RewardTick(),shown.length===0)");
check('malformed native receipt ignored',"(kmP0ConfirmRewardReceipts('{'),km325RewardTick(),shown.length===0)");
check('after 5s unconfirmed still hidden','(now=5000,state.autoPath=true,state.questPhase="travel",km325RewardTick(),shown.length===0)');
check('late native receipt does not interrupt active story','(kmP0ConfirmRewardReceipts(JSON.stringify({questRewards:[id]})),km325RewardTick(),shown.length===0)');
check('confirmed receipt shown at ready transition','(state.questPhase="ready",km325RewardTick(),shown.length===1&&shown[0]===id)');
check('repeat receipt does not reopen panel','(km325QueueReward(r),km325RewardTick(),shown.length===1&&km325RewardQueue.length===0)');
vm.runInContext("state.sq={moss:{st:'active',n:0},forestHerbs:{st:'active',n:0}};state.km3125Side='moss'; state.player={x:230,y:470};",vmc);
check('shared location increments only moss','(km327Tick(),state.sq.moss.n===1&&state.sq.forestHerbs.n===0)');
check('switching tracking increments only herbs','(state.km3125Side="forestHerbs",km327Tick(),state.sq.moss.n===1&&state.sq.forestHerbs.n===1)');
check('other map cannot increment collection','(state.zone="village",state.player={x:980,y:560},km327Tick(),state.sq.forestHerbs.n===1)');
check('all 12 side quest ids unique','KM327_SIDE.length===12&&new Set(KM327_SIDE.map(q=>q.id)).size===12');
check('moss and herbs reward definitions distinct','KM327_SIDE.find(q=>q.id==="moss").coin===70&&KM327_SIDE.find(q=>q.id==="forestHerbs").coin===100');
console.log(total+'/'+total+' PASS (isolated source logic, mock clock/native receipt; not browser or physical Android)');
