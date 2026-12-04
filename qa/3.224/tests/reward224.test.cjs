const {test}=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm');
const { loadSource, createGameContext } = require('../../legacy-regression/game-source.cjs');
const html = loadSource(__dirname);
const start=html.indexOf('function km325ShowReward(r){'),end=html.indexOf('// 3.25 — Görev ilerlemesi',start);
assert(start>=0&&end>start);
function render(r){const elements={modal:{},modalBody:{},km325RewardOk:{},km334Lv:{}};for(const e of Object.values(elements))e.classList={add(){},remove(){}};
const c=createGameContext(html, {$:id=>elements[id],state:{paused:false},km325RewardShown:[],km325RewardOpen:false,km334LvTimer:0,km325RewardTimer:0,clearTimeout(){},setTimeout(){return 1},itemdefs:{g1:{icon:'X',name:'Zırh'}},km330Head:()=>'',km330DrawNpc(){},km330Countdown(){},closeModal(){},window:{},Date});
vm.runInContext(html.slice(start,end),c);c.km325ShowReward(r);return elements.modalBody.innerHTML;}
const base={id:'lv335-10',kind:'side',npc:'Seviye ödülü',title:'Seviye 10 ödülü',coin:300,xp:0,mat:8,items:['g1'],levelBefore:10,levelAfter:10,powerBefore:127,powerAfter:127};
test('zero XP is not presented as an earned reward',()=>{assert.doesNotMatch(render(base),/<small>XP<\/small>/);});
test('level reward subtitle does not repeat generic heading',()=>{assert.match(render(base),/<p class="sub">Seviye 10 ödülü<\/p>/);});
test('nonzero quest XP, NPC, title and other reward cards remain',()=>{const s=render({...base,id:'quest-a',kind:'sidequest',npc:'Bilge Işın',title:'Görev',xp:12});assert.match(s,/<b>\+12<\/b><small>XP<\/small>/);assert.match(s,/Bilge Işın • Görev/);assert.match(s,/<b>\+300<\/b><small>ALTIN<\/small>/);assert.match(s,/<b>Zırh<\/b><small>EŞYA<\/small>/);});
