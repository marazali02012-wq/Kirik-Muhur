// C03 — Ekonomi ve etkinlik (İZOLE ADAY). Mevcut sistemler (KM3131 aktiflik/haftalık giriş, KM122 av emirleri,
// km205 takvim, Uçan Ayakkabı, boss hakları) yeniden yazılmaz; yalnız sarmalanır ve yanlarına yeni kayıt eklenir.
// Bütün sayılar ADAY: qa/C03-Ekonomi-Etkinlik/RAPOR.md "Açık parametreler" (O-C03-*) kullanıcı onayı bekler.
// Para, ücretli VIP, şans kutusu ve ödeme yok. VIP yalnız sunucuda doğrulanır; yerel mod km27Vip()=0 kullanır.
const KMC03=Object.freeze({
 v:1,d20Lv:15,rounds:20,chestAt:Object.freeze([5,10,15,20]),reroll:2,
 // Tur türleri: gerçek oyun sayacına bağlı (km3131Count, km213WalletApply). cap = günde en çok tur.
 kinds:Object.freeze({
  hunt:Object.freeze({n:'Yaratık avla',goal:8,cap:7,icon:'⚔'}),
  boss:Object.freeze({n:'Boss veya zindan zaferi',goal:1,cap:3,icon:'♛'}),
  smelt:Object.freeze({n:'Ekipman erit',goal:1,cap:4,icon:'♨'}),
  forge:Object.freeze({n:'Ekipman yuvası yükselt',goal:1,cap:4,icon:'⚒'}),
  gem:Object.freeze({n:'Mücevher işle',goal:1,cap:3,icon:'◆'}),
  comp:Object.freeze({n:'Yoldaş geliştir',goal:1,cap:3,icon:'✧'}),
  fusion:Object.freeze({n:'Ekipman füzyonu',goal:1,cap:2,icon:'✦'})}),
 // Altın birimi u = 50 + ⌊Sv/5⌋: ölçülen av altını öldürme başına seviyeden bağımsız (~8), bu yüzden Sv·k ödül yüksek Sv'de tabanı
 // geçiyordu (sim: 90. gün %90). Hedef: C03 altını düzenli oyuncu taban gelirinin ~%10–15'i.
 unit:Object.freeze({base:50,per:5}),roundGold:0.5,roundXp:0.06,  // tur: altın ⌊u/2⌋, XP = 95·Sv·0.06 (E08 PLAN §4 taslağı)
 chestDust:Object.freeze([10,15,20,30]),chestMat:Object.freeze([1,1,1,2]),
 actPer:5,actMs:Object.freeze([25,50,75,100]),actGold:Object.freeze([1,2,2,3]),actDust:Object.freeze([5,8,10,15]),
 login7:Object.freeze([[1,0,5],[2,0,5],[2,0,8],[3,1,8],[3,0,10],[4,0,12],[6,2,15]]), // [altın·u, seçmeli malzeme, toz]
 month:Object.freeze([[3,2,10,0],[7,4,15,1],[14,6,20,1],[21,8,25,1],[28,12,40,2]]), // [gün, altın·u, toz, seçmeli malzeme]
 recDays:2,recPct:50,                 // kaçırılan tur: son 2 gün, ödülün %50'si (yalnız altın+XP; sandık/malzeme yok)
 shop:Object.freeze([
  Object.freeze({id:'stone_g',mat:'upgrade_stone',n:'Geliştirme Taşı',gold:8,dust:0,day:5,week:0}),
  Object.freeze({id:'stone_d',mat:'upgrade_stone',n:'Geliştirme Taşı (toz takası)',gold:0,dust:2,day:3,week:0}),
  Object.freeze({id:'wing',mat:'wing_essence',n:'Kanat Özü',gold:30,dust:0,day:1,week:5}),
  Object.freeze({id:'pet',mat:'pet_evo',n:'Tilki Evrim Özü',gold:30,dust:0,day:1,week:5}),
  Object.freeze({id:'mount',mat:'mount_evo',n:'Geyik Evrim Özü',gold:30,dust:0,day:1,week:5}),
  Object.freeze({id:'fly',mat:'fly',n:'Uçan Ayakkabı',gold:1,dust:0,day:3,week:0})]),
 // Model: VIP avantajı yalnız sunucu yetkisiyle uygulanır (yerel VIP0). Ödeme/satış yok; değerler ADAY.
 vip:Object.freeze({shopStoneDay:[0,0,0,1,1,1,2,2,2,3,3],recPct:[50,50,55,55,60,60,65,65,70,70,75]})
});
const KMC03_MATS=['upgrade_stone','wing_essence','pet_evo','mount_evo'];
let kmC03Committed=null;

