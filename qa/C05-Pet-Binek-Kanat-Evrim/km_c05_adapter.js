// C05 İZOLE ADAY: pet / binek / kanat EVRİM BECERİLERİ ve evrim yolu.
// C04 adayının üstüne kurulur. Seviye, maliyet, evrim kapısı ve kayıt (petLv, mountLv, look134) DEĞİŞMEZ; yeni kayıt alanı yoktur.
// Beceriler mevcut evreden türetilir (km30Stage): Evre 2/4/6/8/10 = Sv 11/31/51/71/91. Evreye ulaşmak için mevcut evrim
// kapısı (Sv10, 30, 50, 70, 90 → öz) zaten geçilmiş olmalıdır; yani beceri ayrıca satın alınmaz, ödenmiş evrimin karşılığıdır.
// Etkiler gerçek savaş/istatistik işlevlerine sarıcıyla bağlanır: km334PetDmg, km334PetCd (pet tick), km334MountMul,
// km334MountHp (baseStats), km3134Bonus (baseStats) ve deal() içindeki boss çarpanı (tek çapa). Tüm oranlar ADAY.
// Kung Fu Saga yalnız sistem mantığı referansıdır; beceri adları ve görünüm özgündür.
const KMC05=Object.freeze({
 stages:Object.freeze([2,4,6,8,10]),
 pet:Object.freeze([
  Object.freeze({st:2,n:'Kor Pençe',d:'Tilki hasarı +%5',dmg:.05}),
  Object.freeze({st:4,n:'Çevik Ruh',d:'Saldırı aralığı −0,1 sn',cd:.1}),
  Object.freeze({st:6,n:'Ruh Sıçraması',d:'Tilki hasarı +%8',dmg:.08}),
  Object.freeze({st:8,n:'Sezgi',d:'Saldırı aralığı −0,1 sn',cd:.1}),
  Object.freeze({st:10,n:'Dokuz Kuyruk',d:'Tilki hasarı +%10',dmg:.10})]),
 mount:Object.freeze([
  Object.freeze({st:2,n:'Ay Adımı',d:'Binekli hız +%3',spd:.03}),
  Object.freeze({st:4,n:'Gümüş Boynuz',d:'Binek canı +%10',hp:.10}),
  Object.freeze({st:6,n:'Rüzgâr Yelesi',d:'Binekli hız +%3',spd:.03}),
  Object.freeze({st:8,n:'Ay Kalkanı',d:'Binek canı +%15',hp:.15}),
  Object.freeze({st:10,n:'Dolunay',d:'Binekli hız +%4 · binek canı +%10',spd:.04,hp:.10})]),
 wing:Object.freeze([
  Object.freeze({st:2,n:'Tüy Zırhı',d:'Kanat savunması +%10',def:.10}),
  Object.freeze({st:4,n:'Gök Vuruşu',d:'Kanat saldırısı +%10',atk:.10}),
  Object.freeze({st:6,n:'Bulut Örtüsü',d:'Kanat canı +%15',hp:.15}),
  Object.freeze({st:8,n:'Mühür Darbesi II',d:'Mühür Darbesi boss hasarı %5 → %8',boss:.03}),
  Object.freeze({st:10,n:'Gök Mührü',d:'Kanat saldırı, savunma ve canı +%10',atk:.10,def:.10,hp:.10})]),
 cdFloor:2.0
});
function kmC05Lv(v){return Number.isSafeInteger(v)&&v>=1?Math.min(100,v):1;}
// Evre: mevcut km30Stage ile aynı (1..10). Evre ≥ 2 ancak Sv10 evrim kapısı ödenince oluşur (km334PetUp/km3134Change zaten zorlar).
function kmC05Stage(lv){return km30Stage(kmC05Lv(lv))+1;}
function kmC05WingLv(w=state){try{const d=km3134San(w.look134);if(!d.wing||w.level<KM3134_W[d.wing].lv)return 0;return d.wings[d.wing]||0;}catch(err){return 0;}}
function kmC05LvOf(kind,w=state){if(kind==='pet')return w.petOpen?kmC05Lv(w.petLv||1):0;if(kind==='mount')return w.mountOpen?kmC05Lv(w.mountLv||1):0;return kmC05WingLv(w);}
function kmC05Skills(kind,w=state){const lv=kmC05LvOf(kind,w),st=lv?kmC05Stage(lv):0;return KMC05[kind].map(s=>({...s,on:lv>0&&st>=s.st,lv:(s.st-1)*10+1}));}
function kmC05Sum(kind,key,w=state){return kmC05Skills(kind,w).filter(s=>s.on).reduce((a,s)=>a+(s[key]||0),0);}
function kmC05Mul(kind,key,w=state){return kmC05Skills(kind,w).filter(s=>s.on&&s[key]).reduce((a,s)=>a*(1+s[key]),1);}
// ---------- Motor bağlantıları ----------
const kmC05PetDmgBase=km334PetDmg;
km334PetDmg=function(){const b=kmC05PetDmgBase();try{return Math.round(b*kmC05Mul('pet','dmg'));}catch(err){return b;}};
const kmC05PetCdBase=km334PetCd;
km334PetCd=function(){const b=kmC05PetCdBase();try{const r=kmC05Sum('pet','cd');return r?Math.max(KMC05.cdFloor,Math.round((b-r)*100)/100):b;}catch(err){return b;}};
const kmC05MountMulBase=km334MountMul;
km334MountMul=function(){const b=kmC05MountMulBase();try{return Math.round((b+kmC05Sum('mount','spd'))*1000)/1000;}catch(err){return b;}};
const kmC05MountHpBase=km334MountHp;
km334MountHp=function(c){const b=kmC05MountHpBase(c);try{return Math.round(b*kmC05Mul('mount','hp'));}catch(err){return b;}};
const kmC05WingBase=km3134Bonus;
km3134Bonus=function(w=state){const b=kmC05WingBase(w);try{if(!b||!(b.atk||b.def||b.hp))return b;return {atk:Math.round(b.atk*kmC05Mul('wing','atk',w)),def:Math.round(b.def*kmC05Mul('wing','def',w)),hp:Math.round(b.hp*kmC05Mul('wing','hp',w))};}catch(err){return b;}};
// deal(): mevcut Mühür Darbesi (takılı kanat Sv5, boss ×1,05) çapası bu işlevi çağırır.
function kmC05BossMul(w=state){try{return Math.round((1.05+kmC05Sum('wing','boss',w))*1000)/1000;}catch(err){return 1.05;}}
// ---------- Evrim yolu ----------
function kmC05Gate(kind,w=state){
 const lv=kmC05LvOf(kind,w);if(!lv)return null;const next=Math.ceil(lv/10)*10;if(lv>=100)return {done:true,lv};
 const g=next===lv?lv:next,ess=km30Gate(g),key=km30EssKey(kind),have=km29MatSan(w.mat29)[key];
 return {lv,gate:g,ess,key,name:KM29_MAT[key],have,stageNext:kmC05Stage(g+1),skillNext:KMC05[kind].find(s=>s.st>kmC05Stage(lv))||null,reqSv:5*(g+1)};
}
function kmC05Sources(kind){
 const key=km30EssKey(kind),o=[];
 try{if(typeof KM27!=='undefined')o.push('Boss B2 ganimeti: aile malzemesi %35 (C02)');}catch(err){}
 try{if(window.kmC03){o.push('Günlük 20 tur sandıkları: seçmeli malzeme (C03)');o.push('Aylık giriş: seçmeli malzeme (C03)');const it=kmC03.KMC03.shop.find(s=>s.mat===key);if(it)o.push('Dükkân: '+it.n+' · '+it.day+'/gün'+(it.week?' · '+it.week+'/hafta':'')+' (C03)');}}catch(err){}
 return o;
}
// ---------- Arayüz ----------
function kmC05Fmt(x){return String(x).replace('.',',');}
function kmC05Html(kind){
 const sk=kmC05Skills(kind),lv=kmC05LvOf(kind),g=kmC05Gate(kind),src=kmC05Sources(kind),title=kind==='pet'?'Ruh Tilkisi':kind==='mount'?'Ay Işığı Geyiği':'Takılı kanat';
 let eff='';
 if(kind==='pet'&&lv)eff=`Hasar ${km334PetDmg()} · aralık ${kmC05Fmt(km334PetCd())} sn (beceriyle, gerçek)`;
 if(kind==='mount'&&lv)eff=`Binekli hız +%${Math.round((km334MountMul()-1)*100)} · binek canı +${km334MountHp(classes[state.classId])} (beceriyle, gerçek)`;
 if(kind==='wing'){const b=km3134Bonus();eff=lv?`Kanat: SAL +${b.atk} · SAV +${b.def} · CAN +${b.hp}${km3157Skill()?' · boss ×'+kmC05Fmt(kmC05BossMul()):''} (beceriyle, gerçek)`:'Takılı ve açık kanat yok'; }
 let h=`<div class="kmc05" data-kmc05="${kind}"><div class="km3127label">EVRİM BECERİLERİ · ${title}${lv?' · Sv '+lv+' · Evre '+kmC05Stage(lv):''}</div><p class="kmc05eff" data-kmc05eff="${kind}">${eff||'Kilitli'}</p>`;
 h+=sk.map(s=>`<article class="kmc05card km3131card" data-kmc05skill="${kind}:${s.st}" data-state="${s.on?'on':'locked'}"><i>${s.on?'✦':'🔒'}</i><div><b>Evre ${s.st} · ${s.n}</b><small>${s.d} · Sv ${s.lv}</small></div></article>`).join('');
 if(g&&!g.done)h+=`<div class="kmc05gate" data-kmc05gate="${kind}"><b>Sonraki evrim kapısı: Sv ${g.gate} → ${g.gate+1}</b><small>${g.ess} ${g.name} · elde ${g.have}${g.reqSv?' · karakter Sv '+g.reqSv:''}${g.skillNext?' · açılacak: '+g.skillNext.n:''}</small>${src.length?`<ul>${src.map(x=>`<li>${x}</li>`).join('')}</ul>`:''}</div>`;
 else if(g&&g.done)h+=`<div class="kmc05gate" data-kmc05gate="${kind}"><b>Evrim tamam (Sv 100)</b></div>`;
 h+=`<p class="km3126note">Beceriler ayrıca satın alınmaz; mevcut evrim kapısı geçilince açılır ve seviye düşmediği sürece kalıcıdır. Oranlar ADAY.</p></div>`;
 return h;
}
function kmC05Insert(kind){
 try{const body=$('modalBody');if(!body||!state.classId)return;const old=body.querySelector('.kmc05');if(old)old.remove();
  const box=document.createElement('div');box.innerHTML=kmC05Html(kind);const el=box.firstElementChild;
  // Oyuna dön (#km3122Back) düğmesinin hemen üstüne; yoksa ekranın sonuna.
  const back=body.querySelector('#km3122Back');if(back&&back.parentNode)back.parentNode.insertBefore(el,back);else (body.querySelector('section')||body).appendChild(el);}catch(err){}
}
const kmC05CompBase=km3129Comp;
km3129Comp=function(kind){const r=kmC05CompBase(kind);if(kind==='pet'||kind==='mount')kmC05Insert(kind);return r;};
const kmC05WingUIBase=km3134UI;
km3134UI=function(kind){const r=kmC05WingUIBase(kind);if(kind==='wing')kmC05Insert('wing');return r;};
window.kmC05={KMC05,stage:kmC05Stage,skills:kmC05Skills,lvOf:kmC05LvOf,bossMul:kmC05BossMul,gate:kmC05Gate,sources:kmC05Sources,html:kmC05Html,
 base:{petDmg:kmC05PetDmgBase,petCd:kmC05PetCdBase,mountMul:kmC05MountMulBase,mountHp:kmC05MountHpBase,wing:kmC05WingBase}};
