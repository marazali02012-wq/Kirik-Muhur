'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
// Real extracted source supplied by hash-locked patch script; dependencies below are test doubles.
const src=fs.readFileSync(process.env.KM_GATE_JS,'utf8');
function setup(over={}, gate={kind:'growth',lv:11,power:300}, env={}){
 const state={mode:'game',paused:false,zone:'ashpass',level:9,questPhase:'ready',km3130Train:false,autoPath:true,autoBattle:true,targetId:'e1',mapRoute:null,player:{hp:100,maxHp:100,mp:0,healCd:0},enemies:[{type:'shade',dead:false}],navDelay:1,...over};
 const world={gate,reward:false,rewardQueue:[],run:null,blocked:false,used:0,budget:100,route:true,...env};
 let notices=[],stops=0,heals=0;
 const run=new Function('state','w','notices','c',`
 let moveTarget=null,path=[],km388Run=w.run,km325RewardOpen=w.reward,km325RewardQueue=w.rewardQueue;
 const KM326_NPCS={village:[{id:'elder',x:800,y:460}]},KM326_SPAWNS={forest:[{x:500,y:425}]},KM326_CREATURES={shade:{}};
 function km326NextGate(){return w.route?{}:null}
 function km3130Gate(){return w.gate}
 function stopMissionMovement(){c.stops++;state.mapRoute=null;state.autoPath=false;state.autoBattle=false;state.targetId=null;moveTarget=null;path=[];state.navDelay=0}
 function km3130Stop(){state.km3130Train=false;stopMissionMovement()}
 function notify(m){notices.push(m)}
 function km3132Ledger(){return {used:w.used,budget:w.budget}}
 function km3132Blocked(){return w.blocked}
 function enemiesFor(){return [{type:'shade',dead:false}]}
 function heal(){c.heals++;state.player.hp=Math.min(state.player.maxHp,state.player.hp+40)}
 `+src+';return km3130Auto();');
 const counters={stops,heals};return {state,notices,counters,tick:()=>run(state,world,notices,counters)};
}
test('locked in Ash Pass routes to village and disables battle',()=>{const x=setup();x.tick();assert.equal(x.state.mapRoute?.zone,'village');assert.equal(x.state.autoBattle,false)});
test('repeated locked tick preserves the existing retreat route',()=>{const x=setup();x.tick();const route=x.state.mapRoute;x.tick();assert.equal(x.state.mapRoute,route);assert.equal(x.counters.stops,1)});
test('level achieved but power missing stops training',()=>{const x=setup({zone:'forest',level:11,km3130Train:true});x.tick();assert.equal(x.state.km3130Train,false);assert.equal(x.state.mapRoute?.zone,'village')});
test('no XP budget returns safely without another hunt',()=>{const x=setup({km3130Train:true},undefined,{used:100});x.tick();assert.equal(x.state.km3130Train,false);assert.equal(x.state.mapRoute?.zone,'village')});
test('critical HP without healing stops hunting',()=>{const x=setup({zone:'forest',km3130Train:true,player:{hp:25,maxHp:100,mp:0,healCd:2}});x.tick();assert.equal(x.state.km3130Train,false);assert.equal(x.state.mapRoute?.zone,'village')});
test('healable critical HP heals first and keeps hunt',()=>{const x=setup({zone:'forest',km3130Train:true,player:{hp:25,maxHp:100,mp:20,healCd:0}});x.tick();assert.equal(x.counters.heals,1);assert.equal(x.state.km3130Train,true);assert.equal(x.state.autoBattle,true)});
test('healthy training keeps original forest destination',()=>{const x=setup({km3130Train:true});x.tick();assert.equal(x.state.mapRoute?.zone,'forest')});
test('reward panel prevents retreat',()=>{const x=setup({},undefined,{reward:true});assert.equal(x.tick(),false);assert.equal(x.state.mapRoute,null)});
test('manual pause is not overridden',()=>{const x=setup({manual156:true});x.tick();assert.equal(x.state.mapRoute,null);assert.equal(x.counters.stops,0)});
test('side mission is not overridden',()=>{const x=setup({km3125Side:'moss'});x.tick();assert.equal(x.counters.stops,0)});
test('active instance is not overridden',()=>{const x=setup({},undefined,{run:{}});x.tick();assert.equal(x.state.mapRoute,null);assert.equal(x.counters.stops,0)});
test('no route never teleports',()=>{const x=setup({},undefined,{route:false});x.tick();assert.equal(x.state.zone,'ashpass');assert.equal(x.state.mapRoute,null)});
test('unlocked mission returns control to normal auto flow',()=>{const x=setup({km3130Train:true},null);assert.equal(x.tick(),false);assert.equal(x.state.km3130Train,false)});
test('already in village remains there',()=>{const x=setup({zone:'village'});x.tick();assert.equal(x.state.mapRoute,null);assert.equal(x.state.autoBattle,false)});
test('daily gate behavior remains unchanged',()=>{const x=setup({}, {kind:'daily'});x.tick();assert.equal(x.state.mapRoute,null);assert.equal(x.state.autoBattle,false)});
