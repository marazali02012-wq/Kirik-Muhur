'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs');
const src=fs.readFileSync(process.env.KM_AUTO_JS,'utf8');
function run(over={},env={}){
 const state={mode:'game',paused:false,player:{hp:100},mapRoute:{id:'kmP0GateWait'},autoPath:false,autoBattle:false,missionIndex:13,questPhase:'ready',...over};
 const e={gate:null,manual:false,suspended:false,entering:false,run:null,hunt:null,reward:false,queue:[],side:false,...env};
 const calls={stop:0,quest:0,gate:0,side:0};
 new Function('state','e','calls',`let km388Run=e.run,km122Go=e.hunt,km390Entering=e.entering,km325RewardOpen=e.reward,km325RewardQueue=e.queue,moveTarget=null,path=[]; const KM323_STORY=Array(46);
 function km3156Manual(){return e.manual} function km395Suspended(){return e.suspended} function km122Tick(){return true}
 function km3130Gate(){return e.gate} function stopMissionMovement(){calls.stop++;state.mapRoute=null;state.autoPath=false;state.autoBattle=false;moveTarget=null;path=[]}
 function km3125SideTick(){calls.side++;return e.side} function km3130Auto(){calls.gate++;return !!e.gate} function km3117Pending(){return false} function questAction(){calls.quest++} function missionInfo(){return {kind:'hunt'}}
 `+src+'\nkm3125Auto();')(state,e,calls);return {state,calls};
}
test('unlocked growth gate cancels only its retreat and resumes quest',()=>{const x=run();assert.equal(x.state.mapRoute,null);assert.equal(x.calls.stop,1);assert.equal(x.calls.quest,1)});
test('locked gate preserves retreat',()=>{const x=run({}, {gate:{kind:'growth'}});assert.equal(x.state.mapRoute.id,'kmP0GateWait');assert.equal(x.calls.quest,0)});
test('ordinary map travel untouched',()=>{const x=run({mapRoute:{id:'manual-map'}});assert.equal(x.state.mapRoute.id,'manual-map');assert.equal(x.calls.stop,0)});
test('manual suspension retains priority',()=>{const x=run({}, {manual:true});assert.equal(x.calls.stop,0);assert.equal(x.calls.quest,0)});
test('reward panel prevents new quest',()=>{const x=run({}, {reward:true});assert.equal(x.calls.quest,0)});
test('active daily hunt retains priority',()=>{const x=run({}, {hunt:1});assert.equal(x.calls.stop,0)});
test('active PvE retains priority',()=>{const x=run({}, {run:{status:'active',combat:{}}});assert.equal(x.calls.stop,0);assert.equal(x.state.autoBattle,true)});
test('dead, paused or suspended hero not moved',()=>{for(const [a,b] of [[{player:{hp:0}},{}],[{paused:true},{}],[{},{suspended:true}]])assert.equal(run(a,b).calls.stop,0)});
test('side quest route untouched',()=>{const x=run({mapRoute:{id:'sq-moss'},km3125Side:'moss'});assert.equal(x.state.mapRoute.id,'sq-moss')});
