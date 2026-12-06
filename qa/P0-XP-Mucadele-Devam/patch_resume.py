"""P0 V25: XP Arenası / XP Zindanı aktif savaşta sayfa kapanınca mücadele kaybolmasın (kaldığın yerden devam).
Kök neden: aktif savaş yalnız bellekte (km388Run); diskte yalnız giriş öncesi dünya + 'savaş başladı' işareti (entry1104.fought=1).
Yeniden açılışta savaş yok, hak harcanmış. Ayrıca yenilgi/süre dolumu diske yazılmıyordu (devam eklenince istismar olurdu).
Değişiklik:
 - entry1104'e doğrulanmış 'live' (dalga, kalan süre, zorluk, başlangıç seviyesi, kahraman can/MP/konum, düşman can/konum).
   Savaş başladıktan sonra hemen, 2 sn'de bir, dalga geçişinde ve sayfa gizlenirken aynı tek kayıt JSON'una yazılır.
 - Açılışta aynı gün geçerli 'live' varsa resume1105 olarak saklanır; 'KALDIĞIN YERDEN DEVAM ET' / 'MÜCADELEYİ BIRAK'.
   Devam yeni hak/bilet harcamaz (km388Start(def,resume)); düşman statları oyunun kendi km3132Spawn'ından yeniden kurulur,
   kayıttan yalnız can/konum/ölü bilgisi alınır (maks. cana kırpılır).
 - XP yenilgi/süre dolumu anında giriş işaretsiz dünya kaydı (eski bir devam noktasına dönülemez). Zafer zaten km3132Settle'de
   ödül + işaretsiz dünya tek kayıtta (çift ödül yok).
usage: patch_resume.py <v24.html> <v25.html>   (ters: --revert <v25.html> <v24.html>)"""
import hashlib, sys
BASE = 'ab7d0fd7a51dcc31ef523f50b65b612bb000450eb7118e284a6e7f65f0900a9c'
FUNCS = r"""
// P0 V25 (1105): resume an XP Arena / XP Dungeon fight after the page closed mid-fight. One right, one reward, same day only.
function km1105Def(id){return [KM3132_XPA,KM3132_XPD].find(d=>d.id===id)||null;}
function km1105LiveSan(raw,id){const d=km1105Def(id);if(!d||!raw||typeof raw!=='object'||Array.isArray(raw))return null;const I=(v,a,b)=>Number.isSafeInteger(v)&&v>=a&&v<=b,F=(v,a,b)=>typeof v==='number'&&Number.isFinite(v)&&v>=a&&v<=b;
 if(!I(raw.wave,1,d.waves)||!F(raw.left,0.05,d.time)||!I(raw.diff,0,KM3132_DIFF.length-1)||!I(raw.startLevel,1,KM3132_CAP)||!I(raw.hp,1,1e9)||!I(raw.mp,0,1e9)||!F(raw.x,0,1e5)||!F(raw.y,0,1e5)||!Array.isArray(raw.en)||raw.en.length!==(d.kind==='xpdungeon'?raw.wave+1:1))return null;
 const en=[];for(const e of raw.en){if(!e||typeof e!=='object'||Array.isArray(e)||!I(e.hp,0,1e12)||!F(e.x,0,1e5)||!F(e.y,0,1e5))return null;en.push({hp:e.hp,dead:e.dead===1||e.hp===0?1:0,x:e.x,y:e.y});}
 if(en.every(e=>e.dead))return null;return {wave:raw.wave,left:raw.left,diff:raw.diff,startLevel:raw.startLevel,hp:raw.hp,mp:raw.mp,x:raw.x,y:raw.y,en};}
function km1105Pend(raw){const e=km1104San(raw);return e&&e.fought&&e.live?e:null;}
function km1105Valid(p,now=Date.now()){return !!p&&!!p.live&&!!km1105Def(p.id)&&km3101Day(now)===p.day&&now>=p.at;}
function km1105For(def){const p=state.resume1105;return !!p&&p.id===def?.id&&km1105Valid(p);}
function km1105Live(){const r=km388Run,p=state.player;return {wave:r.wave,left:Math.round(r.left*100)/100,diff:km3132DiffOf(r),startLevel:r.startLevel,hp:Math.max(1,Math.round(p.hp)),mp:Math.max(0,Math.round(p.mp)),x:Math.round(p.x),y:Math.round(p.y),en:state.enemies.map(e=>({hp:e.dead?0:Math.max(0,Math.round(e.hp)),dead:e.dead?1:0,x:Math.round(e.x),y:Math.round(e.y)}))};}
function km1105Write(){const r=km388Run;if(!r||r.status!=='active'||!km3132IsXP(r.def)||!r.km1104||state.player.hp<=0)return false;const e=r.snapshot&&r.snapshot.entry1104;if(!e)return false;e.fought=1;e.live=km1105Live();r.k1105=0;km1104Marking=true;let js=null;try{js=save(true,r.snapshot,true)}catch(err){}finally{km1104Marking=false;}
 if(js&&typeof js==='string'&&km328Db&&!(typeof KM220_PREVIEW!=='undefined'&&KM220_PREVIEW)){km328Pending=null;kmWriteSnapshot(js).catch(()=>{});}return !!js;}
function km1105Tick(dt){const r=km388Run;if(!r||r.status!=='active'||!r.km1104||!km3132IsXP(r.def))return;if(r.k1105===undefined){km1105Write();return;}r.k1105+=dt;if(r.k1105>=2)km1105Write();}
function km1105Apply(r,L){r.km1104=true;r.k1105=0;r.wave=L.wave;r.diff=L.diff;r.startLevel=L.startLevel;km3132Spawn(r);state.enemies.forEach((e,i)=>{const s=L.en[i];if(!s)return;e.hp=Math.min(e.maxHp,s.hp);if(!blocked(r.def.zone,s.x,s.y)){e.x=s.x;e.y=s.y;}if(s.dead||e.hp<=0){e.dead=true;e.hp=0;}});r.left=L.left;const p=state.player;p.hp=Math.max(1,Math.min(p.maxHp,L.hp));p.mp=Math.min(p.maxMp,L.mp);if(!blocked(r.def.zone,L.x,L.y)){p.x=L.x;p.y=L.y;}km3109Camera(0,true);}
function km1105Offer(n=0){const p=state.resume1105;if(!p)return;if(!km1105Valid(p)){state.resume1105=null;save();notify('Yarım kalan mücadelenin günü geçti • XP verilmedi');return;}
 if(km388Run||km390Entering||state.mode!=='game'||!state.classId||km325RewardOpen||(typeof km325RewardQueue!=='undefined'&&km325RewardQueue.length)||!$('modal').classList.contains('hidden')){if(n<40)setTimeout(()=>km1105Offer(n+1),1500);return;}
 const d=km1105Def(p.id),L=p.live,el=$('modal'),body=$('modalBody');el.classList.remove('hidden','km364open','km3106open','rewardVisible');body.classList.remove('km364','km3106body','worldpanel','rewardPanel');el.onclick=null;state.paused=true;
 body.innerHTML=`<section class="km1105"><h1>YARIM KALAN MÜCADELE</h1><p><b>${d.name}</b> · ${KM3132_DIFF[L.diff].n} · Dalga ${L.wave}/${d.waves} · ${Math.ceil(L.left)} sn kaldı</p><p>Can ${L.hp} · ${L.en.filter(e=>!e.dead).length} rakip ayakta</p><p class="km3126note">Giriş hakkı bu mücadele için zaten kullanıldı; devam etmek yeni hak harcamaz. Bırakırsan XP verilmez. Kayıt yalnız bugün geçerli.</p><button class="primary" id="km1105Go">KALDIĞIN YERDEN DEVAM ET</button><button class="outlined" id="km1105Drop">MÜCADELEYİ BIRAK</button></section>`;
 $('km1105Go').onclick=km1105Go;$('km1105Drop').onclick=km1105Drop;}
async function km1105Go(){const p=state.resume1105,d=p&&km1105Def(p.id);if(!d||!km1105Valid(p))return false;closeModal();state.paused=false;const ok=await km388Start(d,p);if(!ok)notify('Mücadeleye dönülemedi • kayıt korunuyor');return ok;}
function km1105Drop(){if(!state.resume1105)return false;const old=state.resume1105;state.resume1105=null;if(!save(false,null,true)){state.resume1105=old;notify('Kayıt başarısız • mücadele korunuyor');return false;}closeModal();state.paused=false;notify('Yarım kalan mücadele bırakıldı • XP verilmedi');return true;}
addEventListener('pagehide',()=>{try{km1105Write()}catch(e){}});document.addEventListener('visibilitychange',()=>{if(document.hidden)try{km1105Write()}catch(e){}});
"""
EDITS = [
 ("prev:{row,wallet,jade:p.jade?km1103San(p.jade):null}};}", "prev:{row,wallet,jade:p.jade?km1103San(p.jade):null},live:km1105LiveSan(raw.live,id)};}"),
 ("function km1104Boot(old,now=Date.now()){const e=km1104San(old&&old.entry1104);state.entry1104=null;",
  "function km1104Boot(old,now=Date.now()){const e=km1104San(old&&old.entry1104);state.entry1104=null;if(old&&old.dungeonInterrupted&&e&&e.fought&&e.live&&km1105Valid(e,now)){state.resume1105=e;setTimeout(km1105Offer,900);return 'Yarım kalan mücadele bulundu • kaldığın yerden devam edebilirsin';}"),
 ("function km3101Reserve(def,ledger,now=Date.now()){", FUNCS.strip('\n') + "\nfunction km3101Reserve(def,ledger,now=Date.now()){"),
 ("state.refund1104=km1104Cap(old.refund1104);state.entry1104=null;", "state.refund1104=km1104Cap(old.refund1104);state.entry1104=null;state.resume1105=km1105Pend(old.resume1105);if(state.resume1105)setTimeout(km1105Offer,900);"),
 ("state.jade110=null;state.entry1104=null;state.refund1104=null;", "state.jade110=null;state.entry1104=null;state.resume1105=null;state.refund1104=null;"),
 ("entry1104:checkpoint===true?km1104San(src.entry1104):null,", "entry1104:checkpoint===true?km1104San(src.entry1104):null,resume1105:km1105Pend(src.resume1105),"),
 ("async function km388Start(def=KM388_DUNGEON){", "async function km388Start(def=KM388_DUNGEON,resume=null){"),
 ("if(!KM3102_BOSSES.includes(def))return false;if(!km3102Access(def).allowed&&", "if(!KM3102_BOSSES.includes(def))return false;if(resume&&(resume.id!==def.id||!km1105Valid(resume)))return false;if(!resume&&!km3102Access(def).allowed&&"),
 ("reserved=km1103Pass?km1103Reserve(def,oldLedger):km3101Reserve(def,oldLedger)", "reserved=resume?oldLedger:km1103Pass?km1103Reserve(def,oldLedger):km3101Reserve(def,oldLedger)"),
 ("spent=km3103Spend(def,state);if(!spent)return false;{const now=Date.now();", "spent=resume?oldWallet:km3103Spend(def,state);if(!spent)return false;if(resume){state.entry1104={...resume,fought:1};state.resume1105=null;}else{const now=Date.now();"),
 ("if(km1103Pass)state.jade110=km1103Spend(oldJade);", "if(km1103Pass&&!resume)state.jade110=km1103Spend(oldJade);"),
 ("state.entry1104=null;save();notify('Kayıt doğrulanamadı", "state.entry1104=null;if(resume)state.resume1105=resume;save();notify('Kayıt doğrulanamadı"),
 ("state.entry1104=null;save();notify('Zindana giriş iptal", "state.entry1104=null;if(resume)state.resume1105=resume;save();notify('Zindana giriş iptal"),
 ("state.targetId=null;state.mode='game';state.autoBattle=true;attackHeld=false;closeModal();", "if(resume)km1105Apply(km388Run,resume.live);state.targetId=null;state.mode='game';state.autoBattle=true;attackHeld=false;closeModal();"),
 ("notify(def.name+' başladı');return true;", "notify(resume?def.name+' • kaldığın yerden devam · Dalga '+km388Run.wave+'/'+def.waves:def.name+' başladı');return true;"),
 ("function km388Tick(dt){if(km388Run.status!=='active')return true;km1104Mark();", "function km388Tick(dt){if(km388Run.status!=='active')return true;km1104Mark();km1105Tick(dt);"),
 ("km388Run.wave++;km3132Spawn(km388Run);", "km388Run.wave++;km3132Spawn(km388Run);km1105Write();"),
 ("km3107Grant(km388Run);save(false,km388Run.snapshot);}", "km3107Grant(km388Run);save(false,km388Run.snapshot);}if(status!=='won'&&km3132IsXP(km388Run.def)){try{save(false,km388Run.snapshot,true)}catch(e){}}"),
 ("<button class=\"primary\" id=\"km3132Enter\"", "${km1105For(def)?'<button class=\"primary\" id=\"km1105Go2\">KALDIĞIN YERDEN DEVAM ET</button>':''}<button class=\"primary\" id=\"km3132Enter\""),
 ("$('km3132Enter').onclick=()=>km388Start(def);", "$('km3132Enter').onclick=()=>km388Start(def);if($('km1105Go2'))$('km1105Go2').onclick=km1105Go;"),
 (".km206sweep{", ".km1105 h1{margin:0 0 8px}.km1105 button{display:block;width:100%;min-height:44px;margin-top:8px}.km206sweep{"),
]
def sha(b): return hashlib.sha256(b).hexdigest()
if sys.argv[1] == '--revert':
    s = open(sys.argv[2], encoding='utf-8').read()
    for a, b in reversed(EDITS):
        assert s.count(b) == 1, b[:80]; s = s.replace(b, a)
    out = s.encode('utf-8'); assert sha(out) == BASE, 'revert mismatch'
    open(sys.argv[3], 'wb').write(out); print('reverted', sha(out)); sys.exit()
raw = open(sys.argv[1], 'rb').read(); assert sha(raw) == BASE, 'base mismatch ' + sha(raw)
s = raw.decode('utf-8')
for a, b in EDITS:
    assert s.count(a) == 1, ('anchor', a[:80], s.count(a)); s = s.replace(a, b)
out = s.encode('utf-8'); open(sys.argv[2], 'wb').write(out); print('V25', sha(out), len(out))
