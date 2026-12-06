"""V27: Boss Zindanları — Ekipman (B1), Gelişim (B2), Kişisel (B3). V26 (a01dd0bf…) üzerine.
Kurallar sunucu migration 0004 (online/supabase/migrations/20261206000004_boss.sql) ile aynıdır; çevrim dışı yerel mod VIP0'dır
(VIP yalnız sunucuda doğrulanır, istemci VIP yazamaz).
 B1: 7 bölge; 1. bölge ücretsiz; diğerleri bölgeye girişte bir kez normal altın (E04 hesabı, TASLAK); günlük sınır yok;
     tek girişte bölgenin bütün bossları; boss başına sunucu kataloğundaki yeniden doğma (Sv50 600 sn, Sv100 1800 sn).
     Açık giriş 30 dk hareketsizlikte kapanır; aynı bölgeye dönüş ücretsiz; bilinçli çıkış → yeni giriş yeni ücret.
 B2: ayrı zindan, aynı 8 aile ve aynı yeniden doğma; günlük giriş hakkı VIP0–3 2 (yerelde 2), tüm bölgelerde ortak,
     B1 ile paylaşılmaz; ekipman + gelişim malzemesi (oyunda ruh tozu olarak, yükseltme/evrim/beceri gerçek kullanımı).
 B3: Mühür Denemesi'nin devamı: günde 2 hak (eski 3), tüm kişisel bosslarda ortak (bossLife.seal_trial), giriş 2 bilet + 1 hak,
     günlük bilet 4; kazanılmış bilet silinmez (en çok 6 = mevcut cüzdan doğrulaması); en yüksek ekipman şansı; ilk zafer kartı.
 Ganimet: sunucu loot-v1 tablosu (B1 %30 / B2 %40 / B3 %70 ekipman; nadirlik ve yasal yıldız ağırlıkları); kademe = boss
     seviyesine izin verilen en yüksek kademe (km3163Tier). Yerel RNG crypto.getRandomValues; çevrim içi modda sunucu RNG.
 Kayıt: isteğe bağlı yeni alan bz27 {b1, b2, b2d, log}. Kayıt anahtarı değişmez.
usage: patch_v27_boss.py <v26.html> <v27.html> [fees_json]   (ters: --revert <v27.html> <v26.html>)"""
import hashlib, json, sys
BASE = 'a01dd0bf3e21ddefda3a79c8811223e983e985fe3c18c7aca9530772799febf5'
# B1 bölge ücreti (altın): E04 önerisi (qa/BOSS-E04-E06-Ekonomi/sonuc_v26.json, bölge P25 günlük net altının %5i; TASLAK). Bölge 1 kullanıcı kuralı gereği 0.
FEES = [0, 550, 700, 800, 900, 950, 950]
if len(sys.argv) > 3 and sys.argv[1] != '--revert':
    FEES = json.loads(sys.argv[3]); assert len(FEES) == 7 and FEES[0] == 0

