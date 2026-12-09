const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
function cut(a,b){let i=html.indexOf(a),j=html.indexOf(b,i+1);assert(i>=0&&j>i&&html.indexOf(a,i+1)===-1,a);return html.slice(i,j)}
const deal=cut(html.includes('function kmFieldHostile(')?'function kmFieldHostile(':'function deal(e,mult=1){','function lockedTarget(');
const enemy=cut('function km3108BaseEnemy(dt){','\n\n');
const pet=cut('function km335PetExtra(t,n){','function km335PetPerks(');
const petTick=cut('if(!km3156Manual()&&state.pet&&state.petOpen){','\nenemyTick(dt);');
function setup(){const c=vm.createContext({});vm.runInContext("let km388Run=null,attackHeld=false,allowed=true,hitResult={damage:10,crit:false},state={player:{x:0,y:0,hp:100,maxHp:100,def:0,attack:10},zone:'forest',missionIndex:5,questPhase:'travel',camera:{},enemies:[],pet:true,petOpen:true,petLv:3},flash=[];\n"+
"const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y),blocked=()=>false,km336Fight=()=>{},effect=()=>{},km3111Face=()=>{},km348WalkDir=()=>0,km192CombatAllowed=()=>allowed,km3159Qualified=()=>true,km3157Skill=()=>false,km215Damage=()=>hitResult,killEnemy=e=>{e.dead=true;e.hp=0},km3156Suspend=()=>{},openModal=()=>{},notify=()=>{},save=()=>{},stopMissionMovement=()=>{},km3156Manual=()=>false,km334PetCd=()=>1,km334PetDmg=()=>8;\n"+
"function mob(x=20,extra={}){return {x,y:0,hp:100,maxHp:100,attack:10,def:0,range:44,speed:60,cd:0,type:'thorn',pack:'wolf',...extra}}\nlet a=mob(),b=mob(25);state.enemies=[a,b];",c);vm.runInContext(deal+'\n'+enemy+'\n'+pet+'\nfunction petStep(dt){const p=state.player;'+petTick+'}',c);return x=>vm.runInContext(x,c)}
let pass=0,fail=0;function test(n,x){try{let r=setup();assert.equal(r(x),true);pass++;console.log('PASS',n)}catch(e){fail++;console.log('FAIL',n,e.message)}}
test('adjacent untouched never attacks','(km3108BaseEnemy(1),state.player.hp===100&&!a.attackAnim&&!b.attackAnim)');
test('untouched at chase range stays put','(a.x=100,b.dead=true,km3108BaseEnemy(1),a.x===100&&!a.moving)');
test('damage provokes only hit enemy','(deal(a),km3108BaseEnemy(1),a.hp===90&&state.player.hp===90&&a.attackAnim>0&&!b.attackAnim)');
test('retaliation persists after hit animation','(deal(a),a.hurtAnim=0,km3108BaseEnemy(1),state.player.hp===90)');
test('blocked attack cannot provoke','(allowed=false,deal(a),km3108BaseEnemy(1),state.player.hp===100&&a.hp===100)');
test('invalid damage cannot provoke','(hitResult=null,deal(a),km3108BaseEnemy(1),state.player.hp===100&&a.hp===100)');
test('target selection alone cannot provoke','(state.targetId=a.id,km3108BaseEnemy(1),state.player.hp===100)');
test('fresh respawn passive','(deal(a),state.enemies=[mob()],km3108BaseEnemy(1),state.player.hp===100)');
test('pet cannot start combat','(petStep(1),a.hp===100&&b.hp===100)');
test('pet can assist, splash cannot provoke untouched','(deal(a),petStep(1),a.hp===82&&b.hp===100)');
test('pet splash allowed on both hit enemies','(deal(a),deal(b),petStep(1),a.hp===82&&b.hp===86)');
test('boss remains aggressive','(a.boss=true,b.dead=true,km3108BaseEnemy(1),state.player.hp===90)');
test('instance pack remains aggressive','(km388Run={},km3108BaseEnemy(1),state.player.hp===80&&a.alert>0&&b.alert>0)');
test('dead creature cannot attack','(a.dead=true,b.dead=true,km3108BaseEnemy(1),state.player.hp===100)');
console.log(pass+'/'+(pass+fail)+' PASS');process.exitCode=fail?1:0;
