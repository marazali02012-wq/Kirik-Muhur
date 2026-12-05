"""Hash-gated 11.1 patch: jade fragment -> dungeon ticket recipe -> extra XP dungeon entry (V14 -> V15).

Reference (KFS 160): fragments drop from normal hunting and online/offline farming; Fusion >
Dungeon Ticket turns them into the trial-dungeon entry ticket; the fragment count is not visible.
Same mechanic, original names (user: "referans al, sistemi aynı yap, isimler farklı olsun"):
  * "Mühür Yeşimi Kırığı" (fragment), "Sınav Mührü" (ticket);
  * opens with the XP dungeon (Sv4, 3 main missions);
  * sources: 10% per normal field kill (not story/boss), and 1 per full hour of claimed offline
    training (same strict save as the XP; rolled back with it);
  * recipe (proposed, reference count unknown): 10 fragments + 200 gold -> 1 ticket, at
    Füzyon > Zindan bileti and from the XP dungeon screen; one strict save, full rollback;
  * use: only when the XP dungeon's own daily rights are 0, one ticket = one extra entry, at most
    2 ticket entries per Turkey day; rights and tickets stay separate; the ticket is spent in the
    same checkpoint as the entry and restored if the entry is cancelled;
  * clock moved back: no drop, craft or ticket entry.
usage: python3 patch_dungeon_ticket.py <V14 index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path
BASE = '493397f22c58dda0d6c6cabe9a4d461f23ccec2b5bd3a0a52c761bc37eb85fd7'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
CORE = r"""// 11.1: Mühür Yeşimi Kırığı -> Sınav Mührü -> extra XP dungeon entry (rights and tickets separate).
const KM1103=Object.freeze({need:10,gold:200,drop:0.1,daily:2,cap:999,tcap:99});
let km1103Pass=false;
function km1103San(raw,now=Date.now()){const r=raw&&typeof raw==='object'&&!Array.isArray(raw)?raw:{},day=km3101Day(now),d=km3131Int(r.day,10000000);return {frag:km3131Int(r.frag,KM1103.cap),tick:km3131Int(r.tick,KM1103.tcap),day:Math.max(d,day),used:d>=day?km3131Int(r.used,KM1103.daily):0,lastAt:km3131Int(r.lastAt,Number.MAX_SAFE_INTEGER)};}
function km1103Open(w=state){return !!w?.classId&&km203HasMission(w,KM3132_XPD.unlock)&&Number(w.level)>=KM3132_XPD.level;}
function km1103Blocked(w=state,now=Date.now()){const r=w?.jade110;return !!r&&(now<Number(r.lastAt||0)||km3101Day(now)<Number(r.day||0));}
function km1103Gain(w,n,now=Date.now()){if(!(n>0)||!km1103Open(w)||km1103Blocked(w,now))return 0;const j=km1103San(w.jade110,now),add=Math.min(Math.floor(n),KM1103.cap-j.frag);if(add<=0)return 0;j.frag+=add;j.lastAt=Math.max(j.lastAt,now);w.jade110=j;return add;}
function km1103Drop(){if(Math.random()<KM1103.drop&&km1103Gain(state,1))notify('+1 Mühür Yeşimi Kırığı');}
function km1103Can(def,w=state,now=Date.now()){if(def!==KM3132_XPD||!km1103Open(w)||km1103Blocked(w,now))return false;const a=km3102Access(def,w,now),j=km1103San(w.jade110,now);return !a.locked&&!a.rollback&&a.remaining===0&&j.tick>=1&&j.used<KM1103.daily;}
function km1103Reserve(def,ledger,now=Date.now()){const row=km3101Status(def,ledger,now).row;return {...km3101San(ledger),[def.id]:{...row,lastAt:Math.max(row.lastAt,now)}};}
function km1103Spend(raw,now=Date.now()){const j=km1103San(raw,now);j.tick--;j.used++;j.lastAt=Math.max(j.lastAt,now);return j;}
async function km1103Enter(){if(!km1103Can(KM3132_XPD)){notify('Sınav Mührü ile giriş kapalı');return false;}km1103Pass=true;try{return await km388Start(KM3132_XPD);}finally{km1103Pass=false;}}
function km1103Craft(n=1,now=Date.now()){
 if(!state.classId||km388Run||km390Entering||km325SaveBlocked)return {ok:false,why:'busy'};if(!km1103Open())return {ok:false,why:'locked'};if(km1103Blocked(state,now))return {ok:false,why:'clock'};
 const j=km1103San(state.jade110,now);n=Math.floor(n);if(!(n>=1)||j.frag<KM1103.need*n||j.tick+n>KM1103.tcap)return {ok:false,why:'frag'};
 const plan=km213WalletPlan(state,'fusion',KM1103.gold*n,0);if(!plan)return {ok:false,why:'gold'};
 const old={jade110:state.jade110,coins:state.coins,materials:state.materials};if(!km213WalletApply(state,plan))return {ok:false,why:'gold'};
 j.frag-=KM1103.need*n;j.tick+=n;j.lastAt=Math.max(j.lastAt,now);state.jade110=j;
 if(!save(false,null,true)){Object.assign(state,old);return {ok:false,why:'save'};}syncUI();return {ok:true,n};
}
function km1103Box(){const j=km1103San(state.jade110),a=km3102Access(KM3132_XPD),can=km1103Can(KM3132_XPD);return `<div class="km1103box"><p><b>Sınav Mührü: ${j.tick}</b> · Kırık ${j.frag}/${KM1103.need} · Bugün biletle ${j.used}/${KM1103.daily}</p><button class="primary" id="km1103Enter" ${can?'':'disabled'}>${can?'SINAV MÜHRÜYLE GİR':a.locked?'XP Zindanı kilitli':km1103Blocked()?'Cihaz saatini kontrol et':a.remaining>0?'Önce günlük hakları kullan':j.used>=KM1103.daily?'Bugünkü bilet girişi doldu':'Sınav Mührü yok'}</button><button class="outlined" id="km1103Craft">BİLET ÜRET ›</button></div>`;}
function km1103UI(from='xpd',msg=''){
 if(km388Run||km390Entering||!state.classId)return;const el=$('modal'),body=$('modalBody');el.classList.remove('hidden','km364open','km3106open','rewardVisible');body.classList.remove('km364','km3106body','worldpanel','rewardPanel','km3141skills');el.onclick=null;state.paused=true;
 const open=km1103Open(),blocked=km1103Blocked(),j=km1103San(state.jade110),max=Math.min(Math.floor(j.frag/KM1103.need),Math.floor(state.coins/KM1103.gold),KM1103.tcap-j.tick),ok=open&&!blocked&&max>=1;
 body.innerHTML=`<section class="km3126screen km1103screen" data-domain="gear"><div class="km3126head"><div><small>FÜZYON / ZİNDAN BİLETİ</small><h1>Sınav Mührü</h1></div><button id="km1103Close" aria-label="Oyuna dön">×</button></div>
 <div class="km3126arenaHero"><span>◈</span><b id="km1103Have">${j.tick} Sınav Mührü</b><p>XP Zindanı ek giriş bileti</p><em>Kırık ${j.frag} · bugün biletle ${j.used}/${KM1103.daily} giriş</em></div>
 <div class="km1103recipe"><div><b>${KM1103.need}</b><small>Mühür Yeşimi Kırığı</small></div><i>+</i><div><b>${KM1103.gold}</b><small>altın</small></div><i>→</i><div><b>1</b><small>Sınav Mührü</small></div></div>
 ${msg?`<p class="km3126note km1103done">${msg}</p>`:''}
 <button class="primary" id="km1103Make" ${ok?'':'disabled'}>${!open?'Sv '+KM3132_XPD.level+' · '+KM3132_XPD.unlock+' ana görev':blocked?'Cihaz saatini kontrol et':ok?'ÜRET':j.frag<KM1103.need?'Kırık yetersiz ('+j.frag+'/'+KM1103.need+')':state.coins<KM1103.gold?'Altın yetersiz':'Bilet sınırı dolu'}</button>
 <button class="outlined" id="km1103MakeAll" ${ok&&max>1?'':'disabled'}>HEPSİNİ ÜRET${max>1?' ('+max+')':''}</button>
 <dl class="km3126facts"><dt>Kaynak</dt><dd>Normal av (yenilen her düşmanda %10) · çevrim dışı eğitimin her tam saati 1 kırık</dd><dt>Kullanım</dt><dd>XP Zindanı günlük hakları bitince 1 bilet = 1 ek giriş, günde en çok ${KM1103.daily}</dd><dt>Sınır</dt><dd>Kırık ${KM1103.cap} · bilet ${KM1103.tcap}</dd></dl>
 <p class="km3126note">Hak ve bilet ayrıdır. Bilet girişte düşer; giriş kaydı doğrulanamazsa geri verilir. Zorluk seçimi biletle girişte de geçerli.</p>
 <button class="outlined" id="km1103Back">${from==='fusion'?'‹ Füzyon':'‹ XP Zindanı'}</button></section>`;
 const make=n=>{const r=km1103Craft(n);km1103UI(from,r.ok?`+${r.n} Sınav Mührü üretildi`:r.why==='save'?'Kayıt yazılamadı; kırık ve altın geri verildi.':r.why==='clock'?'Cihaz saati geride; üretim kapalı.':'Üretilemedi.');};
 $('km1103Make').onclick=()=>make(1);$('km1103MakeAll').onclick=()=>make(Math.max(1,max));$('km1103Close').onclick=closeModal;$('km1103Back').onclick=()=>from==='fusion'?km3162UI():km3132Detail(KM3132_XPD);body.scrollTop=0;
}
function km3101Reserve(def,ledger,now=Date.now()){"""
TAIL = r"""
// 11.1: Sınav Mührü box on the XP dungeon screen; fusion nav entry; style.
{const base=km3132Detail;km3132Detail=function(def){const v=base(def);if(def?.kind==='xpdungeon'&&$('km3132Enter')&&!$('km1103Enter')){$('km3132Enter').insertAdjacentHTML('afterend',km1103Box());$('km1103Enter').onclick=async()=>{if(await km1103Enter())return;km3132Detail(def);};$('km1103Craft').onclick=()=>km1103UI('xpd');}return v;};
 const st=document.createElement('style');st.id='km1103style';st.textContent='.km1103box{margin:8px 0;padding:8px;border:1px solid #6d6a52;border-radius:10px;background:#17262c;color:#f3e3bd;display:grid;gap:6px}.km1103box p{margin:0;font-size:12.5px}.km1103recipe{display:flex;align-items:center;justify-content:center;gap:8px;margin:10px 0}.km1103recipe div{min-width:72px;padding:8px 6px;border:1px solid #c5a35c;border-radius:10px;background:#efe3c4;color:#3b2a14;display:grid;text-align:center}.km1103recipe b{font-size:20px}.km1103recipe small{font-size:10.5px}.km1103recipe i{font-style:normal;color:#e2c271;font-size:18px}.km1103done{color:#ffe39a!important}';document.head.append(st);}
"""
LAST = "$('trackBtn').textContent='AV EMRİ / DURDUR';};}\n</script>\n</body></html>"
pairs = [
("function km3101Reserve(def,ledger,now=Date.now()){", CORE),
("if(!KM3102_BOSSES.includes(def))return false;if(!km3102Access(def).allowed){notify(km3102Label(def)+' • giriş kapalı');return false;}",
 "if(!KM3102_BOSSES.includes(def))return false;if(!km3102Access(def).allowed&&!(km1103Pass&&km1103Can(def))){notify(km3102Label(def)+' • giriş kapalı');return false;}"),
("const oldLedger=km3101San(state.bossLife),reserved=km3101Reserve(def,oldLedger);if(!reserved){",
 "const oldJade=state.jade110,oldLedger=km3101San(state.bossLife),reserved=km1103Pass?km1103Reserve(def,oldLedger):km3101Reserve(def,oldLedger);if(!reserved){"),
("state.bossLife=reserved;state.bossWallet=spent;", "state.bossLife=reserved;state.bossWallet=spent;if(km1103Pass)state.jade110=km1103Spend(oldJade);"),
("if(!safe){state.bossLife=oldLedger;state.bossWallet=oldWallet;save();", "if(!safe){state.bossLife=oldLedger;state.bossWallet=oldWallet;state.jade110=oldJade;save();"),
("if(km395Suspended()){state.bossLife=oldLedger;state.bossWallet=oldWallet;save();", "if(km395Suspended()){state.bossLife=oldLedger;state.bossWallet=oldWallet;state.jade110=oldJade;save();"),
('<nav class="km3162nav"><button id="km3162Forge">‹ Demirci</button><button id="km3162Bag">Çanta</button></nav>',
 '<nav class="km3162nav"><button id="km3162Forge">‹ Demirci</button><button id="km3162Bag">Çanta</button><button id="km1103Fuse">Zindan bileti</button></nav>'),
("$('km3162Forge').onclick=()=>km3124Category('gear',1);", "$('km3162Forge').onclick=()=>km3124Category('gear',1);$('km1103Fuse').onclick=()=>km1103UI('fusion');"),
("const old={level:w.level,xp:w.xp,peri165:w.peri165,off121:w.off121,player:{...w.player}};",
 "const old={level:w.level,xp:w.xp,peri165:w.peri165,off121:w.off121,jade110:w.jade110,player:{...w.player}};"),
("w.off121={at:Math.max(d.at,now),min:0};", "w.off121={at:Math.max(d.at,now),min:0};km1103Gain(w,Math.floor(d.min/60),now);"),
("{km3131Count(state,'hunt');km122Kill(e.type);}", "{km3131Count(state,'hunt');km122Kill(e.type);km1103Drop();}"),
("hunt122:km122San(src.hunt122),", "hunt122:km122San(src.hunt122),jade110:src.jade110?km1103San(src.jade110):null,"),
("state.hunt122=km122San(old.hunt122);", "state.hunt122=km122San(old.hunt122);state.jade110=old.jade110?km1103San(old.jade110):null;"),
("state.hunt122=null;", "state.hunt122=null;state.jade110=null;"),
(LAST, LAST.replace("};}\n</script>", "};}" + TAIL + "</script>")),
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
