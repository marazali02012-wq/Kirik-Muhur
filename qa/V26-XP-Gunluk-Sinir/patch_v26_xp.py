"""V26: KFS referanslı XP modeli (kullanıcı onayı 06.12.2026).
 1) Günlük karakter seviye sınırı: karakter günü 1 = Sv20, her gün +10 (Sv500'e kadar). Sınırda XP en çok 10 seviyelik
    birikir (cap106.bank), ertesi gün sınır açılınca seviyeye çevrilir. Peri (Sv500+) etkilenmez.
    Eski kayıt: born = bugün - ceil((Sv-20)/10) (mevcut seviye her zaman sınırın içinde). Saklanan born asla değiştirilmez.
 2) XP Zindanı: 150 sn boyunca sürekli dalga (dalga başına min(4, dalga+1) rakip). Öldürme başına XP =
    floor(L*95*0.8/9*zorluk.xp), L = min(başlangıç Sv, bir üst zorluğun açılış Sv'si). Süre sonunda ayakta = zafer, öldürme
    kadar XP. Ölüm / çıkış = 0 XP. Arena zafer ödülü de aynı L kırpmasını kullanır.
 3) Sınav Mührü altınla: günde en çok 2 (1. Sv*40, 2. Sv*80 altın). Bilet girişi günlük 2 sınırı aynen. VIP yok.
usage: patch_v26_xp.py <v25.html> <v26.html>   (ters: --revert <v26.html> <v25.html>)"""
import hashlib, sys
BASE = '9625eaefbc98244b3012359615c233f3f130f2f38299dd142d54422f2d4add32'
FUNCS = r"""
// V26 (1106): KFS-style daily character level cap + continuous XP dungeon waves + gold Sınav Mührü.
const KM1106=Object.freeze({base:10,step:10,bankLv:10,first:20,buy:2,mul:[40,80],maxWave:999});
function km1106CapAt(born,today){return Math.min(KM3132_CAP,KM1106.base+KM1106.step*Math.max(1,today-born+1));}
function km1106BankMax(lv){let s=0;for(let l=lv;l<lv+KM1106.bankLv;l++)s+=95*l;return s;}
function km1106San(raw,w,now=Date.now()){const r=raw&&typeof raw==='object'&&!Array.isArray(raw)?raw:{},today=km3101Day(now),lv=Math.max(1,Math.min(KM3132_CAP,Math.floor(Number(w?.level)||1)));
 const born=Number.isSafeInteger(r.born)&&r.born>0&&r.born<=today+1?r.born:today-Math.max(0,Math.ceil((lv-KM1106.first)/KM1106.step));
 const bank=Number.isSafeInteger(r.bank)&&r.bank>0?Math.min(r.bank,km1106BankMax(lv)):0;return {born,bank};}
function km1106Cap(w,now=Date.now()){const c=km1106San(w?.cap106,w,now);return {...c,cap:km1106CapAt(c.born,km3101Day(now))};}
function km1106Room(w,c){let L=w.level,x=w.xp,r=0;if(L<c.cap){r+=95*L-x;for(let l=L+1;l<c.cap;l++)r+=95*l;x=0;L=c.cap;}r+=Math.max(0,95*L-1-x);r+=Math.max(0,km1106BankMax(L)-c.bank);return Math.max(0,r);}
function km1106Apply(w,add,now=Date.now()){const c=km1106Cap(w,now),old=w.level;w.xp+=add+c.bank;c.bank=0;
 while(w.level<KM3132_CAP&&w.level<c.cap&&w.xp>=w.level*95){w.xp-=w.level*95;w.level++;}
 if(w.level===KM3132_CAP)w.xp=0;else if(w.xp>=w.level*95){c.bank=Math.min(w.xp-(w.level*95-1),km1106BankMax(w.level));w.xp=w.level*95-1;}
 w.cap106={born:c.born,bank:c.bank};return {levels:w.level-old,capped:c.bank>0,cap:c.cap};}
let km1106Told=-1;
function km1106Note(r,now=Date.now()){const day=km3101Day(now);if(r&&r.capped&&km1106Told!==day){km1106Told=day;try{notify('Günlük seviye sınırı Sv '+r.cap+' • XP birikiyor, yarın açılır')}catch(e){}}}
function km1106Lift(now=Date.now()){if(state.mode!=='game'||!state.classId||state.level>=KM3132_CAP||km388Run||km390Entering||km325SaveBlocked||km202Tx)return false;
 const c=km1106Cap(state,now);if(!c.bank||state.level>=c.cap||km3132Blocked(state,now))return false;
 const old={level:state.level,xp:state.xp,cap106:state.cap106,player:{...state.player}},r=km1106Apply(state,0,now);if(!r.levels){Object.assign(state,old);return false;}
 baseStats();state.player.hp=state.player.maxHp;state.player.mp=state.player.maxMp;
 if(!save(false,null,true)){Object.assign(state,old);return false;}try{syncUI()}catch(e){}notify('Günlük seviye sınırı açıldı • Sv '+state.level);return true;}
setInterval(()=>{try{km1106Lift()}catch(e){}},15000);document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')setTimeout(()=>{try{km1106Lift()}catch(e){}},1500)});
function km1106Tier(lv,i){const nx=KM3132_DIFF[(Number.isInteger(i)?i:0)+1];return nx?Math.min(lv,nx.lv):lv;}
function km1106Count(wave){return Math.min(4,wave+1);}
function km1106Kills(run){if(!run||run.def?.kind!=='xpdungeon')return 0;let k=0;for(let w=1;w<run.wave;w++)k+=km1106Count(w);return k+state.enemies.filter(e=>e.dead&&String(e.id).startsWith('km3132-'+run.wave+'-')).length;}
function km1106PerKill(def,lv,i){const dm=KM3132_DIFF[i]||KM3132_DIFF[0];return Math.max(1,Math.floor(km1106Tier(lv,i)*95*8*Math.round(dm.xp*100)/9000));}
function km1106RunPrize(run,di){return run.def.kind==='xpdungeon'?km1106Kills(run)*km1106PerKill(run.def,run.startLevel,di):km3132DiffPrize(run.def,run.startLevel,di);}
function km1106Price(w=state,j=km1103San(w.jade110)){return j.buy<KM1106.buy?Math.max(1,w.level)*KM1106.mul[j.buy]:0;}
function km1106Buy(now=Date.now()){
 if(!state.classId||km388Run||km390Entering||km325SaveBlocked)return {ok:false,why:'busy'};if(!km1103Open())return {ok:false,why:'locked'};if(km1103Blocked(state,now))return {ok:false,why:'clock'};
 const j=km1103San(state.jade110,now);if(j.buy>=KM1106.buy)return {ok:false,why:'limit'};if(j.tick+1>KM1103.tcap)return {ok:false,why:'full'};
 const price=km1106Price(state,j),plan=km213WalletPlan(state,'fusion',price,0);if(!plan)return {ok:false,why:'gold'};
 const old={jade110:state.jade110,coins:state.coins,materials:state.materials};if(!km213WalletApply(state,plan))return {ok:false,why:'gold'};
 j.buy++;j.tick++;j.lastAt=Math.max(j.lastAt,now);state.jade110=j;
 if(!save(false,null,true)){Object.assign(state,old);return {ok:false,why:'save'};}try{syncUI()}catch(e){}return {ok:true,price};}
function km1106BuyBtn(){const j=km1103San(state.jade110),p=km1106Price(state,j),ok=km1103Open()&&!km1103Blocked()&&j.buy<KM1106.buy&&state.coins>=p;return `<button class="outlined" id="km1106Buy" ${ok?'':'disabled'}>${j.buy>=KM1106.buy?'Bugünkü altın alımı doldu ('+j.buy+'/'+KM1106.buy+')':'ALTINLA AL · '+p+' altın ('+j.buy+'/'+KM1106.buy+')'}</button>`;}
"""
EDITS = [
 ("function km3132Award(w,n,source,now=Date.now()){", FUNCS.strip('\n') + "\nfunction km3132Award(w,n,source,now=Date.now()){"),
 ("const granted=Math.min(allowed,room);if(!granted)return {xp:0,levels:0};",
  "const c106=km1106Cap(w,now),granted=Math.min(allowed,room,km1106Room(w,c106));if(!granted){km1106Note({capped:true,cap:c106.cap},now);return {xp:0,levels:0,capped:true};}"),
 ("w.xp+=granted;while(w.level<KM3132_CAP&&w.xp>=w.level*95){w.xp-=w.level*95;w.level++;}if(w.level===KM3132_CAP)w.xp=0;",
  "const r106=km1106Apply(w,granted,now);km1106Note(r106,now);"),
 # Sınırda kırpılan ödül sonuç ekranında "sınırda birikti" olarak görünür (regresyon testinde bulundu: capped düşüyordu).
 ("return {xp:granted,levels:w.level-old};", "return {xp:granted,levels:w.level-old,capped:r106.capped||granted<Math.min(allowed,room)};"),
 ("jade110:src.jade110?km1103San(src.jade110):null,", "jade110:src.jade110?km1103San(src.jade110):null,cap106:src.classId?km1106San(src.cap106,src):null,"),
 ("state.jade110=old.jade110?km1103San(old.jade110):null;", "state.jade110=old.jade110?km1103San(old.jade110):null;state.cap106=km1106San(old.cap106,old);"),
 ("state.jade110=null;state.entry1104=null;", "state.jade110=null;state.cap106=null;state.entry1104=null;"),
 ("used:d>=day?km3131Int(r.used,KM1103.daily):0,", "used:d>=day?km3131Int(r.used,KM1103.daily):0,buy:d>=day?km3131Int(r.buy,2):0,"),
 ("function km3132DiffPrize(def,lv,i){return Math.max(1,Math.floor(km3132Prize(def,lv)*", "function km3132DiffPrize(def,lv,i){return Math.max(1,Math.floor(km3132Prize(def,km1106Tier(lv,i))*"),
 ("const count=dungeon?wave+1:1;", "const count=dungeon?km1106Count(wave):1;"),
 ("const result=km3132Award(w,km3132DiffPrize(run.def,run.startLevel,di),run.def.kind);", "const kills=km1106Kills(run),result=km3132Award(w,km1106RunPrize(run,di),run.def.kind);"),
 ("run.reward={xp:result.xp,levels:result.levels,diff:di,first};", "run.reward={xp:result.xp,levels:result.levels,diff:di,first,kills,capped:!!result.capped};"),
 ("if(km3132IsXP(km388Run.def)&&km388Run.wave<km388Run.def.waves){km388Run.wave++;km3132Spawn(km388Run);km1105Write();notify('Dalga '+km388Run.wave+'/'+km388Run.def.waves);}",
  "if(km388Run.def.kind==='xpdungeon'&&km388Run.wave<KM1106.maxWave){km388Run.wave++;km3132Spawn(km388Run);km1105Write();notify('Dalga '+km388Run.wave+' • '+km1106Kills(km388Run)+' öldürme');}else if(km3132IsXP(km388Run.def)&&km388Run.wave<km388Run.def.waves){km388Run.wave++;km3132Spawn(km388Run);km1105Write();notify('Dalga '+km388Run.wave+'/'+km388Run.def.waves);}"),
 ("function km388Finish(status){if(!km388Run||km388Run.status!=='active'||!['won','lost','timeout'].includes(status))return false;",
  "function km388Finish(status){if(!km388Run||km388Run.status!=='active'||!['won','lost','timeout'].includes(status))return false;if(status==='timeout'&&km388Run.def.kind==='xpdungeon'&&state.player.hp>0)status='won';"),
 ("if(!I(raw.wave,1,d.waves)", "if(!I(raw.wave,1,d.kind==='xpdungeon'?KM1106.maxWave:d.waves)"),
 ("raw.en.length!==(d.kind==='xpdungeon'?raw.wave+1:1)", "raw.en.length!==(d.kind==='xpdungeon'?km1106Count(raw.wave):1)"),
 ("<dt>Zafer ödülü</dt><dd>${prize} XP · tavanla sınırlı</dd>",
  "${def.kind==='xpdungeon'?`<dt>Öldürme başına</dt><dd>${km1106PerKill(def,state.level,di)} XP · ${km1106Tier(state.level,di)<state.level?'bu zorlukta Sv '+km1106Tier(state.level,di)+' değeri':'süre boyunca dalga'}</dd>`:`<dt>Zafer ödülü</dt><dd>${prize} XP · tavanla sınırlı</dd>`}"),
 ("<dt>Normal av XP</dt><dd>${d.used}/${d.budget} bugün</dd>",
  "<dt>Normal av XP</dt><dd>${d.used}/${d.budget} bugün</dd><dt>Günlük seviye sınırı</dt><dd>${(()=>{const c=km1106Cap(state);return 'Sv '+c.cap+(c.bank?' · '+c.bank+' XP birikti':'')+' · her gün +10';})()}</dd>"),
 ("Hak girişte düşer. Yenilgi, süre dolması ve çıkışta XP verilmez.",
  "Hak girişte düşer. ${def.kind==='xpdungeon'?'Süre bitince ayaktaysan öldürdüğün kadar XP alırsın; ölüm ve çıkışta XP yok.':'Yenilgi, süre dolması ve çıkışta XP verilmez.'}"),
 ("'3 dalga · Günde 2 hak · XP ödülü'", "'150 sn dalga · Günde 2 hak · öldürme XP'"),
 ("${key==='dungeon'?'3 dalga · PvE':'Tek rakip · PvE'}", "${key==='dungeon'?'150 sn sürekli dalga · PvE':'Tek rakip · PvE'}"),
 ("`Dalga ${km388Run.wave}/${km388Run.def.waves} · Kalan ${state.enemies.filter(e=>!e.dead).length}`",
  "(km388Run.def.kind==='xpdungeon'?`Dalga ${km388Run.wave} · ${km1106Kills(km388Run)} öldürme · +${km1106RunPrize(km388Run,km3132DiffOf(km388Run))} XP`:`Dalga ${km388Run.wave}/${km388Run.def.waves} · Kalan ${state.enemies.filter(e=>!e.dead).length}`)"),
 ("notify(resume?def.name+' • kaldığın yerden devam · Dalga '+km388Run.wave+'/'+def.waves:def.name+' başladı')",
  "notify(resume?def.name+' • kaldığın yerden devam · Dalga '+km388Run.wave+(def.kind==='xpdungeon'?'':'/'+def.waves):def.name+' başladı')"),
 ("Dalga ${L.wave}/${d.waves}", "Dalga ${L.wave}${d.kind==='xpdungeon'?'':'/'+d.waves}"),
 ("`+${r.reward?.xp||0} XP`", "`+${r.reward?.xp||0} XP${d.kind==='xpdungeon'?' · '+(r.reward?.kills||0)+' öldürme':''}${r.reward?.capped?' · sınırda birikti':''}`"),
 (".km1103box p{margin:0;font-size:12.5px}", ".km1103box p{margin:0;font-size:12.5px}.km1103box button{min-height:44px}"),
 ("<button class=\"outlined\" id=\"km1103Craft\">BİLET ÜRET ›</button></div>`;}", "${km1106BuyBtn()}<button class=\"outlined\" id=\"km1103Craft\">BİLET ÜRET ›</button></div>`;}"),
 ("$('km1103Craft').onclick=()=>km1103UI('xpd');}return v;};",
  "$('km1103Craft').onclick=()=>km1103UI('xpd');if($('km1106Buy'))$('km1106Buy').onclick=()=>{const r=km1106Buy();notify(r.ok?'+1 Sınav Mührü • -'+r.price+' altın':{gold:'Altın yetmiyor',limit:'Bugünkü altın alımı doldu',clock:'Cihaz saatini kontrol et',save:'Kayıt başarısız • alım geri alındı',full:'Sınav Mührü sınırı dolu'}[r.why]||'Alım şu an kapalı');km3132Detail(def);};}return v;};"),
]
FULL = None
def sha(b): return hashlib.sha256(b).hexdigest()
if sys.argv[1] == '--revert':
    s = open(sys.argv[2], encoding='utf-8').read()
    for a, b in reversed(EDITS):
        assert s.count(b) == 1, b[:80]; s = s.replace(b, a)
    out = s.encode('utf-8'); assert sha(out).startswith(BASE), 'revert mismatch'
    open(sys.argv[3], 'wb').write(out); print('reverted', sha(out)); sys.exit()
raw = open(sys.argv[1], 'rb').read(); assert sha(raw).startswith(BASE), 'base mismatch ' + sha(raw)
s = raw.decode('utf-8')
for a, b in EDITS:
    assert s.count(a) == 1, ('anchor', a[:80], s.count(a)); s = s.replace(a, b)
out = s.encode('utf-8'); open(sys.argv[2], 'wb').write(out); print('V26', sha(out), len(out))
