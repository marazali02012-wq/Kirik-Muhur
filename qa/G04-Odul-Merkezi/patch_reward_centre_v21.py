"""G04 Ödül merkezi tamamlama (V20 -> V21). Command 05.12.2026 G04: "seviye ... ödülleri; hak edildi/teslim edildi/kaçırıldı;
tek teslim, dolu çanta, yeniden giriş. Gerçek olmayan ödül gösterme."
 - Uçan Ayakkabı at its cap (99): the daily login reward used to clamp the shoe away silently (Math.min). Now the claim is
   refused with the reason, the card says "Ayakkabı dolu", HEPSİNİ AL skips it; gold/dust amounts unchanged.
 - Seviye ödülleri (KM335_LVREW, auto-delivered by the existing 2 s retry): read-only status in Ödüller: Teslim edildi /
   Sv n / Otomatik gelir. A full bag never blocks them: the existing placement sends the gear to Ödül postası, so the
   centre shows the real mail count with an Aç button (opens the existing mail page). No new claim path, no new reward.
usage: patch_reward_centre_v21.py <v20.html> <v21.html>; hash-locked, every anchor exactly once, reversible."""
import hashlib, sys
from pathlib import Path
BASE = '83290b9f259583bf4fbdbd86c71d6d57ff0ebb127465c0db118b4123a6b90d82'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
pairs = [
 # claim refuses a shoe that would be clamped away
 (" if(!r||km3131Status(id,d)!=='ready')return false;\n const plan=km213WalletPlan(state,'event-reward',r.gold,r.dust);if(!plan){notify('Ödül için kaynak kaydı geçersiz.');return false;}",
  " if(!r||km3131Status(id,d)!=='ready')return false;\n if(km204FlyFull(r)){notify('Uçan Ayakkabı dolu ('+km1010Count()+'/'+KM1010.cap+'); önce birini kullan.');return false;}\n const plan=km213WalletPlan(state,'event-reward',r.gold,r.dust);if(!plan){notify('Ödül için kaynak kaydı geçersiz.');return false;}"),
 # card
 ("function km3131RewardCard(r,d,blocked){const st=km3131Status(r.id,d),wallet=!!km213WalletPlan(state,'event-reward',r.gold,r.dust);",
  "function km3131RewardCard(r,d,blocked){const st=km3131Status(r.id,d),wallet=!!km213WalletPlan(state,'event-reward',r.gold,r.dust),full=st==='ready'&&km204FlyFull(r);"),
 ("<button data-km3131claim=\"${r.id}\" ${st!=='ready'||blocked||!wallet?'disabled':''}>${st==='claimed'?'Alındı':st!=='ready'?'Kilitli':blocked?'Saat hatası':!wallet?'Kayıt hatası':'Al'}</button>",
  "<button data-km3131claim=\"${r.id}\" ${st!=='ready'||blocked||!wallet||full?'disabled':''}>${st==='claimed'?'Alındı':st!=='ready'?'Kilitli':blocked?'Saat hatası':!wallet?'Kayıt hatası':full?'Ayakkabı dolu':'Al'}</button>"),
 # header/summary count = what HEPSİNİ AL really takes
 ("ready=[...KM3131_TASKS,...KM3131_REWARDS].filter(r=>!blocked&&km3131Status(r.id,d)==='ready'&&km213WalletPlan(state,'event-reward',r.gold,r.dust)).length;",
  "ready=blocked?0:km204Ready(d).filter(r=>km213WalletPlan(state,'event-reward',r.gold,r.dust)).length;"),
 ("function km204Ready(d){return [...KM3131_TASKS,...KM3131_REWARDS].filter(r=>km3131Status(r.id,d)==='ready');}",
  "function km204FlyFull(r){return !!r.fly&&km1010Count()+r.fly>KM1010.cap;}\nfunction km204Ready(d){return [...KM3131_TASKS,...KM3131_REWARDS].filter(r=>km3131Status(r.id,d)==='ready'&&!km204FlyFull(r));}\nfunction km204LevelState(r){if(state.questRewards.includes('lv335-'+r.lv))return 'done';if(state.level<r.lv)return 'locked';return 'pending';}\nfunction km204LevelHtml(){return KM335_LVREW.map(r=>{const s=km204LevelState(r);return `<article class=\"km3131card km204lv\" data-km204lv=\"${r.lv}\" data-state=\"${s}\"><div><b>Seviye ${r.lv} ödülü</b><small>◆ ${r.coin} altın · ❖ ${r.mat} ruh tozu${r.gear?' · ✦ 1 ekipman':''}</small></div><span class=\"km204st\">${s==='done'?'Teslim edildi':s==='locked'?'Sv '+r.lv:'Otomatik gelir'}</span></article>`}).join('')+'<p class=\"km3126note\">Seviye ödülleri otomatik verilir; çanta doluysa ekipman ödül postasına gider.</p>';}\nfunction km204MailHtml(){const n=km200Mail().filter(id=>itemdefs[id]?.slot).length;return n?`<article class=\"km3131card km204mail\"><div><b>Ödül postası</b><small>${n} eşya bekliyor · çanta ${km332Count()}/${km200Cap()}</small></div><button data-km204mail>Aç</button></article>`:'';}"),
 # ClaimAll message when only a full-shoe reward is left
 ("if(!got.length)return {ok:false,why:'none'};",
  "if(!got.length)return {ok:false,why:[...KM3131_TASKS,...KM3131_REWARDS].some(r=>km3131Status(r.id,d)==='ready'&&km204FlyFull(r))?'fly':'none'};"),
 ("r.why==='clock'?'Cihaz saati geride; ödüller kilitli.':'Ödül alınamadı.');km3124Category('event',index);};",
  "r.why==='clock'?'Cihaz saati geride; ödüller kilitli.':r.why==='fly'?'Uçan Ayakkabı dolu ('+km1010Count()+'/'+KM1010.cap+'); önce birini kullan.':'Ödül alınamadı.');km3124Category('event',index);};if(body.querySelector('[data-km204mail]'))body.querySelector('[data-km204mail]').onclick=()=>{openModal('inventory');$('modalBody').querySelector('[data-km364page=mail]')?.click()};"),
 ("<h3>Süresi geçen ödüller</h3>${km204ExpHtml(d)}",
  "${km204MailHtml()}<h3>Seviye ödülleri</h3>${km204LevelHtml()}<h3>Süresi geçen ödüller</h3>${km204ExpHtml(d)}"),
 (".km204exp{opacity:.62}",
  ".km204exp{opacity:.62}.km204st{font-size:11px;font-weight:700;min-width:84px;text-align:center;color:#6b4a2a}.km204lv[data-state=done] .km204st{color:#3f7a4c}.km204mail button{min-width:84px;min-height:44px}"),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor', old[:90], s.count(old)); s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1; r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8')); print(hashlib.sha256(s.encode('utf-8')).hexdigest())
