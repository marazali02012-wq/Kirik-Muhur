'use strict';
// Run with actual V29d HTML (or patched candidate) as argv[2]. Only selected production functions are executed.
function cut(s,a,b){const x=s.indexOf(a),y=s.indexOf(b,x);if(x<0||y<0)throw Error('missing source '+a);return s.slice(x,y);}
function runSuite(html){
const ec=cut(html,'function enemiesFor(z){','function enterZone(z,x,y){');
const gc=cut(html,'function km3130Stop(){','const km3130DescBase=');
// Include the added helpers which precede km3130Stop.
const h=html.indexOf('function km3130RefreshGrowthMobs(){');
const gates=h>=0?cut(html,'function km3130RefreshGrowthMobs(){','const km3130DescBase='):gc;
function env(over={}){
return new Function('over',`
const state={missionIndex:13,questPhase:'ready',level:9,zone:'ashpass',km3130Train:false,autoPath:true,autoBattle:true,mapRoute:null,targetId:'x',navDelay:0,player:{hp:100,maxHp:100,mp:100,healCd:0},enemies:[],coins:123,xp:7,...over};
let gate={kind:'growth',lv:11,power:300},budget={used:0,budget:100},blocked=false,km388Run=null,km325RewardOpen=false,km325RewardQueue=[],moveTarget=null,path=[],notifications=[];
const KM334_D={kMax:50,defK:1},KM326_CREATURES={shade:{name:'Gölge',range:47},thorn:{name:'Diken',range:44},boss:{name:'Boss',story:true,boss:true,range:60}};
const KM326_SPAWNS={forest:[{id:'shade1',type:'shade',x:500,y:425,hp:78,atk:7,def:2,speed:57},{id:'thorn1',type:'thorn',x:1040,y:680,hp:120,atk:12,def:4,speed:66,from:10}],village:[]};
const km334Hp=(sp,c,k)=>sp.hp+k*10,km334Atk=(sp,c,k)=>sp.atk+k*2,missionInfo=()=>({kind:'hunt',id:'boss',zone:'forest'});
const km3130Gate=()=>km388Run?null:gate,km3132Ledger=()=>budget,km3132Blocked=()=>blocked,notify=x=>notifications.push(x),km3156Resume=()=>{},closeModal=()=>{},heal=()=>{};
function stopMissionMovement(){state.mapRoute=null;state.autoPath=false;state.autoBattle=false;moveTarget=null;path=[];state.targetId=null;state.navDelay=0}
${ec}
${gates}
return {state,enemiesFor,auto:km3130Auto,start:km3130Start,stop:km3130Stop,setGate:g=>gate=g,setBudget:x=>budget=x,setBlocked:x=>blocked=x,setRun:x=>km388Run=x,setReward:x=>km325RewardOpen=x,notifications};
`)(over);
}
const cases=[];
const test=(name,fn)=>{try{fn();cases.push({name,ok:true})}catch(e){cases.push({name,ok:false,error:String(e)})}};
const eq=(a,b)=>{if(a!==b)throw Error('expected '+b+' got '+a)};
const ok=x=>{if(!x)throw Error('assertion failed')};
test('locked growth retreats via existing village route',()=>{const e=env();eq(e.auto(),true);eq(e.state.mapRoute?.zone,'village');eq(e.state.autoBattle,false);eq(e.state.coins,123);eq(e.state.xp,7);eq(e.state.player.hp,100)});
test('safe village does not start another route',()=>{const e=env({zone:'village'});e.auto();eq(e.state.mapRoute,null);eq(e.state.autoBattle,false)});
test('level reached but power locked stops development hunt',()=>{const e=env({zone:'forest',level:11,km3130Train:true});e.auto();eq(e.state.km3130Train,false);eq(e.state.mapRoute?.zone,'village')});
test('spent av budget stops hunt and retreats',()=>{const e=env({zone:'forest',km3130Train:true});e.setBudget({used:100,budget:100});e.auto();eq(e.state.km3130Train,false);eq(e.state.mapRoute?.zone,'village')});
test('clock block stops hunt and retreats',()=>{const e=env({zone:'forest',km3130Train:true});e.setBlocked(true);e.auto();eq(e.state.mapRoute?.zone,'village')});
test('normal forest progression levels unchanged',()=>{const e=env({zone:'forest'});eq(e.enemiesFor('forest')[0].lvl,13);eq(e.enemiesFor('forest')[1].lvl,16)});
test('training mobs cap at character level',()=>{const e=env({zone:'forest',km3130Train:true});ok(e.enemiesFor('forest').every(x=>x.lvl<=9))});
test('start in forest rescales without reviving dead or moving mobs',()=>{const e=env({zone:'forest'});e.state.enemies=e.enemiesFor('forest');const a=e.state.enemies[0],b=e.state.enemies[1];a.hp=Math.floor(a.maxHp/2);a.x=555;a.cd=3;b.hp=0;b.dead=true;eq(e.start(),true);eq(a.lvl,9);eq(a.x,555);eq(a.cd,3);ok(Math.abs(a.hp/a.maxHp-.5)<.03);eq(b.dead,true);eq(b.hp,0)});
test('stopping training restores original progression without resurrection',()=>{const e=env({zone:'forest',km3130Train:true});e.state.enemies=e.enemiesFor('forest');e.state.enemies[0].dead=true;e.state.enemies[0].hp=0;e.stop();eq(e.state.enemies[0].lvl,13);eq(e.state.enemies[0].hp,0);eq(e.state.enemies[0].dead,true)});
test('opening story gate preserves automatic continuation',()=>{const e=env({zone:'forest',km3130Train:true});e.setGate(null);eq(e.auto(),false);eq(e.state.km3130Train,false);eq(e.state.mapRoute,null)});
test('reward modal is not interrupted',()=>{const e=env();e.setReward(true);eq(e.auto(),false);eq(e.state.mapRoute,null)});
test('daily gate behavior stays unchanged',()=>{const e=env();e.setGate({kind:'daily'});eq(e.auto(),true);eq(e.state.mapRoute,null)});
test('active dungeon has no forced village retreat',()=>{const e=env();e.setRun({});eq(e.auto(),false);eq(e.state.mapRoute,null)});
test('training route outside forest still targets forest',()=>{const e=env({km3130Train:true});eq(e.auto(),true);eq(e.state.mapRoute?.zone,'forest')});
test('dead player not moved',()=>{const e=env({player:{hp:0,maxHp:100}});e.auto();eq(e.state.mapRoute,null)});
return cases;
}
if(typeof module!=='undefined')module.exports=runSuite;
if(typeof require!=='undefined'&&typeof module!=='undefined'&&require.main===module){
const fs=require('node:fs');const results=runSuite(fs.readFileSync(process.argv[2],'utf8'));console.log(JSON.stringify(results,null,2));if(results.some(x=>!x.ok))process.exitCode=1;
}
