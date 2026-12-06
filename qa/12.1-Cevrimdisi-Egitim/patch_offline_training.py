"""Hash-gated 12.1 patch: real offline training (V9 -> V10).

Proposed values (user said "Devam" to proceed with proposed values); all in KM121:
  * opens at Sv 10; time accrues only while the game is closed or in the background
    (a gap of at least 5 minutes between two heartbeats/saves), capped at 20 hours (1200 min);
  * XP per minute = floor(level*95/800) (min 1): a full 20 hours = 1.5 levels' worth at the
    current level; after Sv 500 the Peri curve is used (floor(km3165Need(peri)/800));
  * device clock moved back: no accrual, the anchor never moves backwards, claim refused
    (same km3132Blocked guard as dungeon/arena XP); a forward jump is still capped at 20 h and
    afterwards the anchor stays in the future, so moving the clock back gains nothing;
  * claim = one strict save; a failed save rolls back level, XP, Peri and the pending time;
  * old saves without off121 start with an anchor at load time: no retroactive grant.
Not included (no real source yet): 1.5x EXP potion, Farm Card. Documented as open.
usage: python3 patch_offline_training.py <V9 index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path
BASE = '30ad1b0b678120f139573ec9e7407ddb06aa0f11ab37ad6e48725a9cd806e9fc'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
pairs = [
# 1. offline training core, UI and heartbeat
("""function km3132Award(w,n,source,now=Date.now()){""",
 """// 12.1: offline training. Time accrues only across a gap (closed/background), never while playing; one strict claim.
const KM121=Object.freeze({lv:10,cap:1200,gap:5});
function km121San(raw,now=Date.now()){const at=Number.isSafeInteger(raw?.at)&&raw.at>0?raw.at:now,min=Number.isSafeInteger(raw?.min)?Math.max(0,Math.min(KM121.cap,raw.min)):0;return {at,min};}
function km121Keep(w,now=Date.now()){const d=km121San(w?.off121,now);return {at:Math.max(d.at,now),min:d.min};}
function km121Accrue(w,now=Date.now(),lv=w?.level){const d=km121San(w?.off121,now),before=d.min;if(now>=d.at){const gap=Math.floor((now-d.at)/60000);if(gap>=KM121.gap&&Number(lv)>=KM121.lv)d.min=Math.min(KM121.cap,d.min+gap);d.at=now;}w.off121=d;return d.min-before;}
function km121Rate(w){if(w.level>=500){const p=km3165San(w);return p.lv>0&&p.lv<100?Math.max(1,Math.floor(km3165Need(p.lv)/800)):0;}return Math.max(1,Math.floor(Math.min(500,w.level)*95/800));}
function km121Clock(min){return Math.floor(min/60)+':'+String(min%60).padStart(2,'0');}
function km121Claim(now=Date.now()){
 if(km388Run||km390Entering||state.mode!=='game'||!state.classId)return {ok:false,why:'busy'};
 const w=state,d=km121San(w.off121,now);if(w.level<KM121.lv)return {ok:false,why:'level'};
 if(now<d.at||km3132Blocked(w,now))return {ok:false,why:'clock'};if(d.min<1)return {ok:false,why:'empty'};
 const rate=km121Rate(w);if(!rate)return {ok:false,why:'cap'};
 const old={level:w.level,xp:w.xp,peri165:w.peri165,off121:w.off121,player:{...w.player}};
 const r=km3132Award(w,rate*d.min,'offline',now);if(!r.xp)return {ok:false,why:'cap'};
 w.off121={at:Math.max(d.at,now),min:0};if(r.levels){baseStats();w.player.hp=w.player.maxHp;w.player.mp=w.player.maxMp;}
 if(!save(false,null,true)){Object.assign(w,old);return {ok:false,why:'save'};}
 syncUI();return {ok:true,xp:r.xp,levels:r.levels,min:d.min};
}
function km121UI(msg=''){
 if(km388Run||km390Entering)return;km3124Current='event';km3124Selected=0;km3124Parent=null;const el=$('modal'),body=$('modalBody');el.classList.remove('hidden','km364open','km3106open');body.classList.remove('km364','km3106body','worldpanel','rewardPanel');state.paused=true;
 const now=Date.now(),d=km121San(state.off121,now),open=state.level>=KM121.lv,clock=now<d.at||km3132Blocked(state,now),rate=open?km121Rate(state):0,gain=rate*d.min;
 const why=!open?'Sv '+KM121.lv+' gerekli':clock?'Cihaz saatini kontrol et · birikme ve toplama durdu':!rate?'XP tavanı dolu · Peri yükselişi gerekli':d.min<1?'Birikmiş süre yok':'';
 body.innerHTML=`<section class="km3126screen km121screen" data-domain="event"><div class="km3126head"><div><small>ETKİNLİK / GÜNLÜK</small><h1>Çevrim Dışı Eğitim</h1></div><button id="km3122Close" aria-label="Oyuna dön">×</button></div><div class="km3126arenaHero"><span>◷</span><b id="km121Pending">${km121Clock(d.min)} / ${km121Clock(KM121.cap)}</b><p>Birikmiş eğitim süresi</p><em>${why||'Toplanmaya hazır'}</em></div><dl class="km3126facts"><dt>Açılış</dt><dd>Sv ${KM121.lv}</dd><dt>Dakika başı XP</dt><dd>${rate}${state.level>=500?' · Peri':''}</dd><dt>Saatlik XP</dt><dd>${rate*60}</dd><dt>Toplanacak XP</dt><dd id="km121Gain">${gain} XP · tavanla sınırlı</dd><dt>Azami süre</dt><dd>20 saat</dd></dl>${msg?`<p class="km3126note km121done">${msg}</p>`:''}<p class="km3126note">Oyun kapalıyken veya arka plandayken en az ${KM121.gap} dakika geçince süre birikir; oyun açıkken birikmez. Cihaz saati geri alınırsa süre birikmez ve ödül toplanamaz.</p><button class="primary" id="km121Claim" ${why?'disabled':''}>EĞİTİMİ TOPLA</button><button class="outlined" id="km121Back">‹ ETKİNLİK MENÜSÜ</button></section>`;
 $('km3122Close').onclick=closeModal;$('km121Back').onclick=()=>km3124Category('event',0);
 $('km121Claim').onclick=()=>{const r=km121Claim();if(r.ok){notify('Çevrim dışı eğitim: +'+r.xp+' XP');km121UI(`+${r.xp} XP${r.levels?' · Seviye +'+r.levels:''} · ${km121Clock(r.min)} eğitim toplandı`);}else km121UI(r.why==='save'?'Kayıt yazılamadı; ödül geri alındı, süre korunuyor.':r.why==='clock'?'Cihaz saati geride; toplama reddedildi.':'Toplanacak eğitim yok.');};
 body.scrollTop=0;
}
function km121Tick(){try{if(typeof state==='undefined'||document.visibilityState!=='visible')return;const now=Date.now();if(km388Run){const w=km388Run.snapshot;if(w){const d=km121San(w.off121,now);if(now>=d.at){d.at=now;w.off121=d;}}return;}if(!state.classId||state.mode!=='game')return;const add=km121Accrue(state,now);if(add>=KM121.gap)notify('Çevrim dışı eğitim: +'+km121Clock(add)+' birikti · Etkinlik › Günlük');}catch(e){}}
setInterval(km121Tick,30000);document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')km121Tick()});
function km3132Award(w,n,source,now=Date.now()){"""),
# 2. XP source accepted, same clock guard as dungeon/arena
("""if(!w.classId||!['main','side','hunt','xparena','xpdungeon'].includes(source)""",
 """if(!w.classId||!['main','side','hunt','xparena','xpdungeon','offline'].includes(source)"""),
("""if(source==='xparena'||source==='xpdungeon'){if(km3132Blocked(w,now))""",
 """if(source==='xparena'||source==='xpdungeon'||source==='offline'){if(km3132Blocked(w,now))"""),
("""!['main','side','xparena','xpdungeon'].includes(source)||km3132Blocked(w,now)""",
 """!['main','side','xparena','xpdungeon','offline'].includes(source)||km3132Blocked(w,now)"""),
# 3. save field, restore with boot accrual, new game
("""xp132:km3132Ledger(src),""", """xp132:km3132Ledger(src),off121:km121Keep(src),"""),
("""state.xp132=km3132Ledger(old);""",
 """state.xp132=km3132Ledger(old);state.off121=km121San(old.off121);{const add=km121Accrue(state,Date.now(),Number(old.level));if(add>=KM121.gap)setTimeout(()=>{try{notify('Çevrim dışı eğitim: +'+km121Clock(add)+' birikti · Etkinlik › Günlük')}catch(e){}},2500);}"""),
("""state.xp132=null;""", """state.xp132=null;state.off121=km121San(null);"""),
# 4. menu entry becomes real
("""if(id==='fate')return known(km3146Cleared(w)>0""",
 """if(id==='offline')return known(l>=KM121.lv,'Sv '+KM121.lv,()=>km121UI(),'Birikmiş '+km121Clock(km121San(w.off121).min)+' / 20:00 · en çok 20 saat');
 if(id==='fate')return known(km3146Cleared(w)>0"""),
# 5. the live Etkinlik > Günlük screen (3.131) gets the real entry; its old "henüz kapalı" note goes
("""<button id="km3131Boss">Boss menüsü</button></div><p class="km3126note">Normal av, gerçek görev teslimi ve kazanılan boss/kule mücadeleleri sayılır. Çevrim dışı eğitim henüz kapalı.</p>`;}""",
 """<button id="km3131Boss">Boss menüsü</button></div><h3>Çevrim dışı eğitim</h3><article class="km3131card km121card"><div><b>${km121Clock(km121San(state.off121).min)} / 20:00 birikti</b><small>${state.level>=KM121.lv?'Oyun kapalıyken süre birikir · en çok 20 saat':'Sv '+KM121.lv+' ile açılır'}</small></div><button data-km3124-id="offline">İncele</button></article><p class="km3126note">Normal av, gerçek görev teslimi ve kazanılan boss/kule mücadeleleri sayılır.</p>`;}"""),
("""Günlük boss biletleri çalışıyor. Günlük av ve çevrim dışı eğitim henüz uygulanmadı.""",
 """Günlük boss biletleri ve çevrim dışı eğitim çalışıyor. Günlük av henüz uygulanmadı."""),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor count', s.count(old), old[:80])
    s = s.replace(old, new)
for old, new in pairs:
    assert s.count(new) >= 1
# reverse check
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1, ('reverse', new[:80]); r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8'))
print(hashlib.sha256(s.encode('utf-8')).hexdigest())