def funcs():
    return r"""
// V27 (27): Boss Zindanları — Ekipman (B1) / Gelişim (B2) / Kişisel (B3). Kurallar sunucu 0004 ile aynı; yerel mod VIP0.
const KM27=Object.freeze({fee:Object.freeze(%FEES%),free:Object.freeze([0,4,5,6,7,8,9]),b2:Object.freeze([2,2,2,2,3,3,4,4]),idle:1800,log:30});
const KM27_REG=Object.freeze([[1,'Acemi Ovası',1,50],[2,'Demir Sınır',51,150],[3,'Kül Yaylası',151,200],[4,'Kristal Derin',201,300],[5,'Sis Kalesi',301,400],[6,'Son Mühür',401,500],[7,'Peri Diyarı',500,500]].map(([n,name,min,max])=>Object.freeze({n,name,min,max,peri:n===7})));
// [kimlik, ad, Sv, yeniden doğma sn, bölge, görsel, yaratık türü]: Sv50 600 sn ve Sv100 1800 sn kesin; diğerleri TASLAK.
const KM27_FAM=Object.freeze([['KM-B020','Diken Kurdu',20,180,1,'tower','boss'],['KM-B035','Orman Gölgesi',35,300,1,'individual','boss'],['KM-B050','Taş Yargıcı',50,600,1,'individual','boss'],['KM-B065','Demir Nöbetçisi',65,900,2,'tower','boss'],['KM-B080','Kristal Bekçisi',80,1200,2,'world','boss'],['KM-B100','Kül Lordu',100,1800,2,'elite','ashlord'],['KM-B125','Mühür Devi',125,2700,2,'tower','boss'],['KM-B150','Kadim Kolos',150,3600,2,'world','boss']]);
const KM27_LOOT=Object.freeze({'1':{gear:30,rar:[40,30,18,9,3],gold:1,mb:1,m50:1,ex:0},'2':{gear:40,rar:[40,30,18,9,3],gold:.5,mb:2,m50:2,ex:35},'3':{gear:70,rar:[30,30,22,13,5],gold:2,mb:3,m50:2,ex:0}});
const KM27_EXTRA=Object.freeze({'KM-B020':2,'KM-B035':2,'KM-B050':2,'KM-B065':2,'KM-B080':2,'KM-B100':2,'KM-B125':2,'KM-B150':2});
const KM27_STAR=Object.freeze([5500,3000,1200,270,30]),KM27_STARMIN=Object.freeze([3,4,5,12,20]);
// Güç: Mühür Kulesi büyük boss formülü (aynı seviyede test edilmiş denge); B3 canı ×1.25 (sunucu hp_mul 10/8). Kül Lordu türü taban farkıyla ölçeklenir.
function km27Def(f,z){const [id,name,lv,resp,reg,vis,type]=f,ash=type==='ashlord',hb=ash?260/1100:1,ab=ash?9/30:1;
 return Object.freeze({id:'bz'+z+'_'+id.slice(3).toLowerCase(),fam:id,bz:z,zone:ash?'ashpass':'arena',name:name+(z==='3'?' · Kişisel':''),kind:'bz'+z,type,level:lv,unlock:0,time:300,
  daily:z==='3'?KM3101_RULES.individual.daily:null,respawn:z==='3'?0:resp,pool:z==='3'?'seal_trial':null,region:reg,entry:ash?[1050,495]:[850,600],boss:ash?[1010,340]:[930,445],
  hpMul:+((2.65+.16*(lv-18))*1.45*(z==='3'?1.25:1)*hb).toFixed(3),atkMul:+((1.6+.035*(lv-18))*1.16*ab).toFixed(3),defMul:+(1+.018*(lv-18)).toFixed(3),visual:vis});}
const KM27_DEFS=Object.freeze(['1','2','3'].flatMap(z=>KM27_FAM.map(f=>km27Def(f,z))));
let km27Tab='1';
function km27San(r){const o=r&&typeof r==='object'&&!Array.isArray(r)?r:{},I=Number.isSafeInteger;
 const ses=x=>x&&typeof x==='object'&&I(x.reg)&&x.reg>=1&&x.reg<=7&&I(x.at)&&I(x.last)&&x.at>=0&&x.last>=x.at?{reg:x.reg,at:x.at,last:x.last,fee:I(x.fee)&&x.fee>=0?x.fee:0}:null;
 const d=o.b2d&&I(o.b2d.day)&&o.b2d.day>=0?{day:o.b2d.day,used:Math.max(0,Math.min(99,Math.floor(Number(o.b2d.used)||0)))}:{day:0,used:0};
 const log=Array.isArray(o.log)?o.log.filter(x=>x&&typeof x==='object'&&typeof x.b==='string').slice(-KM27.log).map(x=>({t:Math.max(0,Number(x.t)||0),z:String(x.z).slice(0,1),b:x.b.slice(0,32),g:Math.max(0,Math.floor(Number(x.g)||0)),d:Math.max(0,Math.floor(Number(x.d)||0)),i:typeof x.i==='string'?x.i.slice(0,60):'',s:Math.max(0,Math.min(5,Math.floor(Number(x.s)||0)))})):[];
 return {b1:ses(o.b1),b2:ses(o.b2),b2d:d,log};}
function km27St(){return state.bz27=km27San(state.bz27);}
function km27Vip(){return 0;}   // VIP yalnız sunucuda (km_vip_entitlement); çevrim dışı yerel mod VIP0
function km27Fee(reg,vip=km27Vip()){return reg<=1||vip>=KM27.free[reg-1]?0:KM27.fee[reg-1];}
function km27B2Left(now=Date.now()){const z=km27St(),day=km3101Day(now),used=z.b2d.day===day?z.b2d.used:0;return Math.max(0,KM27.b2[Math.min(7,km27Vip())]-used);}
function km27Bosses(reg){return KM27_FAM.filter(f=>f[4]===reg).map(f=>f[0]);}
function km27Ses(z,now=Date.now(),w=state){const s=km27San(w.bz27)['b'+z];if(!s||now<s.at||now-s.last>KM27.idle*1000)return null;return s;}
function km27RegLocked(R,w=state){return w.level<R.min||(R.peri&&!(km3165San(w).lv>0));}
function km27Locked(def,w=state,now=Date.now()){if(def.bz==='3')return w.level<def.level;const s=km27Ses(def.bz,now,w);return !s||s.reg!==def.region||km27RegLocked(KM27_REG[def.region-1],w);}
function km27Admit(z,reg,now=Date.now()){
 if(km388Run||km390Entering||km3131Blocked(state,now)||!state.classId)return {ok:false,why:'busy'};
 const R=KM27_REG[reg-1];if(!R||!['1','2'].includes(z))return {ok:false,why:'input'};
 if(km27RegLocked(R))return {ok:false,why:'level'};if(!km27Bosses(reg).length)return {ok:false,why:'empty'};
 const st=km27St(),cur=km27Ses(z,now);
 if(cur&&cur.reg===reg){const old=state.bz27;st['b'+z]={...cur,last:now};state.bz27=st;if(!save(false,null,true)){state.bz27=old;return {ok:false,why:'save'};}return {ok:true,again:true,fee:0};}
 if(cur)return {ok:false,why:'conflict',reg:cur.reg};
 const old=JSON.parse(JSON.stringify(st)),coins=state.coins,mat=state.materials;let fee=0;
 if(z==='1'){fee=km27Fee(reg);if(fee){const plan=km213WalletPlan(state,'boss-fee',fee,0);if(!plan||!km213WalletApply(state,plan))return {ok:false,why:'gold',fee};}}
 else{if(km27B2Left(now)<1)return {ok:false,why:'rights'};const day=km3101Day(now);st.b2d={day,used:(st.b2d.day===day?st.b2d.used:0)+1};}
 st['b'+z]={reg,at:now,last:now,fee};state.bz27=st;
 if(!save(false,null,true)){state.bz27=old;state.coins=coins;state.materials=mat;return {ok:false,why:'save'};}
 try{syncUI()}catch(e){}return {ok:true,fee};}
function km27Leave(z){const st=km27St(),old=JSON.parse(JSON.stringify(st));st['b'+z]=null;state.bz27=st;if(!save(false,null,true)){state.bz27=old;return false;}return true;}
function km27Touch(z,w=state,now=Date.now()){const st=km27San(w.bz27),s=st['b'+z];if(s&&now>=s.last){st['b'+z]={...s,last:now};w.bz27=st;}}
function km27Card(id,now=Date.now()){const d=KM27_DEFS.find(x=>x.id===id);if(!d||d.bz==='3'||km388Run||km390Entering)return false;
 const x=km3101Status(d,state.bossLife,now),w=km3103Wallet(state,now);if(x.rollback||x.cooldown<=0||w.cards<1||now<w.lastAt||km27Locked(d,state,now))return false;
 const oldW=state.bossWallet,oldL=state.bossLife;w.cards--;w.lastAt=now;state.bossWallet=w;state.bossLife={...km3101San(oldL),[d.id]:{...x.row,lastAt:Math.max(now,x.row.lastAt),readyAt:now}};
 if(!save(false,null,true)){state.bossWallet=oldW;state.bossLife=oldL;return false;}return true;}
function km27Rand(){const a=new Uint32Array(1);crypto.getRandomValues(a);return a[0]/4294967296;}
function km27Pick(w,u){const t=w.reduce((a,b)=>a+b,0);if(t<=0)return 0;let x=u*t;for(let i=0;i<w.length;i++){x-=w[i];if(x<0)return i+1;}return w.length;}
function km27Loot(def,u=km27Rand){const L=KM27_LOOT[def.bz],lv=def.level,tier=km3163Tier(lv);let slot=null,rarity=0,stars=0,extra=0;
 if(u()*100<L.gear){const slots=tier<2?KM332_SLOT_ORDER.slice(0,6):KM332_SLOT_ORDER;slot=slots[Math.min(slots.length-1,Math.floor(u()*slots.length))];rarity=km27Pick(L.rar,u());
  if(rarity===5)stars=km27Pick(KM27_STAR.map((x,i)=>tier>=KM27_STARMIN[i]?x:0),u());}
 if(def.bz==='2')for(let k=0;k<(KM27_EXTRA[def.fam]||0);k++)if(u()*100<L.ex)extra+=1+Math.floor(lv/50);
 return {gold:Math.floor(lv*L.gold),dust:L.mb+Math.floor(lv/50)*L.m50+extra,extra,slot,tier:slot?tier:0,rarity,stars};}
function km27Log(w,def,r){const st=km27San(w.bz27);st.log=[...st.log,{t:Date.now(),z:def.bz,b:def.name,g:r.gold,d:r.dust,i:r.item?r.name:'',s:r.item?(r.stars||0):0}].slice(-KM27.log);w.bz27=st;if(def.bz!=='3')km27Touch(def.bz,w);}
function km27Fmt(s){s=Math.max(0,Math.ceil(s));const m=Math.floor(s/60),x=s%60;return m+':'+String(x).padStart(2,'0');}
function km27Menu(tab=km27Tab){if(km388Run||km390Entering||km395Suspended())return;km27Tab=tab;const body=$('modalBody'),el=$('modal');state.paused=true;km395Release();el.classList.remove('hidden');el.classList.add('km3106open');body.classList.add('km3106body');
 const now=Date.now(),st=km27St(),w=km3103Wallet(state,now),N=n=>Number(n).toLocaleString('tr-TR');
 const tabs=[['1','EKİPMAN'],['2','GELİŞİM'],['3','KİŞİSEL']].map(([k,n])=>`<button class="km27tab${k===tab?' on':''}" data-km27tab="${k}" aria-pressed="${k===tab}">${n}</button>`).join('');
 let h=`<div class="km3106head"><h1>BOSS ZİNDANLARI</h1><button id="km3114HubBack" aria-label="Zindan merkezine dön">‹</button><button id="km3106Close" aria-label="Oyuna dön">×</button></div><div class="km27tabs" role="tablist">${tabs}</div><p class="km27wallet">◆ ${N(state.coins)} altın · ❖ ${N(state.materials)} ruh tozu · VIP ${km27Vip()} (yerel)</p>`;
 if(tab==='3'){const pool=km3101Status(KM388_DUNGEON,state.bossLife,now);
  h+=`<p class="km3106note">Kişisel boss: günde ${KM388_DUNGEON.daily} hak, tüm kişisel bosslarda ortak · giriş ${KM3103_COST} bilet + 1 hak · VIP ek hakkı yok · en yüksek ekipman şansı</p><p class="km27stat" id="km27B3Stat">Hak <b>${pool.remaining}/${KM388_DUNGEON.daily}</b> · Bilet <b>${w.tickets}</b> · Yenileme kartı <b>${w.cards}</b></p>`;
  h+=[KM388_DUNGEON,...KM27_DEFS.filter(d=>d.bz==='3')].map(d=>{const a=km3102Access(d,state,now),lock=state.level<d.level,L=KM27_LOOT['3'];
   const g=d.bz?`Garanti: ${Math.floor(d.level*L.gold)} altın, ${L.mb+Math.floor(d.level/50)*L.m50} ruh tozu · Olası: %${L.gear} ekipman (R${km3163Tier(d.level)})`:'Garanti: 35 altın, 3 ruh tozu · Ödül: Çırak Miğferi';
   return `<article class="km27card${lock?' lock':''}" data-km27def="${d.id}"><div><b>${d.name}</b><small>Sv ${d.level} · ${g}</small></div><button data-km27go="${d.id}" ${a.allowed?'':'disabled'}>${lock?'Sv '+d.level:'GİR'}</button></article>`;}).join('');
 }else{const z=tab,s=km27Ses(z,now);
  h+=z==='1'?`<p class="km3106note">Ekipman Boss Zindanı: günlük sınır yok · ücret bölgeye girişte bir kez (normal altın) · VIP yalnız ücret muafiyeti</p>`
   :`<p class="km3106note">Gelişim Boss Zindanı: günlük giriş hakkı <b id="km27B2Left">${km27B2Left(now)}/${KM27.b2[Math.min(7,km27Vip())]}</b> (VIP0–3: 2 · VIP4–5: 3 · VIP6–7: 4) · tüm bölgelerde ortak · Ekipman zindanıyla paylaşılmaz</p>`;
  if(s){const R=KM27_REG[s.reg-1];h+=`<p class="km27stat" id="km27Open">Açık bölge: <b>${s.reg}. ${R.name}</b> · Sv ${R.min}–${R.max}${s.fee?' · ödenen '+N(s.fee)+' altın':''}</p>`;
   h+=KM27_DEFS.filter(d=>d.bz===z&&d.region===s.reg).map(d=>{const x=km3101Status(d,state.bossLife,now);
    return `<article class="km27card" data-km27def="${d.id}"><div><b>${d.name}</b><small>Sv ${d.level} · yeniden doğma ${Math.round(d.respawn/60)} dk · ${x.cooldown>0?'<span class="km27cd" data-km27at="'+(now+x.cooldown*1000)+'">'+km27Fmt(x.cooldown)+'</span>':'HAZIR'}</small></div>${x.cooldown>0&&w.cards>0?`<button data-km27card="${d.id}">KART</button>`:''}<button data-km27go="${d.id}" ${x.cooldown>0?'disabled':''}>SAVAŞ</button></article>`;}).join('');
   h+=`<button class="outlined km27leave" id="km27Leave">BÖLGEDEN ÇIK</button>`;
  }else h+=KM27_REG.map(R=>{const fee=z==='1'?km27Fee(R.n):0,lock=km27RegLocked(R),empty=!km27Bosses(R.n).length;
    return `<article class="km27card${lock||empty?' lock':''}" data-km27region="${R.n}"><div><b>${R.n}. ${R.name}</b><small>${R.peri?'Peri 1–100':'Sv '+R.min+'–'+R.max} · ${z==='1'?(fee?N(fee)+' altın':'Ücretsiz')+(R.n>1?' · VIP'+KM27.free[R.n-1]+'+ ücretsiz':''):'1 giriş hakkı'}${empty?' · bu bölgenin bossları henüz yok':''}</small></div><button data-km27reg="${R.n}" ${lock||empty?'disabled':''}>${lock?(R.peri?'Peri':'Sv '+R.min):empty?'YAKINDA':'GİR'}</button></article>`;}).join('');
 }
 const log=st.log.slice(-5).reverse();
 h+=`<h3>Son ganimet</h3>`+(log.length?log.map(x=>`<p class="km27log">${new Date(x.t).toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'})} · ${['','Ekipman','Gelişim','Kişisel'][+x.z]||''} · ${km364Escape(x.b)} · +${x.g} altın +${x.d} toz${x.i?' · '+km364Escape(x.i)+(x.s?' '+x.s+'★':''):''}</p>`).join(''):'<p class="km3126note">Henüz ganimet yok.</p>');
 body.innerHTML=h;$('km3106Close').onclick=closeModal;$('km3114HubBack').onclick=()=>km3106Menu('dungeon');
 body.querySelectorAll('[data-km27tab]').forEach(b=>b.onclick=()=>km27Menu(b.dataset.km27tab));
 body.querySelectorAll('[data-km27reg]').forEach(b=>b.onclick=()=>{const r=km27Admit(tab,+b.dataset.km27reg);notify(r.ok?(r.again?'Açık girişe dönüldü • ücret yok':r.fee?'Bölgeye girildi • -'+N(r.fee)+' altın':'Bölgeye girildi'):({gold:'Altın yetmiyor ('+N(r.fee||0)+' altın)',rights:'Bugünkü Gelişim hakkı bitti',level:'Seviye yetersiz',empty:'Bu bölgede boss yok',conflict:'Önce '+r.reg+'. bölgeden çık',save:'Kayıt başarısız • giriş geri alındı',busy:'Şu an giriş yapılamaz'}[r.why]||'Giriş kapalı'));km27Menu(tab);});
 body.querySelectorAll('[data-km27go]').forEach(b=>b.onclick=async()=>{const d=KM3102_BOSSES.find(x=>x.id===b.dataset.km27go);if(!d)return;b.disabled=true;if(d.bz&&d.bz!=='3')km27Touch(d.bz);const ok=await km388Start(d);if(!ok)km27Menu(tab);});
 body.querySelectorAll('[data-km27card]').forEach(b=>b.onclick=()=>{const ok=km27Card(b.dataset.km27card);notify(ok?'Yenileme kartı kullanıldı • boss hazır':'Kart kullanılamadı');km27Menu(tab);});
 if($('km27Leave'))$('km27Leave').onclick=()=>{const ok=km27Leave(tab);notify(ok?'Bölgeden çıkıldı • yeni giriş yeni '+(tab==='1'?'ücret':'hak'):'Kayıt başarısız');km27Menu(tab);};}
setInterval(()=>{try{const els=document.querySelectorAll('.km27cd');if(!els.length)return;let re=false;els.forEach(e=>{const s=(Number(e.dataset.km27at)-Date.now())/1000;if(s<=0)re=true;else e.textContent=km27Fmt(s);});if(re&&$('modal').classList.contains('km3106open'))km27Menu(km27Tab);}catch(e){}},1000);
"""

