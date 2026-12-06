"""G04 Ödül merkezi (V19 -> V20). The 3.131 Etkinlik > Ödüller screen already holds every real daily/weekly reward;
this pass closes the G04 gaps around it, with no new reward source and no amount change:
 - expired rewards: at day/week rollover the rewards that were ready but never claimed are recorded (last 12) in the
   same event131 save field and shown as "Süresi geçti" (never claimable);
 - "HEPSİNİ AL": every ready reward in one wallet plan and one save; save failure rolls everything back;
 - Gelişmiş menü: Ödül merkezi / Etkinlik takvimi items said "Mekanik hazırlanıyor" although the screens work; they
   now open Etkinlik > Ödüller / Takvim with live counts.
usage: patch_reward_centre.py <v19.html> <v20.html>; hash-locked, every anchor exactly once, reversible."""
import hashlib, sys
from pathlib import Path
BASE = 'd8dd64e0924def597ad5f1c1b4a67b1c4ecf23e6608b0bcb66face4fcc3742a2'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
HELPERS = r"""// G04 (V20): reward centre. Expired = ready but unclaimed when its day/week closed; record only, never claimable.
function km204ExpSan(a){const ids=[...KM3131_TASKS,...KM3131_REWARDS].map(r=>r.id),seen=new Set();return (Array.isArray(a)?a:[]).filter(x=>x&&ids.includes(x.id)&&Number.isSafeInteger(x.day)&&x.day>=0).map(x=>({id:x.id,day:x.day,w:x.w===1?1:0})).filter(x=>{const k=x.id+':'+x.day;if(seen.has(k))return false;seen.add(k);return true}).slice(-12);}
const km204LedgerBase=km3131Ledger;
km3131Ledger=function(w=state,now=Date.now()){
 const d=km204LedgerBase(w,now),raw=w?.event131;let exp=km204ExpSan(raw?.expired);
 if(raw&&Number.isSafeInteger(raw.day)&&raw.day<d.day){
  const old=km204LedgerBase({event131:raw},Number.isSafeInteger(raw.lastAt)?raw.lastAt:raw.day*86400000);
  if(old.day===raw.day){
   for(const r of [...KM3131_TASKS,...KM3131_REWARDS.filter(r=>r.type==='day')])if(km3131Status(r.id,old)==='ready')exp.push({id:r.id,day:old.day,w:0});
   if(old.week<d.week)for(const r of KM3131_REWARDS.filter(r=>r.type==='week'))if(km3131Status(r.id,old)==='ready')exp.push({id:r.id,day:old.week,w:1});
   exp=km204ExpSan(exp);
  }
 }
 d.expired=exp;return d;
};
function km204Ready(d){return [...KM3131_TASKS,...KM3131_REWARDS].filter(r=>km3131Status(r.id,d)==='ready');}
function km204ClaimAll(now=Date.now()){
 if(!state.classId||km388Run||km390Entering||km325SaveBlocked||state.player.hp<=0||km3131Blocked(state,now))return {ok:false,why:km3131Blocked(state,now)?'clock':'state'};
 const d=km3131Ledger(state,now),got=[];
 for(let pass=0;pass<4;pass++){const list=km204Ready(d);if(!list.length)break;for(const r of list){(r.type==='week'?d.weekClaimed:d.claimed).push(r.id);if(r.id==='login'&&!d.loginDays.includes(d.day))d.loginDays.push(d.day);got.push(r);}}
 if(!got.length)return {ok:false,why:'none'};
 const gold=got.reduce((n,r)=>n+r.gold,0),dust=got.reduce((n,r)=>n+r.dust,0),fly=got.reduce((n,r)=>n+(r.fly||0),0);
 const plan=km213WalletPlan(state,'event-reward',gold,dust);if(!plan)return {ok:false,why:'wallet'};
 const prev=state.event131,coins=state.coins,mat=state.materials,fly0=km1010Count();
 if(!km213WalletApply(state,plan))return {ok:false,why:'wallet'};state.event131=d;if(fly)state.fly1010=Math.min(KM1010.cap,fly0+fly);
 if(!save(false,null,true)){state.event131=prev;state.coins=coins;state.materials=mat;state.fly1010=fly0;return {ok:false,why:'save'};}
 const flyGot=state.fly1010-fly0;km331Gain([['◆','Altın',gold],['❖','Ruh tozu',dust],['⇪','Uçan Ayakkabı',flyGot]]);if(flyGot&&typeof km1010Sync==='function')km1010Sync();
 return {ok:true,n:got.length,gold,dust,fly:flyGot};
}
function km204ExpHtml(d){const all=[...KM3131_TASKS,...KM3131_REWARDS];return d.expired.length?[...d.expired].reverse().map(x=>{const r=all.find(r=>r.id===x.id);return `<article class="km3131card km204exp"><div><b>${r.name}</b><small>${x.w?'Hafta '+km3131Date(x.day)+' – '+km3131Date(x.day+6):km3131Date(x.day)} · ◆ ${r.gold} altın · ❖ ${r.dust} ruh tozu</small></div><button disabled>Süresi geçti</button></article>`}).join(''):'<p class="km3126note">Süresi geçen ödül yok.</p>';}
function km3131Time("""
pairs = [
 ("function km3131Time(", HELPERS),
 (" else {html=`<h3>Günlük ödüller</h3>",
  " else {html=`<div class=\"km204sum\"><span>Hazır<b>${ready}</b></span><span>Alındı<b>${d.claimed.length+d.weekClaimed.length}</b></span><span>Süresi geçti<b>${d.expired.length}</b></span><button id=\"km204All\" ${ready&&!blocked?'':'disabled'}>${blocked?'SAAT HATASI':ready?'HEPSİNİ AL ('+ready+')':'HAZIR ÖDÜL YOK'}</button></div><h3>Günlük ödüller</h3>"),
 ("<p class=\"km3126note\">Hikâye ve boss zafer ödülleri burada tekrar alınmaz.",
  "<h3>Süresi geçen ödüller</h3>${km204ExpHtml(d)}<p class=\"km3126note\">Hikâye ve boss zafer ödülleri burada tekrar alınmaz."),
 ("if($('km3131Quest'))$('km3131Quest').onclick=()=>openModal('quests');",
  "if($('km204All'))$('km204All').onclick=()=>{const r=km204ClaimAll();notify(r.ok?r.n+' ödül alındı: +'+r.gold+' altın · +'+r.dust+' ruh tozu'+(r.fly?' · +'+r.fly+' Uçan Ayakkabı':''):r.why==='save'?'Kayıt doğrulanamadı; ödüller iptal edildi.':r.why==='clock'?'Cihaz saati geride; ödüller kilitli.':'Ödül alınamadı.');km3124Category('event',index);};if($('km3131Quest'))$('km3131Quest').onclick=()=>openModal('quests');"),
 (" if(id==='daily'){const d=km122Ledger(w);",
  " if(id==='rewards'){const d=km3131Ledger(w),n=km3131Blocked(w)?0:km204Ready(d).length;return known(true,'',()=>km3124Category('event',2),n+' hazır ödül · '+d.expired.length+' süresi geçti');}\n if(id==='calendar'){const d=km3131Ledger(w);return known(true,'',()=>km3124Category('event',1),'Haftalık giriş '+d.loginDays.length+'/7 · Pazartesi 00.00 yenilenir');}\n if(id==='daily'){const d=km122Ledger(w);"),
 ("</style><script id=\"km196MenuAccess\">",
  "</style><style id=\"km204RewardCSS\">.km204sum{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;margin:6px 0 8px}.km204sum span{font-size:11px;text-align:center;padding:5px 2px;border-radius:7px;background:rgba(0,0,0,.28)}.km204sum b{display:block;font-size:17px;line-height:1.2}.km204sum button{grid-column:1/-1;min-height:44px;width:100%;margin:0;border-radius:5px;font-weight:700;letter-spacing:.04em;color:#fff0d1;border:1px solid #bd9455;background:linear-gradient(#b36c4d,#8d4331 48%,#763426 49%,#652b22);box-shadow:inset 0 1px 0 #fff2c655,inset 0 -2px 0 #1c130b45,0 2px 2px #21170f32}.km204sum button:disabled{color:#d9ccb6;border-color:#8a7a62;background:linear-gradient(#7d7366,#5d554b);box-shadow:none}.km204exp{opacity:.62}.km204exp button{min-width:96px}</style><script id=\"km196MenuAccess\">"),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor', old[:80], s.count(old)); s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1; r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8')); print(hashlib.sha256(s.encode('utf-8')).hexdigest())
