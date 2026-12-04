/* G01 cosmetic assets only. No modifications to game mechanics or control event handlers. */
(() => {
const arts=__ARTS__;
const map={
 C01:'#characterBtn,#km3144Role',C02:'#bagBtn,#gotoBag,#km324Bag,#km3162Bag,[data-km364page=bag]',C03:'[data-km364page=depot],#km364Store',
 C04:'#km365ForgeBtn,#km3162Forge,#km3166Forge',C05:'[data-gpage=gems],[data-km3128plan=gems]',C06:'#km3158Fuse,#km3162Do',
 C07:'#skillsBtn,#km324Skill',C08:'#questsBtn,#km324Quest,#km3131Quest,[data-km364filter=quest]',C09:'[data-km364page=mail]',
 C10:'#km3124EventBtn,#km3139ToEvent',C11:'#mapBtn,#km324World',C12:'#km3114DungeonBoss,#km3127GoBoss,#km3131Boss,#km3158Boss,#km3149Boss,#km3151Boss',
 C13:'#km3114DungeonTower,#km3106GoTower,#km3146Tower,#km3158Tower',C14:'#km3132GateDungeon,#km3139XP,#km3114HubBack',
 C15:'#utilPet,#petBtn,#km329PetT,#km334PetUp',C16:'#utilMount,#mountBtn,#km329MountT,#km334MountUp',
 C17:'#km3143Wing,#km3144WingTab',C18:'#km3146FromTower,#km3144Growth,#gotoProgress',
 D01:'.km-g01-atk',D02:'.km-g01-def',D03:'#hpText,.km-g01-hp',D04:'.km215attributes span:first-child',
 D07:'.km215attributes span:nth-child(2)',D08:'.km364power,.km324status>div:first-child',
 D09:'#resGold',D10:'#resDust,.km-g01-dust',D11:'.km-g01-gem',D12:'.km200locked',D13:'#toast',D14:'#km325RewardOk,#km3166Claim'
};
let scheduled=false;
function art(id){return arts[id]||''}
function injectIcon(o,key){
 if(o.dataset.kmg01===key||o.closest('.km-g01-3d')) return;
 if(o.id==='resGold'||o.id==='resDust'||o.id==='hpText'||o.id==='toast'||o.classList.contains('km364stats')){
  o.style.setProperty('--km-g01-mini','url("'+art(key)+'")');o.dataset.kmg01=key;return;
 }
 const i=new Image();i.src=art(key);i.alt='';i.className='km-g01-icon';i.decoding='async';
 o.prepend(i);o.dataset.kmg01=key;
}
function update(){
 scheduled=false;
 for(const [key,selector] of Object.entries(map))for(const el of document.querySelectorAll(selector)){
  if(el.closest('#modalBody')||['characterBtn','bagBtn','skillsBtn','questsBtn','mapBtn','km365ForgeBtn','utilPet','utilMount','petBtn','mountBtn','resGold','resDust','hpText','toast','km3124EventBtn'].includes(el.id))injectIcon(el,key);
 }
}
function queue(){if(scheduled)return;scheduled=true;requestAnimationFrame(update)}
const css=document.createElement('style');
css.id='km-g01-art';
css.textContent=__CSS__;
document.head.append(css);
const modal=document.getElementById('modalBody');
if(modal)new MutationObserver(queue).observe(modal,{childList:true,subtree:true});
queue();
})();
