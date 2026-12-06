"""G01 Etkinlik takvimi (V21 -> V22). Command 05.12.2026 P1 G01: günlük/haftalık saat çizelgesi, yaklaşan/aktif/biten,
geri sayım, gerçek erişim, haklar, Türkiye saati. No invented event: every row is existing content read from its own
authority (km3102Access / km3103Wallet / km122Ledger), every button opens the existing screen.
 - Aktif: rights left now (XP Arena, XP Zindanı, Hazine Mahzeni, Demir Mahzen, Mühür Denemesi tickets, Kül Lordu,
   Kadim Kolos when respawned, Günlük av emirleri).
 - Yaklaşan: boss respawn countdowns (real readyAt), daily reset 00.00 TSİ, weekly reset Monday 00.00.
 - Bugün biten: rights spent today, with the countdown to the reset.  - Kilitli: real requirement text.
 - Clock: Türkiye saati (UTC+3) from the device clock; clock moved back -> warning, nothing is offered.
 - Live: countdowns tick every second; when one reaches zero the tab re-renders from the authorities.
usage: patch_calendar.py <v21.html> <v22.html>; hash-locked, every anchor exactly once, reversible."""
import hashlib, sys
from pathlib import Path
BASE = '7d957fab4461e4994f97b41cc879e60a528e23afb22d65ad093bc8868a1d5386'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
JS = r"""
// G01 (V22): event calendar. Read-only view over the real rights/timers; no new event, reward or access rule.
const KM205_DEFS=()=>[KM3132_XPA,KM3132_XPD,KM1101_RES,KM3167_GEAR,KM388_DUNGEON,KM3102_ELITE,KM3104_WORLD];
function km205Clock(now=Date.now()){const t=new Date(now+3*3600000);return String(t.getUTCHours()).padStart(2,'0')+':'+String(t.getUTCMinutes()).padStart(2,'0');}
function km205Go(id){if(!km3134Can()||km395Suspended()||km325RewardOpen)return;const r=typeof km196Rule==='function'&&km196Rule(id);if(r&&r.ready)return r.go();if(id==='res_vault')return km1101UI();if(id==='iron_vault')return km3167VaultUI();km3124Category('boss');}
function km205Rows(now=Date.now()){
 const rows=[],day=km3101Day(now),reset=(day+1)*86400000-3*3600000,wk=km3131Week(day),wreset=(wk+7)*86400000-3*3600000;
 for(const def of KM205_DEFS()){const a=km3102Access(def,state,now),go=def.kind==='xparena'?'xparena':def.kind==='xpdungeon'?'xpdungeon':def.kind==='resvault'?'res_vault':def.kind==='gearvault'?'iron_vault':'boss';
  const row={id:def.id,name:def.name,go};
  if(a.rollback){row.group='clock';row.text='Cihaz saati geride';}
  else if(a.locked){row.group='locked';row.text=def.kind==='resvault'?'Gerekli: '+km1101Lock():km3102Label(def,state,now);}
  else if(def.kind==='individual'){const w=km3103Wallet(state,now);if(w.tickets>=KM3103_COST){row.group='active';row.text='Bilet '+w.tickets+'/'+KM3103_DAILY_TICKETS+' · giriş '+KM3103_COST+' bilet';}else{row.group='done';row.text='Bilet '+w.tickets+'/'+KM3103_DAILY_TICKETS+' · yenilenme';row.at=reset;}}
  else if(a.cooldown>0){row.group='soon';row.text='Yeniden doğuş';row.at=now+a.cooldown*1000;}
  else if(a.remaining===0){row.group='done';row.text='Bugünkü haklar bitti · yenilenme';row.at=reset;}
  else {row.group='active';row.text=a.remaining===null?'Hazır · zaferden sonra '+Math.round(def.respawn/60)+' dk yeniden doğuş':'Kalan hak '+a.remaining+'/'+def.daily;}
  rows.push(row);}
 if(km122Open(state)){const h=km122Ledger(state),left=h.list.filter(o=>!o.c).length;rows.push(km3131Blocked(state,now)?{id:'hunt',name:'Günlük av emirleri',go:'daily',group:'clock',text:'Cihaz saati geride'}:left?{id:'hunt',name:'Günlük av emirleri',go:'daily',group:'active',text:'Kalan emir '+left+'/'+h.list.length}:{id:'hunt',name:'Günlük av emirleri',go:'daily',group:'done',text:'Bugünkü emirler tamam · yenilenme',at:reset});}
 rows.push({id:'dayreset',name:'Günlük yenilenme',group:'soon',text:'Haklar, biletler, av emirleri · 00.00',at:reset,go:null});
 rows.push({id:'weekreset',name:'Haftalık yenilenme',group:'soon',text:'Haftalık giriş ve puan · Pazartesi 00.00',at:wreset,go:null});
 return rows;
}
function km205Html(now=Date.now()){
 const rows=km205Rows(now),blocked=rows.some(r=>r.group==='clock')||km3131Blocked(state,now);
 const card=r=>`<article class="km3131card km205row" data-km205="${r.id}" data-group="${r.group}"><div><b>${r.name}</b><small>${r.text}${r.at?' <b class="km205cd" data-km205at="'+r.at+'">'+km3130Time(r.at)+'</b>':''}</small></div>${r.go&&r.group!=='clock'?`<button data-km205go="${r.go}">${r.group==='active'?'Git':'İncele'}</button>`:''}</article>`;
 const sec=(g,t,empty)=>{const list=rows.filter(r=>r.group===g);return `<h3>${t}</h3>`+(list.length?list.map(card).join(''):`<p class="km3126note">${empty}</p>`);};
 return `<div class="km205clock" id="km205cal"><span>Türkiye saati</span><b id="km205Now">${km205Clock(now)}</b><small>Cihaz saati · UTC+3 · sunucu saati yok</small></div>${blocked?'<p class="km3131warn">Cihaz saati geri alınmış. Haklar ve ödüller geçici olarak kilitli.</p>':''}${blocked?sec('clock','Saat hatası','—'):''}${sec('active','Aktif','Şu an açık hak yok.')}${sec('soon','Yaklaşan','Yaklaşan yok.')}${sec('done','Bugün biten','Bugün biten yok.')}${sec('locked','Kilitli','Kilitli içerik yok.')}<p class="km3126note">Takvim gerçek hak ve sayaçlardan okunur. Saatli canlı etkinlik tanımlanmadı; ödül ve süre değerleri onay bekliyor.</p>`;
}
setInterval(()=>{const cal=$('km205cal');if(!cal||$('modal').classList.contains('hidden')||km388Run)return;const now=Date.now(),n=$('km205Now');if(n)n.textContent=km205Clock(now);let due=false;for(const el of document.querySelectorAll('[data-km205at]')){const at=+el.dataset.km205at;el.textContent=km3130Time(at);if(at<=now)due=true;}if(due){const body=$('modalBody'),y=body.scrollTop;km3124Category('event',1);body.scrollTop=y;}},1000);
"""
pairs = [
 ('<h3>Açık etkinlikler</h3><div class="km3131card"><div><b>Günlük etkinlik</b><small>00.00–24.00 • ${km3131Date(d.day)}</small></div><span>Açık</span></div><div class="km3131card"><div><b>Haftalık görevler</b><small>${km3131Date(d.week)} – ${km3131Date(d.week+6)}</small></div><span>Açık</span></div><p class="km3126note">Saatli canlı etkinlikler henüz uygulanmadı.</p>`;}',
  '${km205Html()}`;}'),
 ("if($('km3131Quest'))$('km3131Quest').onclick=()=>openModal('quests');",
  "body.querySelectorAll('[data-km205go]').forEach(b=>b.onclick=()=>km205Go(b.dataset.km205go));if($('km3131Quest'))$('km3131Quest').onclick=()=>openModal('quests');"),
 ("let km3131ViewDay=null,km3131ViewBlocked=null;\n", "let km3131ViewDay=null,km3131ViewBlocked=null;\n" + JS),
 (".km204exp{opacity:.62}",
  ".km204exp{opacity:.62}.km205clock{display:grid;grid-template-columns:auto 1fr;align-items:baseline;gap:2px 8px;margin:6px 0 4px;padding:7px 10px;border-radius:8px;background:#1f2a3d;color:#dfe8f5}.km205clock b{font-size:20px;text-align:right}.km205clock small{grid-column:1/-1;font-size:10px;opacity:.75}.km205row button{min-width:72px;min-height:44px}.km205cd{font-variant-numeric:tabular-nums;color:#7b3a24}.km205row[data-group=done]{opacity:.78}.km205row[data-group=locked]{opacity:.62}"),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor', old[:90], s.count(old)); s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1; r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8')); print(hashlib.sha256(s.encode('utf-8')).hexdigest())