function kmC03Int(v,lo,hi,d=lo){return Number.isSafeInteger(v)&&v>=lo&&v<=hi?v:d;}
function kmC03Day(now=Date.now()){return km3101Day(now);}
function kmC03Month(day){const t=new Date(day*86400000);return t.getUTCFullYear()*100+t.getUTCMonth()+1;}
function kmC03Vip(){return typeof km27Vip==='function'?kmC03Int(km27Vip(),0,10,0):0;}
function kmC03Sv(w=state){return kmC03Int(w.level,1,500,1);}
function kmC03Unit(sv){return KMC03.unit.base+Math.floor(kmC03Int(sv,1,500,1)/KMC03.unit.per);}
// Malzeme yalnız tüketicisi açıksa dağıtılır (handoff: "tüketicisi olmayan malzemeyi dağıtma").
function kmC03MatOpen(k,w=state){
 if(k==='upgrade_stone')return KM332_SLOT_ORDER.some(s=>km209GemGear(w,s));
 if(k==='wing_essence')return Object.keys(KM3134_W).some(id=>km207WingReady(w,id));
 if(k==='pet_evo')return !!w.petOpen;if(k==='mount_evo')return !!w.mountOpen;return false;
}
function kmC03Eligible(kind,w=state){
 if(kind==='hunt'||kind==='boss'||kind==='smelt')return true;
 if(kind==='forge')return KM332_SLOT_ORDER.some(s=>km209GemGear(w,s));
 if(kind==='gem')return km209GemOpen(w);
 if(kind==='comp')return !!(w.petOpen||w.mountOpen);
 if(kind==='fusion')return w===state&&km3162Open();
 return false;
}
function kmC03Seed(w,day){let h=2166136261>>>0;const s=String(w.classId||'')+'|'+String(w.heroName||'')+'|'+day;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)>>>0;}return h;}
function kmC03Rng(a){return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296;};}
// Aynı tür art arda gelmez; her tür günde en çok cap kez. Kapasite yetmezse liste kısalır (sahte tur yok).
function kmC03Fit(c,m,last){let s=0;for(const [k,v] of Object.entries(c))s+=Math.min(v,k===last?Math.floor(m/2):Math.ceil(m/2));return s>=m;}
function kmC03Plan(w,day){
 const left={};for(const [k,d] of Object.entries(KMC03.kinds))if(kmC03Eligible(k,w))left[k]=d.cap;
 let n=Math.min(KMC03.rounds,Object.values(left).reduce((a,b)=>a+b,0));while(n>0&&!kmC03Fit(left,n,null))n--;
 const u=kmC03Rng(kmC03Seed(w,day)),out=[];
 for(let i=0;i<n;i++){
  const prev=out[i-1],rem=n-i-1,opts=Object.keys(left).filter(k=>left[k]>0&&k!==prev&&kmC03Fit({...left,[k]:left[k]-1},rem,k));if(!opts.length)break;
  const sum=opts.reduce((a,k)=>a+left[k],0);let r=u()*sum,pick=opts[opts.length-1];for(const k of opts){r-=left[k];if(r<0){pick=k;break;}}
  out.push(pick);left[pick]--;
 }
 return out;
}
function kmC03Fresh(day){return {v:1,first:day,last:0,d20from:-1,d20:{day:-1,list:[],i:0,p:0,re:0,chest:[0,0,0,0]},act:{day:-1,pts:0,got:[0,0,0,0]},hist:[],rec:[],l7:{n:0,last:-1},mon:{m:kmC03Month(day),days:[],got:[0,0,0,0,0]},shop:{day:-1,week:-1,buy:{}}};}
function kmC03San(raw,now=Date.now()){
 const day=kmC03Day(now),o=kmC03Fresh(day);if(!raw||typeof raw!=='object'||Array.isArray(raw))return o;
 const K=Object.keys(KMC03.kinds),flags=(a,n)=>Array.from({length:n},(_,i)=>Array.isArray(a)&&a[i]===1?1:0);
 o.first=kmC03Int(raw.first,0,day,day);o.last=kmC03Int(raw.last,0,Number.MAX_SAFE_INTEGER,0);o.d20from=kmC03Int(raw.d20from,-1,day,-1);
 const d=raw.d20||{};if(Number.isSafeInteger(d.day)&&Array.isArray(d.list)&&d.list.length<=KMC03.rounds&&d.list.every(k=>K.includes(k))&&d.list.every((k,i)=>i===0||d.list[i-1]!==k)){
  o.d20={day:kmC03Int(d.day,0,day,-1),list:[...d.list],i:kmC03Int(d.i,0,d.list.length,0),p:0,re:kmC03Int(d.re,0,KMC03.reroll,0),chest:flags(d.chest,4)};
  const cur=o.d20.list[o.d20.i];o.d20.p=cur?kmC03Int(d.p,0,KMC03.kinds[cur].goal,0):0;
  o.d20.chest=o.d20.chest.map((f,j)=>f&&o.d20.i>=KMC03.chestAt[j]?1:0);
 }
 const a=raw.act||{};o.act={day:kmC03Int(a.day,-1,day,-1),pts:0,got:flags(a.got,4)};o.act.pts=Math.min(KMC03.actPer*o.d20.i,kmC03Int(a.pts,0,100,0));
 if(o.act.day!==o.d20.day){o.act={day:o.d20.day,pts:KMC03.actPer*o.d20.i,got:[0,0,0,0]};}
 o.act.got=o.act.got.map((f,j)=>f&&o.act.pts>=KMC03.actMs[j]?1:0);
 const seen=new Set();o.hist=(Array.isArray(raw.hist)?raw.hist:[]).filter(h=>h&&Number.isSafeInteger(h.day)&&h.day<day&&h.day>=0&&!seen.has(h.day)&&seen.add(h.day)).map(h=>({day:h.day,n:kmC03Int(h.n,0,KMC03.rounds,0),done:kmC03Int(h.done,0,KMC03.rounds,0),sv:kmC03Int(h.sv,1,500,1)})).map(h=>({...h,done:Math.min(h.done,h.n)})).slice(-7);
 const rs=new Set();o.rec=(Array.isArray(raw.rec)?raw.rec:[]).filter(x=>Number.isSafeInteger(x)&&x<day&&x>=0&&!rs.has(x)&&rs.add(x)).slice(-7);
 const l=raw.l7||{};o.l7={n:kmC03Int(l.n,0,7,0),last:kmC03Int(l.last,-1,day,-1)};if(o.l7.n===7&&o.l7.last<day)o.l7.n=0;
 const m=raw.mon||{},mk=kmC03Month(day);
 if(m.m===mk){const ds=new Set();o.mon={m:mk,days:(Array.isArray(m.days)?m.days:[]).filter(x=>Number.isSafeInteger(x)&&x<=day&&kmC03Month(x)===mk&&!ds.has(x)&&ds.add(x)).slice(-31),got:flags(m.got,5)};o.mon.got=o.mon.got.map((f,j)=>f&&o.mon.days.length>=KMC03.month[j][0]?1:0);}else o.mon={m:mk,days:[],got:[0,0,0,0,0]};
 const s=raw.shop||{},wk=km3131Week(day);o.shop={day,week:wk,buy:{}};
 for(const it of KMC03.shop){const b=s.buy?.[it.id];const dd=s.day===day?kmC03Int(b?.d,0,999,0):0,ww=s.week===wk?kmC03Int(b?.w,0,999,0):0;if(dd||ww)o.shop.buy[it.id]={d:dd,w:ww};}
 return o;
}
function kmC03Blocked(w=state,now=Date.now()){const e=w.eco303;return km3131Blocked(w,now)||(!!e&&Number.isSafeInteger(e.last)&&now<e.last);}
// Gün geçişi: dünkü 20 tur geçmişe yazılır (kaçırılanı geri kazanma bu kayda dayanır), yeni günün listesi tohumla kurulur.
function kmC03Roll(w=state,now=Date.now()){
 if(!w||!w.classId)return null;const day=kmC03Day(now);let e=kmC03San(w.eco303,now);
 if(kmC03Blocked(w,now))return e;
 if(e.d20.day>=0&&e.d20.day<day&&e.d20.list.length&&!e.hist.some(h=>h.day===e.d20.day))e.hist=[...e.hist,{day:e.d20.day,n:e.d20.list.length,done:e.d20.i,sv:kmC03Sv(w)}].slice(-7);
 const open=kmC03Sv(w)>=KMC03.d20Lv;if(open&&e.d20from<0)e.d20from=day;
 if(e.d20.day!==day){e.d20={day,list:open?kmC03Plan(w,day):[],i:0,p:0,re:0,chest:[0,0,0,0]};e.act={day,pts:0,got:[0,0,0,0]};}
 else if(open&&!e.d20.list.length){e.d20.list=kmC03Plan(w,day);}
 if(!e.mon.days.includes(day))e.mon.days=[...e.mon.days,day];
 e.last=Math.max(e.last,now);w.eco303=e;return e;
}
function kmC03Cur(e){return e.d20.list[e.d20.i]||null;}
// Gerçek olay bildirimi: av öldürmesi ve boss zaferi (km3131Count), cüzdan işlemleri (km213WalletApply).
function kmC03Note(w,kind,n=1,now=Date.now()){
 if(!w||!w.classId||kmC03Blocked(w,now))return false;const e=kmC03Roll(w,now);if(!e)return false;const k=kmC03Cur(e);if(k!==kind)return false;
 const g=KMC03.kinds[k].goal;if(e.d20.p>=g)return false;e.d20.p=Math.min(g,e.d20.p+n);w.eco303=e;return true;
}
const kmC03CountBase=km3131Count;
km3131Count=function(w,key,now=Date.now()){const r=kmC03CountBase(w,key,now);try{if(key==='hunt'||key==='boss')kmC03Note(w,key,1,now);}catch(err){}return r;};
const KMC03_ROUTE=Object.freeze({smelt:'smelt','smelt-batch':'smelt',forge:'forge','gem-craft':'gem',companion:'comp',fusion:'fusion'});
const kmC03ApplyBase=km213WalletApply;
km213WalletApply=function(w,plan){const r=kmC03ApplyBase(w,plan);try{if(r&&plan&&kmHasOwn(KMC03_ROUTE,plan.route))kmC03Note(w,KMC03_ROUTE[plan.route],1);}catch(err){}return r;};
// Kayıt: eco303 yalnız başarılı kayıtta kesinleşir; katı kayıt başarısızsa son kesin hâle döner (geri alınan işlem ilerleme bırakmaz).
const kmC03SaveBase=save;
save=function(checkpoint=false,world=null,strict=false){
 const src=world||state;let r;
 try{if(src&&src.classId)kmC03Roll(src);}catch(err){}
 r=kmC03SaveBase(checkpoint,world,strict);
 try{if(r&&src)kmC03Committed=JSON.stringify(src.eco303??null);else if(strict&&!r&&src&&kmC03Committed!==null)src.eco303=JSON.parse(kmC03Committed);}catch(err){}
 return r;
};
function kmC03Ready(){return state.mode==='game'&&!!state.classId&&!km388Run&&!km390Entering&&!km325SaveBlocked&&state.player.hp>0;}
// Ödül işlemi: cüzdan planı → uygula → kalıcı kayıt; kayıt olmazsa her alan geri alınır.
function kmC03Grant(o,now=Date.now()){
 if(!kmC03Ready())return {ok:false,why:'busy'};if(kmC03Blocked(state,now))return {ok:false,why:'clock'};if(!kmC03Roll(state,now))return {ok:false,why:'busy'};
 const old={coins:state.coins,materials:state.materials,level:state.level,xp:state.xp,xp132:state.xp132&&JSON.parse(JSON.stringify(state.xp132)),peri165:state.peri165?JSON.parse(JSON.stringify(state.peri165)):state.peri165,player:{...state.player},mat29:{...km29MatSan(state.mat29)},fly1010:state.fly1010,eco303:JSON.parse(JSON.stringify(state.eco303))};
 const gold=o.gold||0,dust=o.dust||0,spend=o.spend===true;
 if(gold||dust){const plan=km213WalletPlan(state,spend?'shop':'event-reward',gold,dust);if(!plan)return {ok:false,why:spend?'funds':'wallet'};if(!km213WalletApply(state,plan))return {ok:false,why:'wallet'};}
 if(o.mat){const m=km29MatSan(state.mat29);m[o.mat]=Math.min(9999,m[o.mat]+(o.matN||1));state.mat29=m;}
 if(o.fly)state.fly1010=km1010San(km1010Count(state)+o.fly);
 let x={xp:0,levels:0};if(o.xp>0){x=km3132Award(state,o.xp,'side',now);if(x.levels){baseStats();state.player.hp=state.player.maxHp;state.player.mp=state.player.maxMp;}}
 o.mut(state.eco303);
 if(!save(false,null,true)){Object.assign(state,old);return {ok:false,why:'save'};}
 const rows=[];if(gold&&!spend)rows.push(['◆','Altın',gold]);if(dust&&!spend)rows.push(['❖','Ruh tozu',dust]);if(x.xp)rows.push(['✦','XP',x.xp]);if(o.mat)rows.push(['✧',KM29_MAT[o.mat],o.matN||1]);if(o.fly)rows.push(['➶','Uçan Ayakkabı',o.fly]);
 try{km331Gain(rows);syncUI();}catch(err){}
 return {ok:true,gold,dust,xp:x.xp,mat:o.mat||null,matN:o.mat?(o.matN||1):0};
}
function kmC03RoundReward(sv){return {gold:Math.floor(kmC03Unit(sv)*KMC03.roundGold),xp:Math.max(1,Math.round(95*sv*KMC03.roundXp))};}
function kmC03Turn(now=Date.now()){
 if(kmC03Blocked(state,now))return {ok:false,why:'clock'};const e=kmC03Roll(state,now);if(!e)return {ok:false,why:'busy'};const k=kmC03Cur(e);if(!k)return {ok:false,why:e.d20.list.length?'done':'locked'};
 if(e.d20.p<KMC03.kinds[k].goal)return {ok:false,why:'progress'};
 const r=kmC03RoundReward(kmC03Sv());
 return kmC03Grant({gold:r.gold,xp:r.xp,mut:x=>{x.d20.i++;x.d20.p=0;x.act.pts=Math.min(100,x.act.pts+KMC03.actPer);}},now);
}
function kmC03Reroll(now=Date.now()){
 if(kmC03Blocked(state,now))return {ok:false,why:'clock'};const e=kmC03Roll(state,now);if(!e)return {ok:false,why:'busy'};const k=kmC03Cur(e);if(!k)return {ok:false,why:'done'};if(e.d20.re>=KMC03.reroll)return {ok:false,why:'limit'};if(e.d20.p>0)return {ok:false,why:'progress'};
 const used={};e.d20.list.forEach((x,i)=>{if(i!==e.d20.i)used[x]=(used[x]||0)+1;});const prev=e.d20.list[e.d20.i-1],next=e.d20.list[e.d20.i+1];
 const opts=Object.keys(KMC03.kinds).filter(x=>x!==k&&x!==prev&&x!==next&&kmC03Eligible(x)&&(used[x]||0)<KMC03.kinds[x].cap);if(!opts.length)return {ok:false,why:'none'};
 const pick=opts[kmC03Rng(kmC03Seed(state,e.d20.day)+e.d20.i*97+e.d20.re)()*opts.length|0];
 return kmC03Grant({mut:x=>{x.d20.list[x.d20.i]=pick;x.d20.re++;}},now);
}
function kmC03Choices(w=state){return KMC03_MATS.filter(k=>kmC03MatOpen(k,w));}
// Seçmeli sandık: oyuncu malzemeyi seçer; tüketicisi kapalı malzeme seçilemez, hiçbiri açık değilse yalnız toz verilir.
function kmC03Chest(j,mat,now=Date.now()){
 if(kmC03Blocked(state,now))return {ok:false,why:'clock'};const e=kmC03Roll(state,now);if(!e)return {ok:false,why:'busy'};if(!(j>=0&&j<4))return {ok:false,why:'input'};if(e.d20.chest[j])return {ok:false,why:'claimed'};if(e.d20.i<KMC03.chestAt[j])return {ok:false,why:'locked'};
 const ch=kmC03Choices();if(ch.length&&!ch.includes(mat))return {ok:false,why:'material'};
 return kmC03Grant({dust:KMC03.chestDust[j],mat:ch.length?mat:null,matN:KMC03.chestMat[j],mut:x=>{x.d20.chest[j]=1;}},now);
}
function kmC03Act(j,now=Date.now()){
 if(kmC03Blocked(state,now))return {ok:false,why:'clock'};const e=kmC03Roll(state,now);if(!e)return {ok:false,why:'busy'};if(!(j>=0&&j<4))return {ok:false,why:'input'};if(e.act.got[j])return {ok:false,why:'claimed'};if(e.act.pts<KMC03.actMs[j])return {ok:false,why:'locked'};
 const u=kmC03Unit(kmC03Sv());return kmC03Grant({gold:u*KMC03.actGold[j],dust:KMC03.actDust[j],mut:x=>{x.act.got[j]=1;}},now);
}
// 7 günlük giriş: her giriş günü bir adım (kaçırılan gün sıfırlamaz); 7. adımdan sonraki gün yeni döngü.
function kmC03Login7(mat,now=Date.now()){
 if(kmC03Blocked(state,now))return {ok:false,why:'clock'};const e=kmC03Roll(state,now);if(!e)return {ok:false,why:'busy'};const day=kmC03Day(now);if(e.l7.last===day)return {ok:false,why:'claimed'};
 const n=e.l7.n>=7?0:e.l7.n,[g,m,d]=KMC03.login7[n],ch=kmC03Choices();if(m&&ch.length&&!ch.includes(mat))return {ok:false,why:'material'};
 return kmC03Grant({gold:kmC03Unit(kmC03Sv())*g,dust:d,mat:m&&ch.length?mat:null,matN:m,mut:x=>{x.l7={n:n+1,last:day};}},now);
}
function kmC03MonthClaim(j,mat,now=Date.now()){
 if(kmC03Blocked(state,now))return {ok:false,why:'clock'};const e=kmC03Roll(state,now);if(!e)return {ok:false,why:'busy'};if(!(j>=0&&j<KMC03.month.length))return {ok:false,why:'input'};if(e.mon.got[j])return {ok:false,why:'claimed'};
 const [need,g,d,m]=KMC03.month[j];if(e.mon.days.length<need)return {ok:false,why:'locked'};const ch=kmC03Choices();if(m&&ch.length&&!ch.includes(mat))return {ok:false,why:'material'};
 return kmC03Grant({gold:kmC03Unit(kmC03Sv())*g,dust:d,mat:m&&ch.length?mat:null,matN:m,mut:x=>{x.mon.got[j]=1;}},now);
}
// Kaçırılan turlar: yalnız kayıtlı ya da hiç girilmemiş son 2 gün, 20 tur açıldıktan sonrası; altın+XP %50, malzeme/sandık yok.
function kmC03Missed(w=state,now=Date.now()){
 const e=kmC03San(w.eco303,now),day=kmC03Day(now),out=[];if(e.d20from<0)return out;
 for(let d=day-KMC03.recDays;d<day;d++){if(d<e.d20from||d<e.first||e.rec.includes(d))continue;const h=e.hist.find(x=>x.day===d),n=h?h.n:kmC03Plan(w,d).length,done=h?h.done:0;if(n-done>0)out.push({day:d,miss:n-done,sv:h?h.sv:kmC03Sv(w)});}
 return out;
}
function kmC03RecReward(m,vip=kmC03Vip()){const pct=KMC03.vip.recPct[vip]??KMC03.recPct,r=kmC03RoundReward(Math.min(m.sv,kmC03Sv()));return {gold:Math.floor(r.gold*m.miss*pct/100),xp:Math.floor(r.xp*m.miss*pct/100),pct};}
function kmC03Recover(day,now=Date.now()){
 if(kmC03Blocked(state,now))return {ok:false,why:'clock'};const m=kmC03Missed(state,now).find(x=>x.day===day);if(!m)return {ok:false,why:'none'};
 const r=kmC03RecReward(m);return kmC03Grant({gold:r.gold,xp:r.xp,mut:x=>{x.rec=[...x.rec,day].slice(-7);}},now);
}
function kmC03ShopLeft(it,e,vip=kmC03Vip()){const b=e.shop.buy[it.id]||{d:0,w:0},dayCap=it.day+(it.mat==='upgrade_stone'&&it.gold?KMC03.vip.shopStoneDay[vip]:0);return {d:Math.max(0,dayCap-b.d),w:it.week?Math.max(0,it.week-b.w):Infinity,dayCap};}
function kmC03Price(it,sv=kmC03Sv()){const u=kmC03Unit(sv);return {gold:it.gold*u,dust:it.dust*u};}
function kmC03Buy(id,now=Date.now()){
 const it=KMC03.shop.find(x=>x.id===id);if(!it)return {ok:false,why:'input'};if(kmC03Blocked(state,now))return {ok:false,why:'clock'};const e=kmC03Roll(state,now);if(!e)return {ok:false,why:'busy'};
 if(it.mat!=='fly'&&!kmC03MatOpen(it.mat))return {ok:false,why:'consumer'};if(it.mat==='fly'&&km1010Count(state)>=KM1010.cap)return {ok:false,why:'full'};
 const l=kmC03ShopLeft(it,e);if(l.d<1||l.w<1)return {ok:false,why:'quota'};const p=kmC03Price(it);
 return kmC03Grant({gold:p.gold,dust:p.dust,spend:true,mat:it.mat==='fly'?null:it.mat,fly:it.mat==='fly'?1:0,mut:x=>{const b=x.shop.buy[id]||{d:0,w:0};x.shop.buy[id]={d:b.d+1,w:b.w+1};}},now);
}
// Ödül merkezi: KM3131 hazır ödülleri (mevcut sistem, kendi km3131Claim yolu) + C03 kalemleri.
function kmC03Center(now=Date.now()){
 const e=kmC03Roll(state,now)||kmC03San(state.eco303,now),out=[];
 const k=kmC03Cur(e);if(k&&e.d20.p>=KMC03.kinds[k].goal)out.push({src:'d20',id:'turn',n:'20 tur · '+(e.d20.i+1)+'. tur teslimi',auto:true});
 KMC03.chestAt.forEach((at,j)=>{if(!e.d20.chest[j]&&e.d20.i>=at)out.push({src:'chest',id:j,n:at+'. tur sandığı',auto:false});});
 KMC03.actMs.forEach((ms,j)=>{if(!e.act.got[j]&&e.act.pts>=ms)out.push({src:'act',id:j,n:ms+' aktiflik',auto:true});});
 if(e.l7.last!==kmC03Day(now)){const n=e.l7.n>=7?0:e.l7.n;out.push({src:'l7',id:n,n:'7 günlük giriş · '+(n+1)+'. gün',auto:!KMC03.login7[n][1]||!kmC03Choices().length});}
 KMC03.month.forEach((m,j)=>{if(!e.mon.got[j]&&e.mon.days.length>=m[0])out.push({src:'mon',id:j,n:'Aylık giriş · '+m[0]+' gün',auto:!m[3]||!kmC03Choices().length});});
 for(const m of kmC03Missed(state,now))out.push({src:'rec',id:m.day,n:'Kaçırılan '+m.miss+' tur geri kazan',auto:false});
 return out;
}
function kmC03ClaimItem(x,mat,now=Date.now()){
 if(x.src==='d20')return kmC03Turn(now);if(x.src==='chest')return kmC03Chest(x.id,mat,now);if(x.src==='act')return kmC03Act(x.id,now);
 if(x.src==='l7')return kmC03Login7(mat,now);if(x.src==='mon')return kmC03MonthClaim(x.id,mat,now);if(x.src==='rec')return kmC03Recover(x.id,now);return {ok:false,why:'input'};
}
// Tümünü al: seçim isteyen sandık ve geri kazanma hariç; her kalem ayrı ve katı kayıtla.
function kmC03ClaimAll(now=Date.now()){let n=0,fail=0;for(let guard=0;guard<40;guard++){const x=kmC03Center(now).find(i=>i.auto);if(!x)break;const r=kmC03ClaimItem(x,null,now);if(r.ok)n++;else{fail++;break;}}return {ok:fail===0,n};}
// ---------- Arayüz ----------
const KMC03_WHY={busy:'Önce açık savaşı veya pencereyi bitir.',clock:'Cihaz saati geri alınmış; ödül beklemede.',funds:'Altın veya ruh tozu yetersiz.',wallet:'Kaynak kaydı geçersiz.',save:'Kayıt yazılamadı; işlem geri alındı.',progress:'Tur hedefi henüz tamamlanmadı.',done:'Bugünkü turlar bitti.',locked:'Henüz hazır değil.',limit:'Bugünkü değiştirme hakkı bitti.',none:'Uygun seçenek yok.',claimed:'Zaten alındı.',material:'Bu malzemenin kullanım alanı henüz açık değil.',consumer:'Kullanım alanı açık değil; satın alınamaz.',quota:'Kota doldu.',full:'Uçan Ayakkabı dolu.',input:'Geçersiz seçim.',km3131:'Ödül alınamadı.'};
function kmC03Msg(r,ok){try{notify(r.ok?ok:(KMC03_WHY[r.why]||'İşlem yapılamadı'));}catch(err){}}
function kmC03Fmt(n){return Number(n).toLocaleString('tr-TR');}
function kmC03Head(title,back){return `<div class="km3106head kmc03head"><h1>${title}</h1><button id="kmc03Back" aria-label="Geri">‹</button><button id="km3122Close" aria-label="Oyuna dön">×</button></div>`;}
function kmC03Open(html,back){const el=$('modal'),body=$('modalBody');el.classList.remove('hidden','km364open','km3106open');body.classList.remove('km364','km3106body','worldpanel','rewardPanel');state.paused=true;body.innerHTML=`<section class="kmc03" data-kmc03="${back[2]||''}">${html}</section>`;$('kmc03Back').onclick=()=>km3124Category(back[0],back[1]);$('km3122Close').onclick=closeModal;body.scrollTop=0;}
function kmC03MatPick(attr){const ch=kmC03Choices();if(!ch.length)return `<small class="kmc03note">Kullanım alanı açık malzeme yok; yalnız ruh tozu verilir.</small>`;return `<div class="kmc03pick">${ch.map((k,i)=>`<label><input type="radio" name="${attr}" value="${k}" ${i?'':'checked'}><span>${KM29_MAT[k]}</span></label>`).join('')}</div>`;}
function kmC03Picked(attr){const x=document.querySelector(`input[name="${attr}"]:checked`);return x?x.value:null;}
function kmC03D20UI(){
 const e=kmC03Roll(state)||kmC03San(state.eco303),sv=kmC03Sv(),r=kmC03RoundReward(sv),k=kmC03Cur(e),open=sv>=KMC03.d20Lv;
 let h=kmC03Head('Günlük 20 Tur')+`<div class="kmc03bar"><span>Tur <b>${e.d20.i}/${e.d20.list.length||KMC03.rounds}</b></span><span>Aktiflik <b>${e.act.pts}/100</b></span><span>Değiştir <b>${KMC03.reroll-e.d20.re}</b></span></div>`;
 if(!open)h+=`<div class="km3127notice"><b>Kilitli</b><p>Günlük 20 tur Sv ${KMC03.d20Lv}'te açılır.</p></div>`;
 else if(!k)h+=`<div class="km3127notice"><b>${e.d20.list.length?'Bugünkü turlar tamamlandı':'Uygun tur yok'}</b><p>Türkiye saatiyle 00.00'da yeni liste kurulur.</p></div>`;
 else{const d=KMC03.kinds[k],ready=e.d20.p>=d.goal;h+=`<article class="kmc03card km3131card kmc03cur" data-kind="${k}"><i>${d.icon}</i><div><b>${e.d20.i+1}. tur · ${d.n}</b><small>İlerleme ${e.d20.p}/${d.goal} · Ödül ◆ ${kmC03Fmt(r.gold)} · ✦ ${kmC03Fmt(r.xp)} XP · +${KMC03.actPer} aktiflik</small></div><button id="kmc03Turn" ${ready?'':'disabled'}>${ready?'TESLİM ET':'DEVAM'}</button></article><button class="outlined" id="kmc03Reroll" ${e.d20.re<KMC03.reroll&&e.d20.p===0?'':'disabled'}>TURU DEĞİŞTİR (${KMC03.reroll-e.d20.re})</button>`;}
 h+=`<div class="km3127label">SANDIKLAR · SEÇMELİ</div><div class="kmc03row">${KMC03.chestAt.map((at,j)=>{const st=e.d20.chest[j]?'claimed':e.d20.i>=at?'ready':'locked';return `<button class="kmc03chest" data-kmc03chest="${j}" data-state="${st}" ${st==='ready'?'':'disabled'}><b>${at}. tur</b><small>❖ ${KMC03.chestDust[j]} + ${KMC03.chestMat[j]} malzeme</small></button>`}).join('')}</div>${kmC03MatPick('kmc03mat')}`;
 h+=`<div class="km3127label">AKTİFLİK ÖDÜLLERİ</div><div class="kmc03row">${KMC03.actMs.map((ms,j)=>{const st=e.act.got[j]?'claimed':e.act.pts>=ms?'ready':'locked';return `<button class="kmc03act" data-kmc03act="${j}" data-state="${st}" ${st==='ready'?'':'disabled'}><b>${ms}</b><small>◆ ${kmC03Fmt(kmC03Unit(sv)*KMC03.actGold[j])} · ❖ ${KMC03.actDust[j]}</small></button>`}).join('')}</div>`;
 h+=`<div class="km3127label">BUGÜNÜN LİSTESİ</div><ol class="kmc03list">${e.d20.list.map((x,i)=>`<li data-state="${i<e.d20.i?'done':i===e.d20.i?'cur':'todo'}">${KMC03.kinds[x].icon} ${KMC03.kinds[x].n}</li>`).join('')}</ol><p class="km3126note">Tur yalnız gerçek oyun işlemiyle ilerler (av, zafer, eritme, yükseltme, mücevher, yoldaş, füzyon). Satın alınan ilerleme yoktur. Oranlar ADAY.</p>`;
 kmC03Open(h,['event',0,'d20']);
 const t=$('kmc03Turn');if(t)t.onclick=()=>{kmC03Msg(kmC03Turn(),'Tur teslim edildi');kmC03D20UI();};
 const rr=$('kmc03Reroll');if(rr)rr.onclick=()=>{kmC03Msg(kmC03Reroll(),'Tur değiştirildi');kmC03D20UI();};
 for(const b of document.querySelectorAll('[data-kmc03chest]'))b.onclick=()=>{kmC03Msg(kmC03Chest(+b.dataset.kmc03chest,kmC03Picked('kmc03mat')),'Sandık açıldı');kmC03D20UI();};
 for(const b of document.querySelectorAll('[data-kmc03act]'))b.onclick=()=>{kmC03Msg(kmC03Act(+b.dataset.kmc03act),'Aktiflik ödülü alındı');kmC03D20UI();};
}
function kmC03ShopUI(){
 const e=kmC03Roll(state)||kmC03San(state.eco303),vip=kmC03Vip();
 let h=kmC03Head('Dükkan')+`<div class="kmc03bar"><span>Altın <b>${kmC03Fmt(state.coins)}</b></span><span>Ruh tozu <b>${kmC03Fmt(state.materials)}</b></span><span>VIP <b>${vip}</b></span></div><div class="kmc03shop">`;
 for(const it of KMC03.shop){const l=kmC03ShopLeft(it,e,vip),p=kmC03Price(it),open=it.mat==='fly'||kmC03MatOpen(it.mat),have=it.mat==='fly'?km1010Count(state):km29MatSan(state.mat29)[it.mat];
  const why=!open?'Kullanım alanı kapalı':l.d<1?'Günlük kota doldu':l.w<1?'Haftalık kota doldu':(p.gold>state.coins||p.dust>state.materials)?'Kaynak yetersiz':'';
  h+=`<article class="kmc03card km3131card" data-kmc03shop="${it.id}" data-open="${open}"><div><b>${it.n}</b><small>${p.gold?'◆ '+kmC03Fmt(p.gold)+' altın':'❖ '+kmC03Fmt(p.dust)+' ruh tozu'} · Elde ${have} · Kalan bugün ${Math.min(l.d,l.dayCap)}/${l.dayCap}${it.week?' · hafta '+l.w+'/'+it.week:''}</small>${why?`<em>${why}</em>`:''}</div><button data-kmc03buy="${it.id}" ${why?'disabled':''}>AL</button></article>`;}
 h+=`</div><p class="km3126note">Yalnız oyun içi altın ve ruh tozuyla. Gerçek para, şans kutusu ve VIP satışı yoktur. VIP kotası yalnız sunucu yetkisiyle uygulanır; yerel mod VIP 0. Kotalar Türkiye saatiyle 00.00 ve pazartesi yenilenir. Fiyatlar ADAY.</p>`;
 kmC03Open(h,['market',0,'shop']);
 for(const b of document.querySelectorAll('[data-kmc03buy]'))b.onclick=()=>{kmC03Msg(kmC03Buy(b.dataset.kmc03buy),'Satın alındı');kmC03ShopUI();};
}
function kmC03CenterHtml(){
 const list=kmC03Center(),e=kmC03San(state.eco303),day=kmC03Day(),n7=e.l7.n>=7&&e.l7.last<day?0:e.l7.n;
 let h=`<div class="kmc03center"><div class="kmc03bar"><span>Hazır <b id="kmc03Ready">${list.length}</b></span><span>Aylık giriş <b>${e.mon.days.length}</b></span><span>7 gün <b>${n7}/7</b></span></div>`;
 h+=list.length?`<div class="kmc03list2">${list.map((x,i)=>`<article class="kmc03card km3131card" data-kmc03src="${x.src}"><div><b>${km364Escape(x.n)}</b>${x.txt?`<small>${x.txt}</small>`:''}${x.src==='rec'?`<small>${(()=>{const m=kmC03Missed().find(y=>y.day===x.id);const r=m&&kmC03RecReward(m);return r?'◆ '+kmC03Fmt(r.gold)+' · ✦ '+kmC03Fmt(r.xp)+' XP · %'+r.pct:''})()}</small>`:''}</div><button data-kmc03claim="${i}">${x.auto||x.src==='rec'?'AL':'SEÇ'}</button></article>`).join('')}</div>${kmC03MatPick('kmc03cmat')}<button id="kmc03All" ${list.some(x=>x.auto)?'':'disabled'}>TÜMÜNÜ AL</button>`:`<div class="km3127notice"><b>Hazır ödül yok</b><p>Günlük turlar, aktiflik ve giriş ödül üretir. Günlük görev ve haftalık ödüller yukarıdaki mevcut listededir.</p></div>`;
 h+=`<div class="km3127label">7 GÜNLÜK GİRİŞ</div><div class="kmc03row kmc03seven">${KMC03.login7.map((r,i)=>`<span data-state="${i<n7?'claimed':i===n7&&e.l7.last!==day?'ready':'locked'}"><b>${i+1}</b><small>◆${kmC03Fmt(kmC03Unit(kmC03Sv())*r[0])}${r[1]?' +'+r[1]+' seç':''}</small></span>`).join('')}</div>`;
 h+=`<div class="km3127label">AYLIK GİRİŞ</div><div class="kmc03row">${KMC03.month.map((m,j)=>`<span class="kmc03ms" data-state="${e.mon.got[j]?'claimed':e.mon.days.length>=m[0]?'ready':'locked'}"><b>${m[0]} gün</b><small>◆${kmC03Fmt(kmC03Unit(kmC03Sv())*m[1])} ❖${m[2]}${m[3]?' +'+m[3]+' seç':''}</small></span>`).join('')}</div><p class="km3126note">Kaçırılan turlar son ${KMC03.recDays} gün içinde %${KMC03.recPct} altın ve XP ile geri kazanılır; sandık ve malzeme geri gelmez. Haftalık giriş ve günlük görev ödülleri yukarıdaki mevcut listede, mevcut kuralla kalır. Oranlar ADAY.</p></div>`;
 return h;
}
function kmC03CalendarHtml(){
 const now=Date.now(),day=kmC03Day(now),wk=km3131Week(day),next=(day+1)*86400000-3*3600000,nextW=(wk+7)*86400000-3*3600000,t=new Date(day*86400000),nextM=Date.UTC(t.getUTCFullYear(),t.getUTCMonth()+1,1)-3*3600000;
 const left=ms=>{const s=Math.max(0,Math.floor((ms-now)/1000)),d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);return (d?d+' g ':'')+h+' sa '+m+' dk';};
 const rows=[['Günlük 20 tur, aktiflik, dükkan günlük kotası','Her gün 00.00',left(next),kmC03Sv()>=KMC03.d20Lv?'active':'locked'],['Günlük boss biletleri ve av emirleri (mevcut)','Her gün 00.00',left(next),'active'],['Haftalık giriş ve 240 puan (mevcut), dükkan haftalık kotası','Pazartesi 00.00',left(nextW),'active'],['Aylık giriş ödülleri','Ayın 1’i 00.00',left(nextM),'active'],['Kaçırılan tur geri kazanma','Son '+KMC03.recDays+' gün içinde',null,kmC03Missed().length?'active':'soon']];
 return `<div class="kmc03cal">${rows.map(r=>`<article class="kmc03card km3131card" data-state="${r[3]}"><div><b>${r[0]}</b><small>${r[1]}${r[2]?' · Kalan '+r[2]:' · sürekli açık'}</small></div></article>`).join('')}<p class="km3126note">Yalnız çalışan sıfırlamalar. Saatli özel etkinlik ve festival tarifi tanımlanmadı (O-C03-E1).</p></div>`;
}
function kmC03Bind(){
 const list=kmC03Center();
 for(const b of document.querySelectorAll('[data-kmc03claim]'))b.onclick=()=>{const x=list[+b.dataset.kmc03claim];if(!x)return;kmC03Msg(kmC03ClaimItem(x,kmC03Picked('kmc03cmat')),'Ödül alındı');km3124Category('event',2);};
 const a=$('kmc03All');if(a)a.onclick=()=>{const r=kmC03ClaimAll();try{notify(r.n+' ödül alındı'+(r.ok?'':' · biri alınamadı'));}catch(err){}km3124Category('event',2);};
}
function kmC03D20Card(){const e=kmC03San(state.eco303),day=kmC03Day(),sv=kmC03Sv(),open=sv>=KMC03.d20Lv,i=e.d20.day===day?e.d20.i:0,n=e.d20.day===day&&e.d20.list.length?e.d20.list.length:KMC03.rounds,a=e.act.day===day?e.act.pts:0;
 return `<h3>Günlük 20 Tur</h3><article class="kmc03card km3131card" data-kmc03="d20card"><i>⚑</i><div><b>Tur ${i}/${n} · Aktiflik ${a}/100</b><small>${open?'Gerçek işlerle kısa turlar · 5/10/15/20. turda seçmeli sandık':'Sv '+KMC03.d20Lv+' ile açılır'}</small></div><button id="kmc03Open20" ${open?'':'disabled'}>${open?'AÇ':'KİLİTLİ'}</button></article>`;}
