// UI-only helpers. Existing validity rules are the source of the star count.
const KM_GEAR_ART=__ASSETS__;
const KM_GEAR_STAR_NAMES=['','Beyaz','Turuncu','Kırmızı','Yeşil','Çok renkli'];
const KM_GEAR_STAR_COLORS=['','#fff','#ff9a45','#ff4d59','#59e47a','#fff'];
function kmGearStar(n){return Number.isInteger(n)&&n>=1&&n<=5?{name:KM_GEAR_STAR_NAMES[n],color:KM_GEAR_STAR_COLORS[n],rainbow:n===5}:null}
function kmGearStarAttr(d){const n=km3164Star(d);return kmGearStar(n)?'data-km-s="'+n+'"':''}
function kmGearPips(d){
 const n=km3164Star(d);return n?'<span class="km-star-pips" aria-label="'+n+' yıldız">'+n+'★</span>':'';
}
function kmGearNewIcon(d){
 const tier=Number(d?.tier)||1;
 if(tier<1||tier>10||!d?.slot)return null;
 let key=d.slot;
 if(key==='weapon'){
  const kind=(km357Key(d)||'').replace(/2$/,'');
  if(!['sword','bow','staff'].includes(kind))return null;
  key='weapon-'+kind;
 }
 const family=state.gender==='f'?'kadin':tier<=5?'sade':'islemeli';
 const src=KM_GEAR_ART[family+'-'+key];
 return src?'<img class="km357icon km-star-art" data-gear-look="'+family+'" src="'+src+'" alt="">':null;
}
