"""Hash-gated 12.x patch: real daily hunt orders (V12 -> V13).

Proposed values (user: "Listeden devam bitir hepsini"); all in KM122:
  * opens after the 1st main mission (same gate as the daily plan);
  * each Turkey day (00:00, km3101Day) up to 3 orders are drawn from the creatures that
    really spawn in an open zone: Gölge/Ruh Ormanı (from 0), Taş Nöbetçi/Kırık Tapınak (2),
    Diken Kurdu/Ruh Ormanı (10), Kül Kıvılcımı/Kül Geçidi (10); the pool is rotated by day;
    orders are fixed for the day, new zones join the next day's orders;
  * order i needs 6/8/10 kills of that creature in that zone (outside story/boss);
  * reward on claim, once: gold = coin*need*2, dust = 2+2i, XP = floor(Sv*95*(0.10+0.05i)) +
    creature XP*need, granted as 'side' XP (not the capped field-hunt budget);
  * claim = one strict save; a failed save rolls back gold, dust, XP, level and the order;
  * device clock moved back: counting and claiming stop (same rule as the event ledger);
  * "Avla" starts a real auto hunt (the same auto battle as the growth hunt): the hero walks to the
    order zone, fights there, respawns the zone when empty and stops when the order is full; the
    quest button, a side quest, a map route, the growth hunt, a dungeon or manual mode cancel it.
usage: python3 patch_daily_hunt.py <V12 index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path
BASE = '5afc79d8bc315a9412a0f595bc745958628a15bfa8c59b16ad705cba42873b7c'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
CORE = r"""// 12.2: daily hunt orders. Real creatures in open zones, fixed per Turkey day, one strict claim each.
const KM122=Object.freeze({open:1,count:Object.freeze([6,8,10]),slots:3});
const KM122_POOL=Object.freeze([{t:'shade',z:'forest',from:0},{t:'sentinel',z:'arena',from:2},{t:'thorn',z:'forest',from:10},{t:'wisp',z:'ashpass',from:10}].map(Object.freeze));
const KM122_ZONE=Object.freeze({forest:'Ruh Ormanı',arena:'Kırık Tapınak',ashpass:'Kül Geçidi'});
function km122Open(w=state){return !!w?.classId&&km203Progress(w).completed>=KM122.open;}
function km122Pool(w){return KM122_POOL.filter(p=>Number(w.missionIndex)>=p.from&&km203Rule(w,KM326_UNLOCK[p.z]).open);}
function km122Pick(w,day){const pool=km122Pool(w),n=pool.length;return Array.from({length:Math.min(KM122.slots,n)},(_,i)=>{const p=pool[(day+i)%n];return {t:p.t,z:p.z,need:KM122.count[i],n:0,c:false};});}
function km122San(raw){if(!raw||typeof raw!=='object'||Array.isArray(raw))return null;const list=Array.isArray(raw.list)?raw.list.slice(0,KM122.slots).map((o,i)=>{const p=KM122_POOL.find(p=>p.t===o?.t&&p.z===o?.z),need=KM122.count[i],n=km3131Int(o?.n,need);return p?{t:p.t,z:p.z,need,n,c:o.c===true&&n>=need}:null;}):[];return {day:km3131Int(raw.day,10000000),lastAt:km3131Int(raw.lastAt,Number.MAX_SAFE_INTEGER),list:list.includes(null)?[]:list};}
function km122Blocked(w=state,now=Date.now()){const r=w?.hunt122;return !!r&&(now<Number(r.lastAt||0)||km3101Day(now)<Number(r.day||0));}
function km122Ledger(w=state,now=Date.now()){const r=km122San(w.hunt122)||{day:0,lastAt:0,list:[]},day=Math.max(km3101Day(now),r.day,km3101Day(r.lastAt)),same=r.day===day&&r.list.length>0;return {day,lastAt:Math.max(r.lastAt,now),list:same?r.list:km122Open(w)?km122Pick(w,day):[]};}
function km122Reward(o,i,w=state){const cr=KM326_CREATURES[o.t],lv=Math.max(1,Math.min(500,Number(w.level)||1));return {gold:cr.coin*o.need*2,dust:2+2*i,xp:Math.floor(lv*95*(0.10+0.05*i))+cr.xp*o.need};}
function km122Kill(type,now=Date.now()){if(!km122Open()||km122Blocked(state,now))return;const d=km122Ledger(state,now),o=d.list.find(o=>o.t===type&&o.z===state.zone&&!o.c&&o.n<o.need);if(!o)return;o.n++;state.hunt122=d;notify('Av emri · '+KM326_CREATURES[o.t].name+': '+o.n+'/'+o.need+(o.n>=o.need?' • Etkinlik › Günlük':''));}
function km122Claim(i,now=Date.now()){
 if(!state.classId||km388Run||km390Entering||km325SaveBlocked||state.player.hp<=0)return {ok:false,why:'busy'};
 if(km122Blocked(state,now)||km3132Blocked(state,now))return {ok:false,why:'clock'};
 const d=km122Ledger(state,now),o=d.list[i];if(!o||o.c||o.n<o.need)return {ok:false,why:'locked'};
 const r=km122Reward(o,i),plan=km213WalletPlan(state,'event-reward',r.gold,r.dust);if(!plan)return {ok:false,why:'wallet'};
 const old={hunt122:state.hunt122,coins:state.coins,materials:state.materials,level:state.level,xp:state.xp,peri165:state.peri165?JSON.parse(JSON.stringify(state.peri165)):state.peri165,player:{...state.player}};
 if(!km213WalletApply(state,plan))return {ok:false,why:'wallet'};
 o.c=true;state.hunt122=d;const x=km3132Award(state,r.xp,'side',now);if(x.levels){baseStats();state.player.hp=state.player.maxHp;state.player.mp=state.player.maxMp;}
 if(!save(false,null,true)){Object.assign(state,old);return {ok:false,why:'save'};}
 km331Gain([['◆','Altın',r.gold],['❖','Ruh tozu',r.dust],['✦','XP',x.xp]]);syncUI();return {ok:true,gold:r.gold,dust:r.dust,xp:x.xp,levels:x.levels};
}
function km122Html(){
 const now=Date.now();if(!km122Open())return `<h3>Günlük av emirleri</h3><article class="km3131card km122card"><div><b>Av emirleri kilitli</b><small>1. ana görevi bitir</small></div><button disabled>Kilitli</button></article>`;
 const blocked=km122Blocked(state,now),d=km122Ledger(state,now);
 return `<h3>Günlük av emirleri</h3>${d.list.map((o,i)=>{const cr=KM326_CREATURES[o.t],r=km122Reward(o,i),done=o.n>=o.need;return `<article class="km3131card km122card" data-km122order="${i}"><div><b>${cr.name} avı · ${KM122_ZONE[o.z]}</b><small>◆ ${r.gold} altın · ❖ ${r.dust} ruh tozu · ✦ ${r.xp} XP</small><progress value="${o.n}" max="${o.need}"></progress><small>${o.n}/${o.need} av</small></div>${o.c?'<button disabled>Alındı</button>':done?`<button data-km122claim="${i}" ${blocked?'disabled':''}>${blocked?'Saat hatası':'Al'}</button>`:`<button data-km122hunt="${i}" ${blocked||km388Run?'disabled':''}>${km122Go===i?'Avlanıyor':'Avla'}</button>`}</article>`;}).join('')}<p class="km3126note">Emirler Türkiye saatiyle 00.00'da yenilenir. Avla: kahraman bölgeye yürür ve otomatik avlanır; görev düğmesi avı durdurur. Yalnız yazılı bölgedeki av sayılır; yeni açılan bölgeler ertesi günün emirlerine katılır.</p>`;
}
function km3131Week(day){"""
AUTO = r"""
// 12.2: "Avla" — real auto hunt for one daily order (same auto battle as the growth hunt); not saved, never resumes by itself.
let km122Go=null;
function km122Stop(msg){const was=km122Go!==null;km122Go=null;if(state.mapRoute?.id==='km122Hunt')state.mapRoute=null;if(was){stopMissionMovement();if(msg)notify(msg);}}
function km122Start(i){const d=km122Ledger(),o=d.list[i];if(!km122Open()||!o||o.c||o.n>=o.need||km122Blocked()||km388Run||km390Entering||state.player.hp<=0||!km326Unlocked(o.z))return false;
 state.km3130Train=false;state.km3125Side=null;km3156Resume();stopMissionMovement();state.mapRoute=null;state.targetId=null;km122Go=i;closeModal();notify('Av emri: '+KM326_CREATURES[o.t].name+' · '+KM122_ZONE[o.z]);syncUI();return true;}
function km122Status(){const o=km122Ledger().list[km122Go];return !o?'':state.zone!==o.z?'↝ AV EMRİNE GİDİLİYOR: '+KM122_ZONE[o.z]:'⚔ AV EMRİ • '+o.n+'/'+o.need;}
function km122Tick(){const o=km122Ledger().list[km122Go];
 if(!o||o.c||km122Blocked()||!km326Unlocked(o.z)){km122Stop('Av emri durdu');return false;}
 if(o.n>=o.need){km122Stop('Av emri tamam: '+KM326_CREATURES[o.t].name+' · Etkinlik › Günlük');syncUI();return false;}
 state.autoPath=false;
 if(state.zone!==o.z){state.autoBattle=false;const sp=KM326_SPAWNS[o.z].find(s=>s.type===o.t)||KM326_SPAWNS[o.z][0];if(!state.mapRoute)state.mapRoute={zone:o.z,x:sp.x,y:sp.y,id:'km122Hunt'};return true;}
 if(state.mapRoute?.id==='km122Hunt'){state.mapRoute=null;moveTarget=null;path=[];}
 const live=state.enemies.filter(e=>!e.dead&&e.type===o.t);
 if(!live.length&&state.navDelay<=0){state.enemies=enemiesFor(o.z);state.navDelay=2;state.targetId=null;moveTarget=null;path=[];}
 state.autoBattle=true;const p=state.player;if(p.hp/p.maxHp<.65&&p.healCd<=0&&p.mp>=15)heal();return true;}
{const cancel=f=>function(...a){km122Stop();return f.apply(this,a)};
 km3156Suspend=cancel(km3156Suspend);km327Route=cancel(km327Route);km3130Start=cancel(km3130Start);km388Start=cancel(km388Start);
 const tb=$('trackBtn'),tf=tb.onclick;tb.onclick=function(e){if(km122Go!==null){km122Stop('Av emri durduruldu');km3156Suspend(false);syncUI();return;}return tf.call(this,e)};
 const su=syncUI;syncUI=function(){su();if(km122Go===null||!state.classId||km388Run)return;const o=km122Ledger().list[km122Go];if(!o)return;const hd=$('questPanel').querySelector('.km3118questhead span');if(hd)hd.textContent='AV EMRİ';$('questStatus').textContent=km122Status();$('questTitle').textContent=KM326_CREATURES[o.t].name+' avı';$('questDesc').textContent=KM122_ZONE[o.z]+' · Günlük av emri';$('trackBtn').textContent='AV EMRİ / DURDUR';};}
"""
LAST = "if(b&&b.disabled===a.allowed){b.disabled=!a.allowed;b.textContent=a.allowed?'MÜCADELEYE GİR':'GİRİŞ KAPALI';}},1000);\n</script>\n</body></html>"
pairs = [
("function km3131Week(day){", CORE),
("if(!e.boss&&!KM326_CREATURES[e.type]?.story)km3131Count(state,'hunt');",
 "if(!e.boss&&!KM326_CREATURES[e.type]?.story){km3131Count(state,'hunt');km122Kill(e.type);}"),
("<h3>Çevrim dışı eğitim</h3>", "${km122Html()}<h3>Çevrim dışı eğitim</h3>"),
("body.querySelectorAll('[data-km3131tab]').forEach(b=>b.onclick=()=>km3124Category('event',+b.dataset.km3131tab));",
 "body.querySelectorAll('[data-km3131tab]').forEach(b=>b.onclick=()=>km3124Category('event',+b.dataset.km3131tab));body.querySelectorAll('[data-km122claim]').forEach(b=>b.onclick=()=>{const y=body.scrollTop,r=km122Claim(+b.dataset.km122claim);if(r.ok)notify('Av emri ödülü: +'+r.gold+' altın · +'+r.xp+' XP');else notify(r.why==='save'?'Kayıt yazılamadı; ödül geri alındı.':r.why==='clock'?'Cihaz saati geride; ödül kilitli.':'Ödül alınamadı.');km3124Category('event',index);body.scrollTop=y;});body.querySelectorAll('[data-km122hunt]').forEach(b=>b.onclick=()=>km122Start(+b.dataset.km122hunt));"),
(" if(id==='offline')return known(",
 " if(id==='daily'){const d=km122Ledger(w);return known(km122Open(w),'1. ana görevi bitir',()=>km3124Category('event',0),'Av emirleri '+d.list.filter(o=>o.c).length+'/'+d.list.length+' · 00.00 yenilenir');}\n if(id==='offline')return known("),
(" if(state.mapRoute){state.autoPath=false;state.autoBattle=false;return;}\n if(state.km3125Side){if(km3125SideTick())return;}\n",
 " if(km122Go!==null&&km122Tick())return;\n if(state.mapRoute){state.autoPath=false;state.autoBattle=false;return;}\n if(state.km3125Side){if(km3125SideTick())return;}\n"),
("if(qs)qs.textContent=state.mapRoute?'↝ HARİTA ROTASI: '", "if(qs)qs.textContent=km122Go!==null?km122Status():state.mapRoute?'↝ HARİTA ROTASI: '"),
("state.km3130Train=false;state.km3125Side=null;km3156Resume();state.autoPath=false;state.autoBattle=false;state.mapRoute={zone:z",
 "km122Stop();state.km3130Train=false;state.km3125Side=null;km3156Resume();state.autoPath=false;state.autoBattle=false;state.mapRoute={zone:z"),
(LAST, LAST.replace("},1000);\n</script>", "},1000);" + AUTO + "</script>")),
("xp132:km3132Ledger(src),off121:km121Keep(src),", "xp132:km3132Ledger(src),off121:km121Keep(src),hunt122:km122San(src.hunt122),"),
("state.xp132=km3132Ledger(old);state.off121=km121San(old.off121);", "state.xp132=km3132Ledger(old);state.off121=km121San(old.off121);state.hunt122=km122San(old.hunt122);"),
("state.xp132=null;state.off121=km121San(null);", "state.xp132=null;state.off121=km121San(null);state.hunt122=null;"),
("Günlük boss biletleri ve çevrim dışı eğitim çalışıyor. Günlük av henüz uygulanmadı.",
 "Günlük boss biletleri, av emirleri ve çevrim dışı eğitim çalışıyor."),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor count', s.count(old), old[:80])
    s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1, ('reverse', new[:80]); r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8'))
print(hashlib.sha256(s.encode('utf-8')).hexdigest())