(function(){const st=document.createElement('style');st.id='kmc05css';st.textContent=`#modalBody .kmc05{display:block;min-width:0;margin:10px 0}#modalBody .kmc05card{display:flex;align-items:center;gap:8px;padding:8px 9px;margin:5px 0;background:#1b2c37;border-left:3px solid var(--edge);border-radius:5px;min-width:0;min-height:44px}#modalBody .kmc05card>div{flex:1;min-width:0}#modalBody .kmc05card b{display:block;font-size:13px;overflow-wrap:anywhere}#modalBody .kmc05card small{display:block;font-size:11px;color:#cbd6da;overflow-wrap:anywhere}#modalBody .kmc05card i{font-style:normal;font-size:18px}#modalBody .kmc05card[data-state="locked"]{opacity:.62}#modalBody .kmc05card[data-state="on"]{outline:2px solid var(--accent)}#modalBody .kmc05eff{font-size:12px;margin:4px 0;color:var(--accent);overflow-wrap:anywhere}#modalBody .kmc05gate{padding:8px 9px;border-radius:6px;background:#22343f;color:#e8edf0;margin:6px 0;min-width:0}#modalBody .kmc05gate b{display:block;font-size:13px}#modalBody .kmc05gate small{display:block;font-size:11px;color:#cbd6da;overflow-wrap:anywhere}#modalBody .kmc05gate ul{margin:4px 0 0 16px;padding:0;font-size:11px;color:#cbd6da}`;document.head.appendChild(st);})();