CSS = (".km27tabs{display:flex;gap:6px;margin:6px 0}.km27tab{flex:1;min-height:44px;border-radius:10px;font-weight:700}.km27tab.on{outline:2px solid #ffd98a}"
       ".km27wallet,.km27stat{margin:4px 0;font-size:13px}.km27card{display:flex;align-items:center;gap:8px;justify-content:space-between;padding:8px 10px;margin:6px 0;border-radius:12px;background:rgba(20,26,34,.72);border:1px solid rgba(255,255,255,.12)}"
       ".km27card>div{min-width:0;flex:1}.km27card small{display:block;opacity:.86;font-size:12px;overflow-wrap:anywhere}.km27card button{min-height:44px;min-width:64px;flex:0 0 auto}.km27card.lock{opacity:.6}"
       ".km27leave{min-height:44px;width:100%;margin-top:6px}.km27log{font-size:12px;margin:2px 0;overflow-wrap:anywhere}")

def edits():
    F = funcs().replace('%FEES%', json.dumps(FEES))
    return [
 # veri + fonksiyonlar KM3102_BOSSES'ten önce; yeni tanımlar ortak savaş motoruna (km388Start) eklenir
 ("const KM3102_BOSSES=Object.freeze([KM3167_GEAR,KM1101_RES,KM388_DUNGEON,KM3102_ELITE,KM3104_WORLD,...KM3105_TOWER,KM3132_XPA,KM3132_XPD]);",
  F.strip('\n') + "\nconst KM3102_BOSSES=Object.freeze([KM3167_GEAR,KM1101_RES,KM388_DUNGEON,KM3102_ELITE,KM3104_WORLD,...KM3105_TOWER,KM3132_XPA,KM3132_XPD,...KM27_DEFS]);"),
 # B3: kişisel hak 3 → 2, günlük bilet 6 → 4; kazanılmış bilet silinmez (en çok 6)
 ("individual:Object.freeze({time:300,daily:3,respawn:0})", "individual:Object.freeze({time:300,daily:2,respawn:0})"),
 ("KM3103_DAILY_TICKETS=6", "KM3103_DAILY_TICKETS=4"),
 # ekran metinleri yeni kurala (2 hak, günlük 4 bilet, en çok 6)
 ("'Giriş: 2 bilet · Günlük 3 hak'", "'Giriş: 2 bilet · Günlük 2 hak (tüm kişisel bosslarda ortak)'"),
 ("w.tickets+'/6 • Yenileme kartı: '", "w.tickets+' (günlük 4, en çok 6) • Yenileme kartı: '"),
 (".tickets}/6 • Yenileme kartı:", ".tickets} (günlük 4, en çok 6) • Yenileme kartı:"),
 ("else if(def.kind==='individual'){const w=km3103Wallet(state,now);if(w.tickets>=KM3103_COST){row.group='active';row.text='Bilet '+w.tickets+'/'+KM3103_DAILY_TICKETS+' · giriş '+KM3103_COST+' bilet';}else{row.group='done';row.text='Bilet '+w.tickets+'/'+KM3103_DAILY_TICKETS+' · yenilenme';row.at=reset;}}",
  "else if(def.kind==='individual'){const w=km3103Wallet(state,now),x=km3101Status(def,state.bossLife,now),hk='Hak '+x.remaining+'/'+def.daily+' · Bilet '+w.tickets;if(w.tickets>=KM3103_COST&&x.remaining>0){row.group='active';row.text=hk+' · giriş '+KM3103_COST+' bilet';}else{row.group='done';row.text=hk+' · yenilenme';row.at=reset;}}"),
 ("source:'Günlük 6 bilet yenilenir'", "source:'Her gün 4 bilete tamamlanır (birikmiş bilet en çok 6)'"),
 ("tickets:Math.max(0,6-2*(old&&old.day>=day?old.used:0))", "tickets:Math.max(0,KM3103_DAILY_TICKETS-KM3103_COST*(old&&old.day>=day?old.used:0))"),
 ("if(now>=w.lastAt&&day>w.day){w.day=day;w.tickets=KM3103_DAILY_TICKETS;}", "if(now>=w.lastAt&&day>w.day){w.day=day;w.tickets=Math.min(6,Math.max(w.tickets,KM3103_DAILY_TICKETS));}"),
 ("if(def.kind==='individual'){if(w.tickets<KM3103_COST)return null;w.tickets-=KM3103_COST;}", "if(def.kind==='individual'||def.kind==='bz3'){if(w.tickets<KM3103_COST)return null;w.tickets-=KM3103_COST;}"),
 ("def.kind!=='individual'||w.giftDay===w.day", "(def.kind!=='individual'&&def.kind!=='bz3')||w.giftDay===w.day"),
 ("const ticketOK=def.kind!=='individual'||w.tickets>=KM3103_COST;", "const ticketOK=(def.kind!=='individual'&&def.kind!=='bz3')||w.tickets>=KM3103_COST;"),
 # ortak hak havuzu: def.pool (B3 → seal_trial) hak/zafer/iade kayıtlarında aynı anahtar
 ("const day=km3101Day(now),prev=km3101San(ledger)[def.id]||{day,used:0,readyAt:0,lastAt:0,wins:0};", "const day=km3101Day(now),prev=km3101San(ledger)[def.pool||def.id]||{day,used:0,readyAt:0,lastAt:0,wins:0};"),
 ("return {...km3101San(ledger),[def.id]:{...info.row,used:info.row.used+1,lastAt:now}};", "return {...km3101San(ledger),[def.pool||def.id]:{...info.row,used:info.row.used+1,lastAt:now}};"),
 ("return {...km3101San(ledger),[def.id]:{...row,lastAt:at,wins:row.wins+1,readyAt:at+def.respawn*1000}};", "return {...km3101San(ledger),[def.pool||def.id]:{...row,lastAt:at,wins:row.wins+1,readyAt:at+def.respawn*1000}};"),
 ("prev:{row:oldLedger[def.id]||null", "prev:{row:oldLedger[def.pool||def.id]||null"),
 ("const life=km3101San(state.bossLife);if(e.prev.row)life[e.id]=e.prev.row;else delete life[e.id];",
  "const life=km3101San(state.bossLife),lk=KM3102_BOSSES.find(d=>d.id===e.id)?.pool||e.id;if(e.prev.row)life[lk]=e.prev.row;else delete life[lk];"),
 # erişim: B1/B2 yalnız açık bölge girişinde; B3 boss seviyesi
 ("const locked=!km203HasMission(world,def.unlock)||", "const locked=(def.bz?km27Locked(def,world,now):false)||!km203HasMission(world,def.unlock)||"),
 # ganimet ve günlük
 ("function km3107Loot(def){\n", "function km3107Loot(def){\n if(def.bz)return km27Loot(def);\n"),
 ("world.coins+=result.gold;world.materials+=result.dust;run.reward=result;", "world.coins+=result.gold;world.materials+=result.dust;run.reward=result;if(run.def.bz)km27Log(world,run.def,result);"),
 ("const spend=['forge','fusion','gem-craft','appearance','companion','fate'].includes(route)", "const spend=['forge','fusion','gem-craft','appearance','companion','fate','boss-fee'].includes(route)"),
 # kayıt (isteğe bağlı alan)
 ("cap106:src.classId?km1106San(src.cap106,src):null,", "cap106:src.classId?km1106San(src.cap106,src):null,bz27:src.classId?km27San(src.bz27):null,"),
 ("state.cap106=null;", "state.cap106=null;state.bz27=null;"),
 ("state.cap106=km1106San(old.cap106,old);", "state.cap106=km1106San(old.cap106,old);state.bz27=km27San(old.bz27);"),
 # menü: zindan merkezinde tek Boss Zindanları girişi (üç sekme)
 ("<button id=\"km3114DungeonTower\" class=\"km3114hubcard\">",
  "<button id=\"km27Hub\" class=\"km3114hubcard\"><b>⚔ BOSS ZİNDANLARI</b><small>Ekipman • Gelişim • Kişisel</small><span>Bölge ve boss seç ›</span></button><button id=\"km3114DungeonTower\" class=\"km3114hubcard\">"),
 ("$('km3114DungeonBoss').onclick=()=>km3106Menu('boss','individual');", "$('km3114DungeonBoss').onclick=()=>km3106Menu('boss','individual');$('km27Hub').onclick=()=>km27Menu('1');"),
 (".km1103box p{margin:0;font-size:12.5px}.km1103box button{min-height:44px}", ".km1103box p{margin:0;font-size:12.5px}.km1103box button{min-height:44px}" + CSS),
]

def sha(b): return hashlib.sha256(b).hexdigest()
if __name__ == '__main__':
    if sys.argv[1] == '--revert':
        s = open(sys.argv[2], encoding='utf-8').read()
        fees = json.loads(s.split('fee:Object.freeze(', 1)[1].split(')', 1)[0]); FEES[:] = fees
        for a, b in reversed(edits()):
            assert s.count(b) == 1, b[:80]; s = s.replace(b, a)
        out = s.encode('utf-8'); assert sha(out) == BASE, 'revert mismatch'
        open(sys.argv[3], 'wb').write(out); print('reverted', sha(out)); sys.exit()
    raw = open(sys.argv[1], 'rb').read(); assert sha(raw) == BASE, 'base mismatch ' + sha(raw)
    s = raw.decode('utf-8')
    for a, b in edits():
        assert s.count(a) == 1, ('anchor', a[:80], s.count(a)); s = s.replace(a, b)
    out = s.encode('utf-8'); open(sys.argv[2], 'wb').write(out); print('V27', sha(out), len(out), 'fees', FEES)
