// C04 İZOLE ADAY: deneyim iksirleri, Çiftlik Kartı (çevrim dışı eğitim ×2), seviye kilometre taşları, XP zindanı/arena ustalığı.
// C03 adayının üstüne kurulur. Mevcut XP motoru (km3132Award, km121Claim, km3132Settle) yeniden yazılmaz; yalnız sarılır.
// Kung Fu Saga yalnız sistem mantığı için referanstır; adlar ve görünüm özgündür. Tüm oranlar ADAY (kesin şartnamede değer yok).
// Gerçek para, şans kutusu ve VIP satışı yoktur. VIP yalnız sunucu yetkisiyle okunur (yerel mod VIP 0).
const KMC04=Object.freeze({
 pots:Object.freeze({p15:Object.freeze({n:'Deneyim İksiri',mul:1.5,min:30,icon:'⚗'}),p20:Object.freeze({n:'Büyük Deneyim İksiri',mul:2,min:30,icon:'⚗'})}),
 potSrc:Object.freeze(['hunt','xpdungeon','xparena']),
 potMaxMin:240,
 farm:Object.freeze({n:'Çiftlik Kartı',min:480,icon:'❦'}),
 invCap:99,
 // Dükkan kotası sim_c04 kalibrasyonu (A1): ilk aday (2 İksir + 1 Büyük/gün, kart 4/hafta) Sv500'ü %32–42 kısaltıyordu.
 shop:Object.freeze([Object.freeze({id:'p15',u:4,day:1}),Object.freeze({id:'farm',u:12,day:1,week:2})]),
 vipFarmDay:Object.freeze([0,0,0,0,1,1,1,1,1,1,1]),
 msStep:25,msMax:500,
 mw:Object.freeze([3,10,25]),
 mwReward:Object.freeze([Object.freeze({p15:1}),Object.freeze({p15:2}),Object.freeze({p20:1})]),
 kinds:Object.freeze(['xpdungeon','xparena'])
});
function kmC04Int(v,lo,hi,d){return Number.isSafeInteger(v)&&v>=lo&&v<=hi?v:d;}
function kmC04MsReward(lv){return lv%100===0?{p20:1,farm:1}:lv%50===0?{p15:1,farm:1}:{p15:2};}
function kmC04MsList(){const o=[];for(let l=KMC04.msStep;l<=KMC04.msMax;l+=KMC04.msStep)o.push(l);return o;}
function kmC04Fresh(){return {v:1,last:0,pot:{k:null,until:0},inv:{p15:0,p20:0,farm:0},ms:[],mw:{xpdungeon:[0,0,0,0],xparena:[0,0,0,0]},mc:[],buy:{day:-1,wk:-1,d:{},w:{}}};}
// Katı süzgeç: bilinmeyen alan atılır, sayılar sınırlanır, tekrar eden talepler tekilleşir.
function kmC04San(raw){
 const f=kmC04Fresh();if(!raw||typeof raw!=='object'||Array.isArray(raw))return f;
 f.last=kmC04Int(raw.last,0,Number.MAX_SAFE_INTEGER,0);
 const p=raw.pot||{};if(kmHasOwn(KMC04.pots,p.k)&&Number.isSafeInteger(p.until)&&p.until>0)f.pot={k:p.k,until:p.until};
 for(const k of ['p15','p20','farm'])f.inv[k]=kmC04Int(raw.inv?.[k],0,KMC04.invCap,0);
 const ms=kmC04MsList();f.ms=[...new Set((Array.isArray(raw.ms)?raw.ms:[]).filter(l=>ms.includes(l)))].sort((a,b)=>a-b);
 for(const k of KMC04.kinds)for(let i=0;i<4;i++)f.mw[k][i]=kmC04Int(raw.mw?.[k]?.[i],0,1e6,0);
 const ids=new Set();for(const k of KMC04.kinds)for(let i=0;i<4;i++)for(let j=0;j<KMC04.mw.length;j++)ids.add(k+':'+i+':'+j);
 f.mc=[...new Set((Array.isArray(raw.mc)?raw.mc:[]).filter(x=>ids.has(x)))];
 const b=raw.buy||{};f.buy.day=kmC04Int(b.day,-1,1e8,-1);f.buy.wk=kmC04Int(b.wk,-1,1e8,-1);
 for(const it of KMC04.shop){f.buy.d[it.id]=kmC04Int(b.d?.[it.id],0,99,0);f.buy.w[it.id]=kmC04Int(b.w?.[it.id],0,99,0);}
 return f;
}
function kmC04Day(now=Date.now()){return km3101Day(now);}
function kmC04Vip(){return typeof km27Vip==='function'?kmC04Int(km27Vip(),0,10,0):0;}
// Saat geri alınırsa (motorun kendi denetimi + C04'ün son görülen anı) iksir çarpanı ve tüm C04 işlemleri durur.
function kmC04Blocked(w,now=Date.now()){if(!w)return true;let b=false;try{b=km3132Blocked(w,now);}catch(err){b=false;}return b||now<kmC04San(w.xp404).last;}
function kmC04Active(w,now=Date.now()){if(!w||!w.classId||kmC04Blocked(w,now))return null;const x=kmC04San(w.xp404);if(!x.pot.k||x.pot.until<=now||x.pot.until-now>KMC04.potMaxMin*60000)return null;const p=KMC04.pots[x.pot.k];return {k:x.pot.k,mul:p.mul,left:x.pot.until-now,n:p.n};}
// ---------- Motor bağlantıları ----------
let kmC04FarmCtx=null,kmC04Arm=false,kmC04Committed=null;
const kmC04AwardBase=km3132Award;
km3132Award=function(w,n,source,now=Date.now()){
 let m=n,pot=null,card=null;
 try{if(w&&w.classId&&Number.isSafeInteger(n)&&n>0){
  if(KMC04.potSrc.includes(source)){const a=kmC04Active(w,now);if(a){m=Math.floor(n*a.mul);pot=a.k;}}
  else if(source==='offline'&&kmC04FarmCtx&&kmC04FarmCtx.w===w&&!kmC04FarmCtx.used&&kmC04FarmCtx.min>0){
   const x=kmC04San(w.xp404);if(x.inv.farm>0){const extra=Math.min(kmC04FarmCtx.min,KMC04.farm.min);card=Math.floor(n*extra/kmC04FarmCtx.min);m=n+card;x.inv.farm--;x.last=Math.max(x.last,now);w.xp404=x;kmC04FarmCtx.used=true;kmC04FarmCtx.bonus=card;kmC04FarmCtx.extra=extra;}}
 }}catch(err){m=n;}
 const r=kmC04AwardBase(w,m,source,now);
 try{if(r&&pot){r.pot=pot;r.base=n;}if(r&&card!==null){r.card=card;r.base=n;}}catch(err){}
 return r;
};
const kmC04ClaimBase=km121Claim;
km121Claim=function(now=Date.now()){
 const w=state;let snap=null,ctx=null;
 try{if(kmC04Arm&&w&&w.classId&&!kmC04Blocked(w,now)&&kmC04San(w.xp404).inv.farm>0){const d=km121San(w.off121,now);snap=JSON.stringify(w.xp404??null);ctx={w,min:d.min,used:false,bonus:0};}}catch(err){ctx=null;}
 kmC04FarmCtx=ctx;let r;
 try{r=kmC04ClaimBase(now);}finally{kmC04FarmCtx=null;}
 try{if(ctx&&ctx.used){if(!r||!r.ok)w.xp404=JSON.parse(snap);else{r.card=true;r.bonus=ctx.bonus;r.extra=ctx.extra;}}}catch(err){}
 return r;
};
// Ustalık sayacı: yalnız kazanılmış XP zindanı/arena koşusu; kayıt başarısızsa sayaç da geri döner.
const kmC04SettleBase=km3132Settle;
km3132Settle=function(run){
 let w=null,snap=null;
 try{if(run&&!run.reward&&run.status==='won'&&km3132IsXP(run.def)&&run.snapshot&&run.snapshot.classId){w=run.snapshot;snap=JSON.stringify(w.xp404??null);const x=kmC04San(w.xp404),di=km3132DiffOf(run);x.mw[run.def.kind][di]=Math.min(1e6,x.mw[run.def.kind][di]+1);w.xp404=x;}}catch(err){w=null;}
 const r=kmC04SettleBase(run);
 try{if(w&&!r)w.xp404=JSON.parse(snap);}catch(err){}
 return r;
};
const kmC04SaveBase=save;
save=function(checkpoint=false,world=null,strict=false){
 const src=world||state;const r=kmC04SaveBase(checkpoint,world,strict);
 try{if(r&&src)kmC04Committed=JSON.stringify(src.xp404??null);else if(strict&&!r&&src&&kmC04Committed!==null)src.xp404=JSON.parse(kmC04Committed);}catch(err){}
 return r;
};
function kmC04Ready(){return state.mode==='game'&&!!state.classId&&!km388Run&&!km390Entering&&!km325SaveBlocked&&state.player.hp>0;}
// İşlem: (isteğe bağlı altın harcaması) → xp404 değişikliği → katı kayıt; kayıt olmazsa her alan geri alınır.
function kmC04Do(o,now=Date.now()){
 if(!kmC04Ready())return {ok:false,why:'busy'};if(kmC04Blocked(state,now))return {ok:false,why:'clock'};
 const old={coins:state.coins,materials:state.materials,xp404:JSON.parse(JSON.stringify(state.xp404??null))};
 const x=kmC04San(state.xp404);const why=o.check?o.check(x):null;if(why)return {ok:false,why};
 if(o.gold){const plan=km213WalletPlan(state,'shop',o.gold,0);if(!plan)return {ok:false,why:'funds'};if(!km213WalletApply(state,plan))return {ok:false,why:'wallet'};}
 o.mut(x);x.last=Math.max(x.last,now);state.xp404=x;
 if(!save(false,null,true)){Object.assign(state,old);return {ok:false,why:'save'};}
 try{syncUI();}catch(err){}
 return {ok:true,...(o.out||{})};
}
function kmC04Add(x,rw){for(const k in rw)x.inv[k]=Math.min(KMC04.invCap,x.inv[k]+rw[k]);}
function kmC04Fits(x,rw){for(const k in rw)if(x.inv[k]+rw[k]>KMC04.invCap)return false;return true;}
function kmC04Use(k,now=Date.now()){
 if(!kmHasOwn(KMC04.pots,k))return {ok:false,why:'input'};const p=KMC04.pots[k];
 return kmC04Do({check:x=>{if(x.inv[k]<1)return 'none';const on=x.pot.k&&x.pot.until>now;if(on&&x.pot.k!==k)return 'active';const base=on?x.pot.until:now;if(base+p.min*60000-now>KMC04.potMaxMin*60000)return 'full';return null;},
  mut:x=>{const on=x.pot.k===k&&x.pot.until>now;x.pot={k,until:(on?x.pot.until:now)+p.min*60000};x.inv[k]--;},out:{k}},now);
}
function kmC04ShopLeft(it,x,day,wk,vip=kmC04Vip()){const d=x.buy.day===day?x.buy.d[it.id]:0,w=x.buy.wk===wk?x.buy.w[it.id]:0,dayCap=it.day+(it.id==='farm'?KMC04.vipFarmDay[vip]:0);return {d:Math.max(0,dayCap-d),w:it.week?Math.max(0,it.week-w):Infinity,dayCap};}
function kmC04Price(it,w=state){return it.u*kmC03Unit(kmC03Sv(w));}
function kmC04Buy(id,now=Date.now()){
 const it=KMC04.shop.find(s=>s.id===id);if(!it)return {ok:false,why:'input'};const day=kmC04Day(now),wk=km3131Week(day),price=kmC04Price(it);
 return kmC04Do({gold:price,check:x=>{const l=kmC04ShopLeft(it,x,day,wk);if(l.d<1||l.w<1)return 'quota';if(x.inv[id]>=KMC04.invCap)return 'full';if(state.coins<price)return 'funds';return null;},
  mut:x=>{if(x.buy.day!==day){x.buy.day=day;for(const s of KMC04.shop)x.buy.d[s.id]=0;}if(x.buy.wk!==wk){x.buy.wk=wk;for(const s of KMC04.shop)x.buy.w[s.id]=0;}x.buy.d[id]++;x.buy.w[id]++;x.inv[id]++;},out:{id,gold:price}},now);
}
function kmC04MsReady(w=state){const x=kmC04San(w.xp404);return kmC04MsList().filter(l=>w.level>=l&&!x.ms.includes(l));}
function kmC04Milestone(lv,now=Date.now()){
 const rw=kmC04MsReward(lv);
 return kmC04Do({check:x=>!kmC04MsList().includes(lv)?'input':x.ms.includes(lv)?'claimed':state.level<lv?'locked':!kmC04Fits(x,rw)?'full':null,mut:x=>{x.ms=[...x.ms,lv].sort((a,b)=>a-b);kmC04Add(x,rw);},out:{lv,rw}},now);
}
function kmC04MasteryReady(w=state){const x=kmC04San(w.xp404),o=[];for(const k of KMC04.kinds)for(let i=0;i<4;i++)KMC04.mw.forEach((n,j)=>{const id=k+':'+i+':'+j;if(x.mw[k][i]>=n&&!x.mc.includes(id))o.push({id,k,i,j});});return o;}
function kmC04Mastery(kind,di,j,now=Date.now()){
 const id=kind+':'+di+':'+j,rw=KMC04.mwReward[j];if(!KMC04.kinds.includes(kind)||!KM3132_DIFF[di]||!rw)return {ok:false,why:'input'};
 return kmC04Do({check:x=>x.mc.includes(id)?'claimed':x.mw[kind][di]<KMC04.mw[j]?'locked':!kmC04Fits(x,rw)?'full':null,mut:x=>{x.mc=[...x.mc,id];kmC04Add(x,rw);},out:{id,rw}},now);
}
// ---------- Arayüz ----------
const KMC04_WHY={busy:'Önce açık savaşı veya pencereyi bitir.',clock:'Cihaz saati geri alınmış; iksir ve ödüller beklemede.',funds:'Altın yetersiz.',wallet:'Kaynak kaydı geçersiz.',save:'Kayıt yazılamadı; işlem geri alındı.',none:'Elinde yok.',active:'Başka bir iksir etkin; bitince kullanılabilir.',full:'Sınır dolu.',quota:'Kota doldu.',claimed:'Zaten alındı.',locked:'Henüz hazır değil.',input:'Geçersiz seçim.'};
function kmC04Msg(r,ok){try{notify(r.ok?ok:(KMC04_WHY[r.why]||'İşlem yapılamadı'));}catch(err){}}
function kmC04Left(ms){const m=Math.ceil(ms/60000);return m>=60?Math.floor(m/60)+' sa '+(m%60)+' dk':m+' dk';}
function kmC04RwTxt(rw){return Object.keys(rw).map(k=>(k==='farm'?KMC04.farm.n:KMC04.pots[k].n)+' ×'+rw[k]).join(' + ');}
function kmC04PotLine(){const a=kmC04Active(state);return a?`<b data-kmc04pot="${a.k}">${a.n} etkin · XP ×${String(a.mul).replace('.',',')} · ${kmC04Left(a.left)}</b>`:`<b data-kmc04pot="none">Etkin iksir yok</b>`;}
function kmC04Inv(){return kmC04San(state.xp404).inv;}
function kmC04Mastery4(kind){const x=kmC04San(state.xp404);return KM3132_DIFF.map((d,i)=>{const w=x.mw[kind][i],open=km3132DiffOpen(i),first=i?km3132FirstDone(i,state,kind):true,j=KMC04.mw.findIndex((n,jj)=>!x.mc.includes(kind+':'+i+':'+jj));const nx=j<0?null:KMC04.mw[j];return {i,n:d.n,lv:d.lv,xp:d.xp,open,first,w,j,nx,ready:j>=0&&w>=nx};});}
function kmC04MasteryHtml(kind){
 return `<div class="kmc04mw" data-kmc04kind="${kind}">${kmC04Mastery4(kind).map(r=>`<article class="kmc04card km3131card" data-kmc04diff="${r.i}" data-state="${!r.open?'locked':r.ready?'ready':'open'}"><div><b>${r.n} · Sv ${r.lv} · XP ×${String(r.xp).replace('.',',')}</b><small>${!r.open?'Kilitli · Sv '+r.lv+' gerekli':(r.i?(r.first?'İlk zafer alındı':'İlk zafer ödülü bekliyor')+' · ':'')+'Zafer '+r.w+(r.nx?' / '+r.nx+' → '+kmC04RwTxt(KMC04.mwReward[r.j]):' · ustalık tamam')}</small></div>${r.ready?`<button data-kmc04mw="${kind}:${r.i}:${r.j}">AL</button>`:''}</article>`).join('')}</div>`;
}
function kmC04BindMastery(rerender){for(const b of document.querySelectorAll('[data-kmc04mw]'))b.onclick=()=>{const [k,i,j]=b.dataset.kmc04mw.split(':');kmC04Msg(kmC04Mastery(k,+i,+j),'Ustalık ödülü alındı');rerender();};}
function kmC04UI(){
 if(km388Run||km390Entering)return;const x=kmC04San(state.xp404),inv=x.inv,a=kmC04Active(state),ready=kmC04MsReady(),list=kmC04MsList(),next=list.filter(l=>l>state.level).slice(0,3);
 let h=`<div class="km3106head kmc03head"><h1>Deneyim Gelişimi</h1><button id="kmc04Back" aria-label="Geri">‹</button><button id="km3122Close" aria-label="Oyuna dön">×</button></div>`;
 h+=`<div class="kmc03bar kmc04bar"><span>İksir ${kmC04PotLine()}</span><span>Çiftlik Kartı <b id="kmc04Farm">${inv.farm}</b></span></div>`;
 h+=`<div class="km3127label">İKSİRLER</div>`+Object.keys(KMC04.pots).map(k=>{const p=KMC04.pots[k],blocked=inv[k]<1||(a&&a.k!==k);return `<article class="kmc04card km3131card" data-kmc04inv="${k}"><i>${p.icon}</i><div><b>${p.n} · XP ×${String(p.mul).replace('.',',')} · ${p.min} dk</b><small>Elde ${inv[k]} · av, XP zindanı ve XP arenası XP'si${a&&a.k!==k?' · başka iksir etkin':''}</small></div><button data-kmc04use="${k}" ${blocked?'disabled':''}>KULLAN</button></article>`;}).join('');
 h+=`<article class="kmc04card km3131card" data-kmc04inv="farm"><i>${KMC04.farm.icon}</i><div><b>${KMC04.farm.n} · eğitim ×2 · en çok ${KMC04.farm.min/60} saat</b><small>Elde ${inv.farm} · Çevrim dışı eğitimi toplarken seçilir</small></div><button id="kmc04Train" ${state.level>=KM121.lv?'':'disabled'}>EĞİTİM</button></article>`;
 h+=`<div class="km3127label">SEVİYE ÖDÜLLERİ</div>`+(ready.length?ready.map(l=>`<article class="kmc04card km3131card" data-kmc04ms="${l}" data-state="ready"><div><b>Sv ${l}</b><small>${kmC04RwTxt(kmC04MsReward(l))}</small></div><button data-kmc04msb="${l}">AL</button></article>`).join(''):'')+next.map(l=>`<article class="kmc04card km3131card" data-kmc04ms="${l}" data-state="locked"><div><b>Sv ${l}</b><small>${kmC04RwTxt(kmC04MsReward(l))}</small></div></article>`).join('');
 h+=`<div class="km3127label">XP ZİNDANI USTALIĞI</div>${kmC04MasteryHtml('xpdungeon')}<div class="km3127label">XP ARENASI USTALIĞI</div>${kmC04MasteryHtml('xparena')}`;
 h+=`<p class="km3126note">İksir yalnız av, XP zindanı ve XP arenasında, kazanım anında etkinse uygulanır; ana ve yan görev, günlük tur ve çevrim dışı eğitim etkilenmez. İksirler gerçek saatle işler; aynı iksir en çok ${KMC04.potMaxMin/60} saate kadar uzatılır. Çiftlik Kartı tek toplamada en çok ${KMC04.farm.min/60} saatlik eğitimi ikiye katlar. Seviye tavanı ve XP bankası aynen geçerli. Gerçek para yok. Oranlar ADAY.</p>`;
 const el=$('modal'),body=$('modalBody');el.classList.remove('hidden','km364open','km3106open');body.classList.remove('km364','km3106body','worldpanel','rewardPanel');state.paused=true;body.innerHTML=`<section class="kmc03 kmc04" data-kmc04="ui">${h}</section>`;
 $('kmc04Back').onclick=()=>km3124Category('event',0);$('km3122Close').onclick=closeModal;body.scrollTop=0;
 for(const b of document.querySelectorAll('[data-kmc04use]'))b.onclick=()=>{kmC04Msg(kmC04Use(b.dataset.kmc04use),'İksir etkin');kmC04UI();};
 for(const b of document.querySelectorAll('[data-kmc04msb]'))b.onclick=()=>{kmC04Msg(kmC04Milestone(+b.dataset.kmc04msb),'Seviye ödülü alındı');kmC04UI();};
 const t=$('kmc04Train');if(t)t.onclick=()=>km121UI();
 kmC04BindMastery(kmC04UI);
}
function kmC04Card(){const inv=kmC04Inv(),n=kmC04MsReady().length+kmC04MasteryReady().length;return `<h3>Deneyim Gelişimi</h3><article class="kmc04card km3131card" data-kmc04="card"><i>⚗</i><div>${kmC04PotLine()}<small>İksir ${inv.p15+inv.p20} · Çiftlik Kartı ${inv.farm} · Hazır ödül ${n}</small></div><button id="kmc04Open">AÇ</button></article>`;}
const kmC04CategoryBase=km3124Category;
km3124Category=function(key,index=0){
 const r=kmC04CategoryBase(key,index);
 try{if(key==='event'&&index===0&&state.classId){const sec=document.querySelector('#modalBody .km3131screen'),back=sec&&sec.querySelector('#km3122Back');if(sec&&back){const box=document.createElement('div');box.className='kmc03panel kmc04panel';box.dataset.kmc04='daily';box.innerHTML=kmC04Card();sec.insertBefore(box,back);$('kmc04Open').onclick=()=>kmC04UI();}}}catch(err){}
 return r;
};
const kmC04DetailBase=km3132Detail;
km3132Detail=function(def){
 const r=kmC04DetailBase(def);
 try{if(km3132IsXP(def)&&state.classId){const sec=document.querySelector('#modalBody .km3126screen'),back=$('km3132Back');if(sec&&back){const box=document.createElement('div');box.className='kmc03panel kmc04panel';box.dataset.kmc04='detail';box.innerHTML=`<div class="km3127label">GELİŞİM · ${def.kind==='xpdungeon'?'XP ZİNDANI':'XP ARENASI'}</div><div class="kmc03bar"><span>İksir ${kmC04PotLine()}</span></div>${kmC04MasteryHtml(def.kind)}<p class="km3126note">Ustalık yalnız kazanılan koşuyu sayar; giriş hakkı ve zorluk kapıları değişmez. Önerilen güç değeri şartnamede yok (O-C04-P5). Oranlar ADAY.</p>`;sec.insertBefore(box,back);kmC04BindMastery(()=>km3132Detail(def));}}}catch(err){}
 return r;
};
const kmC04OfflineUIBase=km121UI;
km121UI=function(msg=''){
 const r=kmC04OfflineUIBase(msg);
 try{const btn=$('km121Claim');if(btn&&state.classId){const inv=kmC04Inv(),d=km121San(state.off121),rate=state.level>=KM121.lv?km121Rate(state):0,extra=Math.min(d.min,KMC04.farm.min),blocked=kmC04Blocked(state);if(inv.farm<1)kmC04Arm=false;
  const box=document.createElement('div');box.className='kmc03panel kmc04panel';box.dataset.kmc04='farm';
  box.innerHTML=`<article class="kmc04card km3131card" data-kmc04farm="${inv.farm}"><i>${KMC04.farm.icon}</i><div><b>${KMC04.farm.n} · elde ${inv.farm}</b><small>${inv.farm?'Kullanırsan ilk '+km121Clock(extra)+' eğitim ×2 · +'+(rate*extra)+' XP (tavanla sınırlı)':'Kart yok · seviye ödülü, ustalık veya dükkandan'}${blocked?' · saat denetimi: kullanılamaz':''}</small></div><label class="kmc04chk"><input type="checkbox" id="kmc04FarmUse" ${kmC04Arm&&inv.farm&&!blocked?'checked':''} ${inv.farm&&!blocked?'':'disabled'}><span>KULLAN</span></label></article>`;
  btn.parentNode.insertBefore(box,btn);const c=$('kmc04FarmUse');if(c)c.onchange=()=>{kmC04Arm=!!c.checked;};}}catch(err){}
 return r;
};
const kmC04ShopUIBase=kmC03ShopUI;
kmC03ShopUI=function(){
 const r=kmC04ShopUIBase();
 try{const wrap=document.querySelector('#modalBody .kmc03shop');if(wrap&&state.classId){const x=kmC04San(state.xp404),day=kmC04Day(),wk=km3131Week(day);
  const box=document.createElement('div');box.className='kmc04shop';box.innerHTML=`<div class="km3127label">DENEYİM</div>`+KMC04.shop.map(it=>{const l=kmC04ShopLeft(it,x,day,wk),p=kmC04Price(it),n=it.id==='farm'?KMC04.farm.n:KMC04.pots[it.id].n,why=l.d<1?'Günlük kota doldu':l.w<1?'Haftalık kota doldu':x.inv[it.id]>=KMC04.invCap?'Elde en çok '+KMC04.invCap:p>state.coins?'Kaynak yetersiz':'';
   return `<article class="kmc03card km3131card" data-kmc04shop="${it.id}"><div><b>${n}</b><small>◆ ${kmC03Fmt(p)} altın · Elde ${x.inv[it.id]} · Kalan bugün ${l.d}/${l.dayCap}${it.week?' · hafta '+l.w+'/'+it.week:''}</small>${why?`<em>${why}</em>`:''}</div><button data-kmc04buy="${it.id}" ${why?'disabled':''}>AL</button></article>`;}).join('');
  wrap.parentNode.insertBefore(box,wrap.nextSibling);
  for(const b of document.querySelectorAll('[data-kmc04buy]'))b.onclick=()=>{kmC04Msg(kmC04Buy(b.dataset.kmc04buy),'Satın alındı');kmC03ShopUI();};}}catch(err){}
 return r;
};
const kmC04RuleBase=km196Rule;
km196Rule=function(id){
 if(id==='xp404'){const n=kmC04MsReady().length+kmC04MasteryReady().length;return {ready:true,req:'',go:()=>kmC04UI(),detail:n+' hazır ödül · iksir ve Çiftlik Kartı',kind:'ready'};}
 return kmC04RuleBase(id);
};
window.kmC04={KMC04,san:kmC04San,active:kmC04Active,blocked:kmC04Blocked,use:kmC04Use,buy:kmC04Buy,price:kmC04Price,shopLeft:kmC04ShopLeft,milestone:kmC04Milestone,msReady:kmC04MsReady,msReward:kmC04MsReward,msList:kmC04MsList,mastery:kmC04Mastery,masteryReady:kmC04MasteryReady,mastery4:kmC04Mastery4,ui:kmC04UI,arm:v=>{kmC04Arm=!!v;return kmC04Arm;}};
(function(){const st=document.createElement('style');st.id='kmc04css';st.textContent=`#modalBody .kmc04card{display:flex;align-items:center;gap:8px;padding:9px;margin:6px 0;background:#1b2c37;border-left:3px solid var(--edge);border-radius:5px;min-width:0}#modalBody .kmc04card>div{flex:1;min-width:0}#modalBody .kmc04card b{display:block;font-size:13px;overflow-wrap:anywhere}#modalBody .kmc04card small{display:block;font-size:11px;color:#cbd6da;overflow-wrap:anywhere}#modalBody .kmc04card i{font-style:normal;font-size:20px}#modalBody .kmc04panel button,#modalBody .kmc04 button,#modalBody .kmc04shop button{min-height:44px;min-width:44px}#modalBody :is(.kmc04,.kmc04panel,.kmc04shop) .kmc04card button,#modalBody .kmc04shop button{background:#cba359;color:#172132;border:1px solid #f1d38f;border-radius:7px;font-weight:700}#modalBody :is(.kmc04,.kmc04panel,.kmc04shop) button:disabled{background:#243449;color:#aebdca;border-color:#405368}#modalBody .kmc04bar span b{font-size:12px}#modalBody .kmc04chk{display:flex;align-items:center;gap:6px;min-height:44px;min-width:44px;padding:0 8px;border-radius:7px;background:#cba359;color:#172132;border:1px solid #f1d38f;font-size:12px;font-weight:700}#modalBody .kmc04chk:has(input:disabled){background:#243449;color:#aebdca;border-color:#405368}#modalBody .kmc04chk input{width:22px;height:22px}#modalBody .kmc04card[data-state="ready"]{outline:2px solid var(--accent)}#modalBody .kmc04card[data-state="locked"]{opacity:.7}`;document.head.appendChild(st);})();