const kmC03CategoryBase=km3124Category;
km3124Category=function(key,index=0){
 const r=kmC03CategoryBase(key,index);
 try{if(key==='event'&&state.classId){const sec=document.querySelector('#modalBody .km3131screen'),back=sec&&sec.querySelector('#km3122Back');if(sec&&back){kmC03Roll(state);const box=document.createElement('div');box.className='kmc03panel';box.dataset.kmc03=index===1?'calendar':index===2?'center':'daily';box.innerHTML=index===1?'<h3>Ekonomi sıfırlamaları</h3>'+kmC03CalendarHtml():index===2?'<h3>Giriş, tur ve geri kazanma</h3>'+kmC03CenterHtml():kmC03D20Card();sec.insertBefore(box,back);if(index===2)kmC03Bind();const o=$('kmc03Open20');if(o)o.onclick=()=>kmC03D20UI();}}}catch(err){}
 return r;
};
const kmC03RuleBase=km196Rule;
km196Rule=function(id){
 const known=(ready,req,go,detail='')=>({ready:!!ready,req,go,detail,kind:ready?'ready':'locked'});
 if(id==='daily20'){const e=kmC03San(state.eco303);return known(kmC03Sv()>=KMC03.d20Lv,'Sv '+KMC03.d20Lv,()=>kmC03D20UI(),'Tur '+(e.d20.day===kmC03Day()?e.d20.i:0)+'/'+KMC03.rounds+' · aktiflik '+(e.act.day===kmC03Day()?e.act.pts:0)+'/100');}
 if(id==='shop')return known(true,'',()=>kmC03ShopUI(),'Altın ve ruh tozu · günlük/haftalık kota');
 const r=kmC03RuleBase(id);
 if(r&&id==='rewards'){try{const n=kmC03Center().length;return {...r,detail:n+' hazır ödül · giriş, tur, aktiflik'};}catch(err){}}
 return r;
};
window.kmC03={KMC03,unit:kmC03Unit,plan:kmC03Plan,san:kmC03San,roll:kmC03Roll,note:kmC03Note,turn:kmC03Turn,reroll:kmC03Reroll,chest:kmC03Chest,act:kmC03Act,login7:kmC03Login7,month:kmC03MonthClaim,monthKey:kmC03Month,missed:kmC03Missed,recover:kmC03Recover,buy:kmC03Buy,center:kmC03Center,claimAll:kmC03ClaimAll,choices:kmC03Choices,matOpen:kmC03MatOpen,eligible:kmC03Eligible,shopLeft:kmC03ShopLeft,price:kmC03Price,recReward:kmC03RecReward,d20UI:kmC03D20UI,shopUI:kmC03ShopUI,day:kmC03Day};
(function(){const st=document.createElement('style');st.id='kmc03css';st.textContent=`#modalBody .kmc03,#modalBody .kmc03panel{display:block;min-width:0}#modalBody .kmc03bar{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}#modalBody .kmc03bar span{flex:1 1 30%;min-width:0;background:#1b2c37;border-radius:5px;padding:6px;font-size:11px;color:#cbd6da;text-align:center}#modalBody .kmc03bar b{display:block;color:var(--accent);font-size:15px}#modalBody .kmc03card{display:flex;align-items:center;gap:8px;padding:9px;margin:6px 0;background:#1b2c37;border-left:3px solid var(--edge);border-radius:5px;min-width:0}#modalBody .kmc03card>div{flex:1;min-width:0}#modalBody .kmc03card b{display:block;font-size:13px;overflow-wrap:anywhere}#modalBody .kmc03card small,#modalBody .kmc03card em{display:block;font-size:11px;color:#cbd6da;overflow-wrap:anywhere}#modalBody .kmc03card em{color:#e9b46a;font-style:normal}#modalBody .kmc03card i{font-style:normal;font-size:20px}#modalBody .kmc03 button,#modalBody .kmc03panel button{min-height:44px;min-width:44px}#modalBody .kmc03row{display:grid;grid-template-columns:repeat(auto-fit,minmax(64px,1fr));gap:6px;margin:6px 0}#modalBody .kmc03row>*{min-width:0;padding:6px 4px;border-radius:5px;background:#1b2c37;font-size:11px;text-align:center;overflow-wrap:anywhere}#modalBody .kmc03row b{display:block;font-size:12px}#modalBody .kmc03row small{display:block;font-size:10px;color:#cbd6da}#modalBody [data-state="claimed"]{opacity:.55}#modalBody [data-state="ready"]{outline:2px solid var(--accent)}#modalBody .kmc03pick{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}#modalBody .kmc03pick label{flex:1 1 45%;min-height:44px;display:flex;align-items:center;gap:6px;background:#22343f;border-radius:5px;padding:4px 8px;font-size:12px;min-width:0}#modalBody .kmc03list{margin:4px 0 4px 18px;padding:0;font-size:12px;columns:2;column-gap:14px}#modalBody .kmc03list li[data-state="done"]{opacity:.5;text-decoration:line-through}#modalBody .kmc03list li[data-state="cur"]{color:var(--accent);font-weight:700}#modalBody .kmc03note{display:block;font-size:11px;color:#cbd6da;margin:4px 0}#modalBody .kmc03seven{grid-template-columns:repeat(7,minmax(0,1fr))}#modalBody #kmc03All{width:100%;margin:6px 0}#modalBody :is(.kmc03,.kmc03panel) button:not(.kmc03chest):not(.kmc03act):not(.kmc03head button){background:#cba359;color:#172132;border:1px solid #f1d38f;border-radius:7px;font-weight:700}#modalBody :is(.kmc03,.kmc03panel) button:not(.kmc03chest):not(.kmc03act):not(.kmc03head button):disabled{background:#243449;color:#aebdca;border-color:#405368}#modalBody .kmc03panel>h3{margin:12px 0 4px}@media(max-width:340px){#modalBody .kmc03list{columns:1}#modalBody .kmc03seven{grid-template-columns:repeat(4,minmax(0,1fr))}}`;document.head.appendChild(st);})();
