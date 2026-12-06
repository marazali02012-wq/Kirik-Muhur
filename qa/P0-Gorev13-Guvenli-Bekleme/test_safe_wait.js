'use strict';
const fs=require('node:fs');
function runCases(source){
 const cases=[
 ['locked in ashpass: routes to village',{},x=>x.s.mapRoute?.id==='km3130SafeWait'&&x.s.mapRoute.zone==='village'&&!x.s.autoBattle],
 ['already village: no route',{zone:'village'},x=>!x.s.mapRoute&&!x.s.autoBattle],
 ['existing manual route unchanged',{mapRoute:{id:'custom',zone:'arena'},autoBattle:false},x=>x.s.mapRoute?.id==='custom'&&x.stop===0],
 ['existing safety route stays',{mapRoute:{id:'km3130SafeWait',zone:'village'},autoBattle:false},x=>x.s.mapRoute?.id==='km3130SafeWait'&&x.stop===0],
 ['power-only gate stops active training',{km3130Train:true,level:11,zone:'forest'},x=>!x.s.km3130Train&&x.s.mapRoute?.zone==='village'],
 ['blocked ledger stops and retreats',{km3130Train:true,zone:'forest',blocked:true},x=>!x.s.km3130Train&&x.s.mapRoute?.zone==='village'],
 ['healthy train routes forest',{km3130Train:true},x=>x.s.mapRoute?.id==='km3130Train'&&x.s.mapRoute.zone==='forest'],
 ['healthy forest train continues',{km3130Train:true,zone:'forest'},x=>x.s.autoBattle===true&&x.s.km3130Train===true],
 ['low health without mana retreats',{km3130Train:true,zone:'forest',player:{hp:20,maxHp:100,mp:0,healCd:0}},x=>!x.s.km3130Train&&x.s.mapRoute?.zone==='village'],
 ['healing succeeds: farm continues',{km3130Train:true,zone:'forest',player:{hp:20,maxHp:100,mp:30,healCd:0}},x=>x.heals===1&&x.s.autoBattle&&x.s.km3130Train],
 ['dead player does not start retreat',{km3130Train:true,zone:'forest',player:{hp:0,maxHp:100,mp:30,healCd:0}},x=>!x.s.km3130Train&&!x.s.mapRoute&&!x.s.autoBattle],
 ['unreachable village does not teleport',{noGate:true},x=>x.s.zone==='ashpass'&&!x.s.mapRoute&&!x.s.autoBattle],
 ['open gate clears training',{gate:null,km3130Train:true},x=>x.result===false&&!x.s.km3130Train&&!x.s.mapRoute],
 ['reward open untouched',{reward:true,km3130Train:true},x=>x.result===false&&x.stop===0&&x.s.km3130Train],
 ['daily gate preserves existing policy',{gate:{kind:'daily'},km3130Train:true},x=>!x.s.km3130Train&&!x.s.mapRoute&&!x.s.autoBattle],
 ['old training route replaced when idle',{mapRoute:{id:'km3130Train',zone:'forest'}},x=>x.s.mapRoute?.id==='km3130SafeWait'],
 ['eligible forest respawn unchanged',{km3130Train:true,zone:'forest',enemies:[]},x=>x.s.autoBattle&&x.s.enemies.length===1&&x.s.navDelay===2]
 ];
 const wrapper=new Function('opts', `const state=Object.assign({zone:'ashpass',level:9,km3130Train:false,autoPath:false,autoBattle:true,mapRoute:null,targetId:null,navDelay:0,player:{hp:100,maxHp:100,mp:30,healCd:0},enemies:[{type:'shade',dead:false}]},opts);
 let moveTarget=null,path=[],stop=0,heals=0;const messages=[];
 const km325RewardOpen=!!opts.reward,km325RewardQueue=[];
 function km3130Gate(){return Object.prototype.hasOwnProperty.call(opts,'gate')?opts.gate:{kind:'growth',lv:11,power:300}}
 function stopMissionMovement(){stop++;state.mapRoute=null;state.autoPath=false;state.autoBattle=false;moveTarget=null;path=[];state.targetId=null;state.navDelay=0}
 function km3130Stop(){state.km3130Train=false;stopMissionMovement()}
 function notify(m){messages.push(m)}function km3132Ledger(){return {used:0,budget:100}}
 function km3132Blocked(){return !!opts.blocked}function km326NextGate(){return opts.noGate?null:{}}
 const KM326_NPCS={village:[{id:'elder',x:800,y:460}]},KM326_SPAWNS={forest:[{x:500,y:425}]},KM326_CREATURES={shade:{}};
 function enemiesFor(){return [{type:'shade',dead:false}]}function heal(){heals++;state.player.hp=80;state.player.mp-=15}
 ${source}
 const result=km3130Auto();return {s:state,stop,heals,result,messages};
 `);
 return cases.map(([name,opts,check])=>{try{return {name,ok:!!check(wrapper(opts))}}catch(e){return {name,ok:false,error:String(e)}}});
}
for(const p of process.argv.slice(2)){const s=fs.readFileSync(p,'utf8');const a=s.includes('function km3130SafeWait(){')?s.indexOf('function km3130SafeWait(){'):s.indexOf('function km3130Auto(){');const b=s.indexOf('const km3130DescBase=',a);if(a<0||b<0)throw Error('anchors');const results=runCases(s.slice(a,b));console.log(p,JSON.stringify(results,null,2));if(results.some(x=>!x.ok))process.exitCode=1;}
