"""Extract actual functions from both HTML files and run them under real Node.
Only engine dependencies are fixtures; not a browser or whole-game test."""
import sys, subprocess, json
from pathlib import Path
old,new=map(Path,sys.argv[1:3])
def extract(path):
 s=path.read_text();a=s.index('function km3125Auto(){');b=s.index('let km08LastTickUI',a);c=s.index('function km3130Auto(){');d=s.index('const km3130DescBase=',c);return s[a:b]+'\n'+s[c:d]
js='''const assert=require('node:assert/strict');const vm=require('node:vm');
const sources=JSON.parse(process.argv[2]);const outcomes=[];
function fixture(source,over={},extra={}){
 const state={mode:'game',paused:false,player:{hp:100,maxHp:100,healCd:0,mp:100},zone:'ashpass',level:9,missionIndex:13,questPhase:'ready',mapRoute:null,autoPath:false,autoBattle:false,km3130Train:false,km3125Side:null,navDelay:0,enemies:[],...over};
 const ctx={state,gate:{kind:'growth',lv:11,power:300},km388Run:null,km122Go:null,km325RewardOpen:false,km325RewardQueue:[],KM323_STORY:Array(46),KM326_NPCS:{village:[{id:'elder',x:800,y:460}]},KM326_SPAWNS:{forest:[{x:200,y:300}]},KM326_CREATURES:{},moveTarget:null,path:[],manual:false,blockedGate:false,sideCalls:0,questCalls:0,notes:[],...extra};
 vm.createContext(ctx);vm.runInContext(`function km3156Manual(){return manual} function km395Suspended(){return false} let km390Entering=false; function km3130Gate(){return gate} function stopMissionMovement(){state.mapRoute=null;state.autoPath=false;state.autoBattle=false;moveTarget=null;path=[]} function km3130Stop(){state.km3130Train=false;stopMissionMovement()} function km326NextGate(){return blockedGate?null:{to:'arena'}} function notify(x){notes.push(x)} function km3132Ledger(){return {used:0,budget:100}} function km3132Blocked(){return false} function km3125SideTick(){sideCalls++;return true} function km122Tick(){return true} function km3117Pending(){return false} function questAction(){questCalls++} function heal(){} function enemiesFor(){return []}`+source,ctx);return ctx;
}
function run(name,fn){try{fn();outcomes.push({name,pass:true})}catch(e){outcomes.push({name,pass:false,error:e.message})}}
const old=fixture(sources[0]);old.km3125Auto();run('RED: old code leaves locked hero without route',()=>assert.equal(old.state.mapRoute,null));
const f=(over,extra)=>fixture(sources[1],over,extra);
run('locked mission starts normal village route',()=>{let x=f();x.km3125Auto();assert.equal(x.state.mapRoute.id,'kmP0SafeWait');assert.equal(x.state.mapRoute.zone,'village');assert.equal(x.state.zone,'ashpass');assert.equal(x.state.player.hp,100);assert.equal(x.state.missionIndex,13)});
run('route persists next tick',()=>{let x=f();x.km3125Auto();let r=x.state.mapRoute;x.km3125Auto();assert.equal(x.state.mapRoute,r)});
run('manual pause respected',()=>{let x=f({}, {manual:true});x.km3125Auto();assert.equal(x.state.mapRoute,null)});
run('existing manual map route respected',()=>{let r={id:'user',zone:'forest'};let x=f({mapRoute:r});x.km3125Auto();assert.equal(x.state.mapRoute,r)});
run('side quest takes priority',()=>{let x=f({km3125Side:'side'});x.km3125Auto();assert.equal(x.sideCalls,1);assert.equal(x.state.mapRoute,null)});
run('active training preserved',()=>{let x=f({km3130Train:true,zone:'forest',navDelay:1});x.km3125Auto();assert.equal(x.state.autoBattle,true);assert.equal(x.state.mapRoute,null)});
run('level met but power locked stops training',()=>{let x=f({km3130Train:true,level:11});x.km3125Auto();assert.equal(x.state.km3130Train,false);assert.equal(x.state.mapRoute.id,'kmP0SafeWait')});
run('already safe village no route',()=>{let x=f({zone:'village'});x.km3125Auto();assert.equal(x.state.mapRoute,null)});
run('unreachable village no invalid route',()=>{let x=f({}, {blockedGate:true});x.km3125Auto();assert.equal(x.state.mapRoute,null)});
run('reward modal prevents auto retreat',()=>{let x=f({}, {km325RewardOpen:true});x.km3125Auto();assert.equal(x.state.mapRoute,null)});
run('dead hero remains dead',()=>{let x=f({mode:'dead',player:{hp:0}});x.km3125Auto();assert.equal(x.state.mapRoute,null)});
run('gate opens while retreating: resume quest',()=>{let x=f();x.km3125Auto();x.gate=null;x.km3125Auto();assert.equal(x.state.mapRoute,null);assert.equal(x.questCalls,1)});
run('daily gate not treated as growth',()=>{let x=f({}, {gate:{kind:'daily'}});x.km3125Auto();assert.equal(x.state.mapRoute,null)});
console.log(JSON.stringify(outcomes,null,2));if(outcomes.some(x=>!x.pass))process.exitCode=1;
'''
runner=Path(__file__).with_name('runner.cjs');runner.write_text(js); args=Path(__file__).with_name('sources.json');args.write_text(json.dumps([extract(old),extract(new)]));# use file rather than argv for long source
runner.write_text(js.replace('JSON.parse(process.argv[2])',"JSON.parse(require('node:fs').readFileSync(process.argv[2],'utf8'))"));subprocess.run(['node',str(runner),str(args)],check=True)
