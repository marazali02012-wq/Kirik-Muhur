// C05b İZOLE ADAY: pet ekipmanı (ayrı çanta, geliştirme, yıldız, füzyon, ayrıştırma), binek ekipmanı + Ay Kristali,
// pet / binek / kanat AKTİF becerileri ve VIP haftalık Çiftlik Kartı kotası. C05 adayının üstüne kurulur.
// Kayıt anahtarı DEĞİŞMEZ; kayıt nesnesine tek ek alan `cmp505` yazılır (kmC05bSan ile süzülür). İnsan ekipmanıyla karışmaz.
// Değerler ADAY; sim/sim_c05b.py ile güç, hasar ve altın etkisi ölçülür. Kung Fu Saga yalnız sistem mantığı referansıdır;
// adlar, görünüm ve değerler özgündür. VIP yalnız sunucuda doğrulanır (km27Vip); çevrim dışı yerel mod VIP0'dır.
const KMC05B=Object.freeze({
 rar:Object.freeze(['Sade','Yeşil','Mavi','Mor']),
 pet:Object.freeze([
  Object.freeze({id:'horn',n:'Ay Boynuzu',t:'Boynuz',k:'pdmg',b:Object.freeze([.01,.015,.02,.025]),open:1}),
  Object.freeze({id:'fang',n:'Kor Dişi',t:'Diş',k:'pdmg',b:Object.freeze([.01,.015,.02,.025]),open:1}),
  Object.freeze({id:'eye',n:'Sezgi Gözü',t:'Göz',k:'atk',b:Object.freeze([.003,.005,.007,.01]),open:10}),
  Object.freeze({id:'claw',n:'Gölge Pençesi',t:'Pençe',k:'pdmg',b:Object.freeze([.01,.015,.02,.025]),open:20}),
  Object.freeze({id:'armor',n:'Pul Zırhı',t:'Zırh',k:'hp',b:Object.freeze([.006,.01,.014,.02]),open:30})]),
 lvMax:10,stMax:3,lvStep:.05,stStep:.15,invCap:40,
 // Ayrıştırma: Yaban Özü = taban[r]·(1+yıldız) + ⌊sv/2⌋
 dis:Object.freeze([1,2,3,5]),
 mount:Object.freeze([
  Object.freeze({id:'saddle',n:'Gece Eyeri',k:'hp',p:.002,open:1}),
  Object.freeze({id:'bridle',n:'Gümüş Dizgin',k:'def',p:.003,open:10}),
  Object.freeze({id:'shoe',n:'Ay Nalı',k:'atk',p:.0012,open:20}),
  Object.freeze({id:'harness',n:'Rüzgâr Koşumu',k:'hp',p:.002,open:30})]),
 mLvMax:20,
 // Boss zaferi (km3107Grant, yalnız boss koşusu): pet eşyası ve Ay Kristali şansı.
 drop:Object.freeze({gear:.25,cry:.4}),
 // Nadirlik ağırlıkları karakter seviyesine göre [Sade,Yeşil,Mavi,Mor]
 rw:Object.freeze([Object.freeze({sv:1,w:Object.freeze([60,30,10,0])}),Object.freeze({sv:100,w:Object.freeze([30,40,25,5])}),Object.freeze({sv:300,w:Object.freeze([10,35,40,15])})]),
 shop:Object.freeze([Object.freeze({id:'box',n:'Yaban Hediye Kutusu',u:6,day:1,week:5}),Object.freeze({id:'cry',n:'Ay Kristali',u:2,day:3,week:15})]),
 // Aktif beceriler (oyun saati, sn). Açılış: yoldaş Sv 20 (Evre 3), kanat Sv 20.
 act:Object.freeze({
  pet:Object.freeze({n:'Tilki Fırtınası',lv:20,cd:12,r:120,max:3,m:.6,d:'12 sn’de bir: tilki vuruşu çevredeki en çok 3 düşmana %60 sıçrar'}),
  mount:Object.freeze({n:'Geyik Hücumu',lv:20,cd:15,m:1.5,d:'15 sn’de bir: binekten inerken ilk vuruş ×1,5'}),
  wing:Object.freeze({n:'Gök Pençesi',lv:20,cd:20,m:1.4,d:'20 sn’de bir: boss vuruşu ×1,4'})}),
 // VIP haftalık Çiftlik Kartı eki (C04 haftalık 2 kotasına eklenir). VIP0..10. sim/sim_c05b.py ile seçildi (ADAY).
 vipFarmWeek:Object.freeze([0,0,0,0,1,1,2,2,3,3,3])
});
const KMC05B_PET_IDS=KMC05B.pet.map(s=>s.id),KMC05B_M_IDS=KMC05B.mount.map(s=>s.id);
function kmC05bInt(v,a,b,d){return Number.isSafeInteger(v)&&v>=a&&v<=b?v:d;}
function kmC05bFresh(){return {v:1,last:0,seq:0,inv:[],eq:{},mt:{saddle:0,bridle:0,shoe:0,harness:0},ess:0,cry:0,buy:{day:-1,wk:-1,d:{box:0,cry:0},w:{box:0,cry:0}}};}
// Katı süzgeç: bilinmeyen alan atılır; eşyalar tekil kimlikle, takılı kimlikler çantadaki aynı yuvalı eşyaya bağlı olmalıdır.
function kmC05bSan(raw){
 const f=kmC05bFresh();if(!raw||typeof raw!=='object'||Array.isArray(raw))return f;
 f.last=kmC05bInt(raw.last,0,Number.MAX_SAFE_INTEGER,0);f.seq=kmC05bInt(raw.seq,0,1e9,0);
 const seen=new Set();
 for(const it of Array.isArray(raw.inv)?raw.inv:[]){
  if(f.inv.length>=KMC05B.invCap)break;if(!it||typeof it!=='object')continue;
  const u=kmC05bInt(it.u,1,1e9,0);if(!u||seen.has(u)||!KMC05B_PET_IDS.includes(it.s))continue;
  seen.add(u);f.inv.push({u,s:it.s,r:kmC05bInt(it.r,0,3,0),st:kmC05bInt(it.st,0,KMC05B.stMax,0),lv:kmC05bInt(it.lv,0,KMC05B.lvMax,0)});f.seq=Math.max(f.seq,u);
 }
 for(const s of KMC05B_PET_IDS){const u=raw.eq?.[s];const it=f.inv.find(i=>i.u===u);if(it&&it.s===s)f.eq[s]=u;}
 for(const s of KMC05B_M_IDS)f.mt[s]=kmC05bInt(raw.mt?.[s],0,KMC05B.mLvMax,0);
 f.ess=kmC05bInt(raw.ess,0,99999,0);f.cry=kmC05bInt(raw.cry,0,9999,0);
 const b=raw.buy||{};f.buy.day=kmC05bInt(b.day,-1,1e8,-1);f.buy.wk=kmC05bInt(b.wk,-1,1e8,-1);
 for(const it of KMC05B.shop){f.buy.d[it.id]=kmC05bInt(b.d?.[it.id],0,99,0);f.buy.w[it.id]=kmC05bInt(b.w?.[it.id],0,99,0);}
 return f;
}
function kmC05bX(w=state){return kmC05bSan(w&&w.cmp505);}
// ---------- Değerler ----------
function kmC05bSlot(id){return KMC05B.pet.find(s=>s.id===id);}
function kmC05bVal(it){const s=kmC05bSlot(it.s);return s.b[it.r]*(1+KMC05B.lvStep*it.lv)*(1+KMC05B.stStep*it.st);}
function kmC05bPetOpen(s,w=state){return !!w.petOpen&&(w.petLv||1)>=kmC05bSlot(s).open;}
function kmC05bMOpen(id,w=state){const s=KMC05B.mount.find(m=>m.id===id);return !!w.mountOpen&&(w.mountLv||1)>=s.open;}
// Toplam oranlar: pdmg (tilki hasarı), atk / hp / def (karakterin sınıf+seviye temeline oran)
function kmC05bSum(w=state){
 const x=kmC05bX(w),o={pdmg:0,atk:0,hp:0,def:0};
 for(const s of KMC05B.pet){const u=x.eq[s.id];const it=x.inv.find(i=>i.u===u);if(it&&kmC05bPetOpen(s.id,w))o[s.k]+=kmC05bVal(it);}
 for(const m of KMC05B.mount)if(kmC05bMOpen(m.id,w))o[m.k]+=m.p*x.mt[m.id];
 for(const k in o)o[k]=Math.round(o[k]*10000)/10000;return o;
}
function kmC05bLevelBase(c,w=state){const l=Math.max(1,w.level||1);return {atk:c.attack+(l-1)*3,hp:c.hp+(l-1)*19,def:c.def+(l-1)};}
// ---------- Motor bağlantıları ----------
const kmC05bCompBase=km337CompStats;
km337CompStats=function(p,c){const r=kmC05bCompBase(p,c);try{const s=kmC05bSum(),b=kmC05bLevelBase(c);p.attack+=Math.round(b.atk*s.atk);p.maxHp+=Math.round(b.hp*s.hp);p.def+=Math.round(b.def*s.def);}catch(err){}return r;};
const kmC05bPetDmgBase=km334PetDmg;
km334PetDmg=function(){const b=kmC05bPetDmgBase();try{const s=kmC05bSum();return s.pdmg?Math.round(b*(1+s.pdmg)):b;}catch(err){return b;}};
// Aktif beceri saati: yalnız oyun akarken (tick duraklatmada çalışmaz) ilerler; bekleme süreleri kayda yazılmaz.
let kmC05bClock=0;const kmC05bReady={pet:-Infinity,mount:-Infinity,wing:-Infinity};
const kmC05bTickBase=tick;
tick=function(dt){if(state.mode==='game'&&!state.paused&&Number.isFinite(dt)&&dt>0)kmC05bClock+=dt;return kmC05bTickBase(dt);};
function kmC05bActOn(kind,w=state){const a=KMC05B.act[kind];try{return kmC05LvOf(kind,w)>=a.lv;}catch(err){return false;}}
function kmC05bActLeft(kind){return Math.max(0,Math.round((kmC05bReady[kind]-kmC05bClock)*10)/10);}
function kmC05bFire(kind){if(!kmC05bActOn(kind)||kmC05bClock<kmC05bReady[kind])return false;kmC05bReady[kind]=kmC05bClock+KMC05B.act[kind].cd;return true;}
// Tilki Fırtınası: pet vuruşu sonrası (km335PetExtra). Ana hedef dışındaki yakın düşmanlara sıçrar.
const kmC05bPetExtraBase=km335PetExtra;
km335PetExtra=function(t,n){
 const r=kmC05bPetExtraBase(t,n);
 try{if(t&&Number.isFinite(n)&&n>0&&typeof km192CombatAllowed==='function'&&km192CombatAllowed()){const a=KMC05B.act.pet;const near=state.enemies.filter(e=>!e.dead&&e!==t&&dist(e,t)<a.r);if(near.length&&kmC05bFire('pet')){const m=Math.max(1,Math.round(n*a.m));for(const e of near.sort((x,y)=>dist(x,t)-dist(y,t)).slice(0,a.max)){if(e.dead)continue;e.hp=Math.max(0,e.hp-m);effect(e.x,e.y-25,'-'+m,'#ffcf6a');if(e.hp<=0)killEnemy(e);}effect(t.x,t.y-52,a.n.toUpperCase(),'#ffcf6a',12);}}}catch(err){}
 return r;
};
// Geyik Hücumu ve Gök Pençesi: deal() sarıcısı. Binekteyken (deal içindeki km336Fight inmeden önce) ilk vuruş; boss vuruşu.
const kmC05bDealBase=deal;
deal=function(e,mult=1){
 let m=mult,fx=null;
 try{if(e&&!e.dead&&Number.isFinite(mult)&&mult>0&&km192CombatAllowed()){
  if(km336Riding()&&kmC05bFire('mount')){m*=KMC05B.act.mount.m;fx='mount';}
  if(e.boss&&kmC05bFire('wing')){m*=KMC05B.act.wing.m;fx=fx?'both':'wing';}
 }}catch(err){m=mult;fx=null;}
 const r=kmC05bDealBase(e,m);
 try{if(r&&fx){if(fx!=='wing')effect(e.x,e.y-58,KMC05B.act.mount.n.toUpperCase(),'#9fe6ff',12);if(fx!=='mount')effect(e.x,e.y-70,KMC05B.act.wing.n.toUpperCase(),'#ffe08a',12);}}catch(err){}
 return r;
};
// ---------- Kaynak: boss zaferi ----------
function kmC05bRoll(sv,u){const t=[...KMC05B.rw].reverse().find(x=>sv>=x.sv).w,sum=t.reduce((a,b)=>a+b,0);let v=u*sum;for(let i=0;i<t.length;i++){if(v<t[i])return i;v-=t[i];}return 0;}
function kmC05bMake(x,sv,u1,u2){const s=KMC05B_PET_IDS[Math.min(KMC05B_PET_IDS.length-1,Math.floor(u1*KMC05B_PET_IDS.length))],r=kmC05bRoll(sv,u2);x.seq++;return {u:x.seq,s,r,st:0,lv:0};}
// Çanta doluysa eşya Yaban Özü'ne çevrilir (kayıp yok).
function kmC05bAddItem(x,it){if(x.inv.length<KMC05B.invCap){x.inv.push(it);return {it};}const e=KMC05B.dis[it.r];x.ess=Math.min(99999,x.ess+e);return {it,ess:e};}
function kmC05bIsBoss(def){return !!def&&(!!def.bz||['boss','individual','elite'].includes(def.kind));}
const kmC05bGrantBase=km3107Grant;
km3107Grant=function(run,rand=km27Rand){
 const r=kmC05bGrantBase(run);
 try{if(r&&run&&run.snapshot&&run.snapshot.classId&&kmC05bIsBoss(run.def)){
  const w=run.snapshot,x=kmC05bX(w),sv=kmC05bInt(w.level,1,500,1),o={};
  if(w.petOpen&&rand()<KMC05B.drop.gear){const g=kmC05bAddItem(x,kmC05bMake(x,sv,rand(),rand()));o.gear=g.it;if(g.ess)o.ess=g.ess;}
  if(w.mountOpen&&rand()<KMC05B.drop.cry){x.cry=Math.min(9999,x.cry+1);o.cry=1;}
  if(o.gear||o.cry){w.cmp505=x;r.cmp505=o;}
 }}catch(err){}
 return r;
};
// ---------- Kayıt (katı kayıt başarısızsa son işlenmiş hâle dönülür) ----------
let kmC05bCommitted=null;
const kmC05bSaveBase=save;
save=function(checkpoint=false,world=null,strict=false){
 const src=world||state;const r=kmC05bSaveBase(checkpoint,world,strict);
 try{if(r&&src)kmC05bCommitted=JSON.stringify(src.cmp505??null);else if(strict&&!r&&src&&kmC05bCommitted!==null)src.cmp505=JSON.parse(kmC05bCommitted);}catch(err){}
 return r;
};
function kmC05bReadyUI(){return state.mode==='game'&&!!state.classId&&!km388Run&&!km390Entering&&!km325SaveBlocked&&state.player.hp>0;}
function kmC05bBlocked(now=Date.now()){let b=false;try{b=km3132Blocked(state,now);}catch(err){b=false;}return b||now<kmC05bX().last;}
function kmC05bUnit(){return kmC03Unit(kmC03Sv(state));}
// İşlem: (altın) → cmp505 değişikliği → katı kayıt; kayıt olmazsa altın, malzeme ve cmp505 geri alınır.
function kmC05bDo(o,now=Date.now()){
 if(!kmC05bReadyUI())return {ok:false,why:'busy'};if(kmC05bBlocked(now))return {ok:false,why:'clock'};
 const old={coins:state.coins,materials:state.materials,cmp505:JSON.parse(JSON.stringify(state.cmp505??null))};
 const x=kmC05bX();const why=o.check?o.check(x):null;if(why)return {ok:false,why};
 if(o.gold){const plan=km213WalletPlan(state,o.route||'companion',o.gold,0);if(!plan)return {ok:false,why:'funds'};if(!km213WalletApply(state,plan))return {ok:false,why:'wallet'};}
 const out=o.mut(x)||{};x.last=Math.max(x.last,now);state.cmp505=x;
 if(!save(false,null,true)){Object.assign(state,old);return {ok:false,why:'save'};}
 try{baseStats();syncUI();}catch(err){}
 return {ok:true,...(o.out||{}),...out};
}
function kmC05bFind(x,u){return x.inv.find(i=>i.u===u)||null;}
function kmC05bIsEq(x,u){return Object.values(x.eq).includes(u);}
function kmC05bEquip(u){return kmC05bDo({check:x=>{const it=kmC05bFind(x,u);if(!it)return 'input';if(!kmC05bPetOpen(it.s))return 'locked';if(x.eq[it.s]===u)return 'same';return null;},mut:x=>{const it=kmC05bFind(x,u);x.eq[it.s]=u;return {slot:it.s};}});}
function kmC05bUnequip(slot){return kmC05bDo({check:x=>!x.eq[slot]?'input':null,mut:x=>{delete x.eq[slot];return {slot};}});}
function kmC05bEnhCost(it){return {gold:(1+it.lv)*kmC05bUnit(),ess:1+Math.floor(it.lv/4)};}
function kmC05bEnhance(u){
 const x0=kmC05bX(),it0=kmC05bFind(x0,u);if(!it0)return {ok:false,why:'input'};const c=kmC05bEnhCost(it0);
 return kmC05bDo({gold:c.gold,check:x=>{const it=kmC05bFind(x,u);if(!it)return 'input';if(it.lv>=KMC05B.lvMax)return 'max';if(x.ess<c.ess)return 'ess';if(state.coins<c.gold)return 'funds';return null;},
  mut:x=>{const it=kmC05bFind(x,u);it.lv++;x.ess-=c.ess;return {lv:it.lv};},out:{gold:c.gold,ess:c.ess}});
}
// Yıldız füzyonu: aynı yuva + nadirlik + yıldızdan 3 eşya → en yüksek seviyeli olan +1 yıldız; diğer ikisi tükenir.
// Nadirlik füzyonu: aynı yuva + nadirlikte 3★ üç eşya → bir üst nadirlik 0★ (seviye korunur). Takılı eşya yalnız ana eşya olabilir.
function kmC05bFuseGroup(x,u){
 const a=kmC05bFind(x,u);if(!a)return {why:'input'};const up=a.st>=KMC05B.stMax;if(up&&a.r>=3)return {why:'max'};
 const others=x.inv.filter(i=>i.u!==u&&i.s===a.s&&i.r===a.r&&i.st===a.st&&!kmC05bIsEq(x,i.u)).sort((p,q)=>p.lv-q.lv);
 if(others.length<2)return {why:'need'};return {a,use:others.slice(0,2),up};
}
function kmC05bFuse(u){
 return kmC05bDo({check:x=>kmC05bFuseGroup(x,u).why||null,
  mut:x=>{const g=kmC05bFuseGroup(x,u),lv=Math.max(g.a.lv,...g.use.map(i=>i.lv));const ids=new Set(g.use.map(i=>i.u));x.inv=x.inv.filter(i=>!ids.has(i.u));const a=kmC05bFind(x,u);
   if(g.up){a.r++;a.st=0;}else a.st++;a.lv=lv;return {r:a.r,st:a.st,lv:a.lv,used:[...ids]};}});
}
function kmC05bDisVal(it){return KMC05B.dis[it.r]*(1+it.st)+Math.floor(it.lv/2);}
function kmC05bDismantle(u){
 return kmC05bDo({check:x=>{const it=kmC05bFind(x,u);if(!it)return 'input';if(kmC05bIsEq(x,u))return 'equipped';return null;},
  mut:x=>{const it=kmC05bFind(x,u),e=kmC05bDisVal(it);x.inv=x.inv.filter(i=>i.u!==u);x.ess=Math.min(99999,x.ess+e);return {ess:e};}});
}
function kmC05bMCost(lv){return {gold:(1+Math.floor(lv/2))*kmC05bUnit(),cry:1+Math.floor(lv/5)};}
function kmC05bMUp(id){
 if(!KMC05B_M_IDS.includes(id))return {ok:false,why:'input'};const c=kmC05bMCost(kmC05bX().mt[id]);
 return kmC05bDo({gold:c.gold,check:x=>{if(!kmC05bMOpen(id))return 'locked';if(x.mt[id]>=KMC05B.mLvMax)return 'max';if(x.cry<c.cry)return 'cry';if(state.coins<c.gold)return 'funds';return null;},
  mut:x=>{x.mt[id]++;x.cry-=c.cry;return {lv:x.mt[id]};},out:{gold:c.gold,cry:c.cry}});
}
function kmC05bShopLeft(it,x,day,wk){const d=x.buy.day===day?x.buy.d[it.id]:0,w=x.buy.wk===wk?x.buy.w[it.id]:0;return {d:Math.max(0,it.day-d),w:Math.max(0,it.week-w)};}
function kmC05bPrice(it){return it.u*kmC05bUnit();}
function kmC05bBuy(id,now=Date.now(),rand=km27Rand){
 const it=KMC05B.shop.find(s=>s.id===id);if(!it)return {ok:false,why:'input'};const day=km3101Day(now),wk=km3131Week(day),price=kmC05bPrice(it);
 return kmC05bDo({gold:price,route:'shop',check:x=>{const l=kmC05bShopLeft(it,x,day,wk);if(l.d<1||l.w<1)return 'quota';if(id==='box'&&!state.petOpen)return 'locked';if(id==='cry'&&!state.mountOpen)return 'locked';if(id==='cry'&&x.cry>=9999)return 'full';if(state.coins<price)return 'funds';return null;},
  mut:x=>{if(x.buy.day!==day){x.buy.day=day;for(const s of KMC05B.shop)x.buy.d[s.id]=0;}if(x.buy.wk!==wk){x.buy.wk=wk;for(const s of KMC05B.shop)x.buy.w[s.id]=0;}x.buy.d[id]++;x.buy.w[id]++;
   if(id==='cry'){x.cry++;return {cry:1};}const g=kmC05bAddItem(x,kmC05bMake(x,kmC03Sv(state),rand(),rand()));return {gear:g.it,ess:g.ess||0};},out:{id,gold:price}},now);
}
// ---------- VIP haftalık Çiftlik Kartı (C04 kmC04ShopLeft yeniden atanır; kmC04Buy ve arayüz bunu adıyla çağırır) ----------
const kmC05bShopLeftBase=kmC04ShopLeft;
kmC04ShopLeft=function(it,x,day,wk,vip=kmC04Vip()){
 const r=kmC05bShopLeftBase(it,x,day,wk,vip);
 try{if(it&&it.id==='farm'&&it.week){const v=kmC05bInt(vip,0,10,0),cap=it.week+KMC05B.vipFarmWeek[v],w=x.buy.wk===wk?x.buy.w[it.id]:0;r.w=Math.max(0,cap-w);r.wCap=cap;}}catch(err){}
 return r;
};
// ---------- Arayüz ----------
const KMC05B_WHY={busy:'Önce açık savaşı veya pencereyi bitir.',clock:'Cihaz saati geri alınmış; işlem beklemede.',funds:'Altın yetersiz.',wallet:'Kaynak kaydı geçersiz.',save:'Kayıt yazılamadı; işlem geri alındı.',input:'Geçersiz seçim.',locked:'Yuva henüz kilitli.',same:'Zaten takılı.',max:'En yüksek seviyede.',ess:'Yaban Özü yetersiz.',cry:'Ay Kristali yetersiz.',need:'Füzyon için aynı türden 2 eşya daha gerekir.',equipped:'Takılı eşya ayrıştırılamaz.',quota:'Kota doldu.',full:'Sınır dolu.'};
function kmC05bMsg(r,ok){try{notify(r.ok?ok:(KMC05B_WHY[r.why]||'İşlem yapılamadı'));}catch(err){}}
function kmC05bPct(v){return '%'+String(Math.round(v*1000)/10).replace('.',',');}
function kmC05bStat(s,v){return s.k==='pdmg'?'Tilki hasarı +'+kmC05bPct(v):s.k==='atk'?'Saldırı +'+kmC05bPct(v):s.k==='hp'?'Can +'+kmC05bPct(v):'Savunma +'+kmC05bPct(v);}
function kmC05bItemTxt(it){const s=kmC05bSlot(it.s);return `${KMC05B.rar[it.r]} ${s.n} ${'★'.repeat(it.st)}${it.st<KMC05B.stMax?'☆'.repeat(KMC05B.stMax-it.st):''} +${it.lv}`;}
function kmC05bActHtml(kind){const a=KMC05B.act[kind],on=kmC05bActOn(kind),left=kmC05bActLeft(kind);return `<article class="kmc05card km3131card" data-kmc05bact="${kind}" data-state="${on?'on':'locked'}"><i>${on?'⚡':'🔒'}</i><div><b>Aktif · ${a.n}</b><small>${a.d}${on?(left?' · hazır olmasına '+String(left).replace('.',',')+' sn':' · hazır'):' · Sv '+a.lv+' gerekir'}</small></div></article>`;}
function kmC05bPetHtml(){
 const x=kmC05bX(),u=kmC05bUnit(),s=kmC05bSum(),day=km3101Day(Date.now()),wk=km3131Week(day);
 let h=`<div class="kmc05b" data-kmc05b="pet"><div class="km3127label">TİLKİ EKİPMANI · Yaban Özü ${x.ess} · çanta ${x.inv.length}/${KMC05B.invCap}</div><p class="kmc05eff" data-kmc05beff="pet">Ekipman: tilki hasarı +${kmC05bPct(s.pdmg)} · saldırı +${kmC05bPct(s.atk)} · can +${kmC05bPct(s.hp)}</p>`;
 h+=kmC05bActHtml('pet');
 h+=KMC05B.pet.map(sl=>{const it=kmC05bFind(x,x.eq[sl.id]),open=kmC05bPetOpen(sl.id);let btn='';
  if(it){const c=kmC05bEnhCost(it);btn=it.lv<KMC05B.lvMax?`<button data-kmc05benh="${it.u}" ${x.ess<c.ess||state.coins<c.gold?'disabled':''}>GELİŞTİR</button>`:'';
   return `<article class="kmc05card km3131card" data-kmc05bslot="${sl.id}" data-state="on"><i>◈</i><div><b>${sl.t} · ${kmC05bItemTxt(it)}</b><small>${kmC05bStat(sl,kmC05bVal(it))}${it.lv<KMC05B.lvMax?' · geliştir: ◆ '+kmC03Fmt(c.gold)+' + '+c.ess+' öz':' · en yüksek'}</small></div><span class="kmc05bbtns">${btn}<button data-kmc05boff="${sl.id}">ÇIKAR</button></span></article>`;}
  return `<article class="kmc05card km3131card" data-kmc05bslot="${sl.id}" data-state="${open?'empty':'locked'}"><i>${open?'○':'🔒'}</i><div><b>${sl.t} · boş</b><small>${open?'Çantadan bir '+sl.t.toLowerCase()+' tak':'Tilki Sv '+sl.open+' gerekir'}</small></div></article>`;}).join('');
 const bag=[...x.inv].filter(i=>!kmC05bIsEq(x,i.u)).sort((a,b)=>KMC05B_PET_IDS.indexOf(a.s)-KMC05B_PET_IDS.indexOf(b.s)||b.r-a.r||b.st-a.st||b.lv-a.lv);
 h+=`<div class="km3127label">YABAN ÇANTASI (insan ekipmanından ayrı)</div>`;
 h+=bag.length?bag.map(it=>{const sl=kmC05bSlot(it.s),fg=kmC05bFuseGroup(x,it.u);return `<article class="kmc05card km3131card" data-kmc05bitem="${it.u}" data-state="bag"><div><b>${kmC05bItemTxt(it)}</b><small>${kmC05bStat(sl,kmC05bVal(it))} · ayrıştır: ${kmC05bDisVal(it)} öz</small></div><span class="kmc05bbtns"><button data-kmc05bon="${it.u}" ${kmC05bPetOpen(it.s)?'':'disabled'}>TAK</button><button data-kmc05bfuse="${it.u}" ${fg.why?'disabled':''}>FÜZYON</button><button data-kmc05bdis="${it.u}">AYRIŞTIR</button></span></article>`;}).join(''):`<p class="km3126note">Çanta boş. Kaynak: boss zaferi (%${Math.round(KMC05B.drop.gear*100)}) ve Yaban Hediye Kutusu.</p>`;
 const it=KMC05B.shop[0],l=kmC05bShopLeft(it,x,day,wk),p=kmC05bPrice(it),why=l.d<1?'Günlük kota doldu':l.w<1?'Haftalık kota doldu':p>state.coins?'Kaynak yetersiz':'';
 h+=`<article class="kmc05card km3131card" data-kmc05bshop="box"><div><b>${it.n}</b><small>◆ ${kmC03Fmt(p)} altın · bugün ${l.d}/${it.day} · hafta ${l.w}/${it.week} · rastgele 1 tilki eşyası</small>${why?`<em>${why}</em>`:''}</div><button data-kmc05bbuy="box" ${why?'disabled':''}>AL</button></article>`;
 h+=`<p class="km3126note">Füzyon: aynı yuva, nadirlik ve yıldızdan 3 eşya → +1 yıldız; 3★ üçlü → üst nadirlik. Değerler ADAY. Birim ${u} altın (Sv'ye bağlı).</p></div>`;
 return h;
}
function kmC05bMountHtml(){
 const x=kmC05bX(),s=kmC05bSum(),day=km3101Day(Date.now()),wk=km3131Week(day);
 let h=`<div class="kmc05b" data-kmc05b="mount"><div class="km3127label">GEYİK EKİPMANI · Ay Kristali ${x.cry}</div><p class="kmc05eff" data-kmc05beff="mount">Ekipman: saldırı +${kmC05bPct(s.atk)} · can +${kmC05bPct(s.hp)} · savunma +${kmC05bPct(s.def)} (tilki dahil toplam)</p>`;
 h+=kmC05bActHtml('mount');
 h+=KMC05B.mount.map(m=>{const lv=x.mt[m.id],open=kmC05bMOpen(m.id),c=kmC05bMCost(lv),k=m.k==='hp'?'Can':m.k==='def'?'Savunma':'Saldırı';
  return `<article class="kmc05card km3131card" data-kmc05bm="${m.id}" data-state="${open?'on':'locked'}"><i>${open?'◈':'🔒'}</i><div><b>${m.n} +${lv}</b><small>${k} +${kmC05bPct(m.p*lv)}${open?(lv<KMC05B.mLvMax?' · geliştir: ◆ '+kmC03Fmt(c.gold)+' + '+c.cry+' kristal':' · en yüksek'):' · Geyik Sv '+m.open+' gerekir'}</small></div>${open&&lv<KMC05B.mLvMax?`<button data-kmc05bmup="${m.id}" ${x.cry<c.cry||state.coins<c.gold?'disabled':''}>GELİŞTİR</button>`:''}</article>`;}).join('');
 const it=KMC05B.shop[1],l=kmC05bShopLeft(it,x,day,wk),p=kmC05bPrice(it),why=l.d<1?'Günlük kota doldu':l.w<1?'Haftalık kota doldu':p>state.coins?'Kaynak yetersiz':'';
 h+=`<article class="kmc05card km3131card" data-kmc05bshop="cry"><div><b>${it.n}</b><small>◆ ${kmC03Fmt(p)} altın · bugün ${l.d}/${it.day} · hafta ${l.w}/${it.week} · boss zaferi %${Math.round(KMC05B.drop.cry*100)}</small>${why?`<em>${why}</em>`:''}</div><button data-kmc05bbuy="cry" ${why?'disabled':''}>AL</button></article>`;
 h+=`<p class="km3126note">Yuvalar Geyik Sv 1/10/20/30'da açılır. Geliştirme başarısızlık içermez. Değerler ADAY.</p></div>`;
 return h;
}
function kmC05bBind(kind){
 const re=()=>{try{km3129Comp(kind);}catch(err){}};
 const on=(sel,fn)=>{for(const b of document.querySelectorAll('#modalBody '+sel))b.onclick=()=>{fn(b);re();};};
 on('[data-kmc05benh]',b=>kmC05bMsg(kmC05bEnhance(+b.dataset.kmc05benh),'Eşya geliştirildi'));
 on('[data-kmc05boff]',b=>kmC05bMsg(kmC05bUnequip(b.dataset.kmc05boff),'Eşya çıkarıldı'));
 on('[data-kmc05bon]',b=>kmC05bMsg(kmC05bEquip(+b.dataset.kmc05bon),'Eşya takıldı'));
 on('[data-kmc05bfuse]',b=>kmC05bMsg(kmC05bFuse(+b.dataset.kmc05bfuse),'Füzyon tamam'));
 on('[data-kmc05bdis]',b=>kmC05bMsg(kmC05bDismantle(+b.dataset.kmc05bdis),'Ayrıştırıldı'));
 on('[data-kmc05bmup]',b=>kmC05bMsg(kmC05bMUp(b.dataset.kmc05bmup),'Binek ekipmanı geliştirildi'));
 on('[data-kmc05bbuy]',b=>kmC05bMsg(kmC05bBuy(b.dataset.kmc05bbuy),'Satın alındı'));
}
function kmC05bInsert(kind){
 try{const body=$('modalBody');if(!body||!state.classId)return;const old=body.querySelector('.kmc05b');if(old)old.remove();
  const box=document.createElement('div');box.innerHTML=kind==='pet'?kmC05bPetHtml():kind==='mount'?kmC05bMountHtml():`<div class="kmc05b" data-kmc05b="wing">${kmC05bActHtml('wing')}</div>`;const el=box.firstElementChild;
  const back=body.querySelector('#km3122Back');if(back&&back.parentNode)back.parentNode.insertBefore(el,back);else (body.querySelector('section')||body).appendChild(el);
  if(kind!=='wing')kmC05bBind(kind);}catch(err){}
}
const kmC05bCompUIBase=km3129Comp;
km3129Comp=function(kind){const r=kmC05bCompUIBase(kind);if(kind==='pet'||kind==='mount')kmC05bInsert(kind);return r;};
const kmC05bWingUIBase=km3134UI;
km3134UI=function(kind){const r=kmC05bWingUIBase(kind);if(kind==='wing')kmC05bInsert('wing');return r;};
try{if(window.kmC04&&!Object.isFrozen(window.kmC04))window.kmC04.shopLeft=kmC04ShopLeft;}catch(err){}
window.kmC05b={KMC05B,san:kmC05bSan,x:kmC05bX,sum:kmC05bSum,val:kmC05bVal,equip:kmC05bEquip,unequip:kmC05bUnequip,enhance:kmC05bEnhance,enhCost:kmC05bEnhCost,fuse:kmC05bFuse,dismantle:kmC05bDismantle,disVal:kmC05bDisVal,mUp:kmC05bMUp,mCost:kmC05bMCost,buy:kmC05bBuy,price:kmC05bPrice,shopLeft:kmC05bShopLeft,
 actOn:kmC05bActOn,actLeft:kmC05bActLeft,clock:()=>kmC05bClock,roll:kmC05bRoll,html:{pet:kmC05bPetHtml,mount:kmC05bMountHtml},
 base:{comp:kmC05bCompBase,petDmg:kmC05bPetDmgBase,petExtra:kmC05bPetExtraBase,deal:kmC05bDealBase,grant:kmC05bGrantBase,shopLeft:kmC05bShopLeftBase,tick:kmC05bTickBase}};
(function(){const st=document.createElement('style');st.id='kmc05bcss';st.textContent=`#modalBody .kmc05b{display:block;min-width:0;margin:10px 0}#modalBody .kmc05b .kmc05card button{min-height:40px;min-width:44px;padding:4px 8px;font-size:11px;flex:none}#modalBody .kmc05b .kmc05card em{display:block;font-size:11px;color:#ffb3a1;font-style:normal}#modalBody .kmc05b .kmc05card{flex-wrap:wrap}#modalBody .kmc05bbtns{display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-end;flex-basis:100%}#modalBody .kmc05card[data-state="empty"]{opacity:.8}#modalBody .kmc05card[data-state="bag"]{border-left-color:#7f9bb0}#modalBody .kmc05b button:disabled{opacity:.55;color:#e8edf0;background:#33434d}`;document.head.appendChild(st);})();
