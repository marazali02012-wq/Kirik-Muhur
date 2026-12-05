"""Hash-gated 11.1 patch: resource dungeon "Hazine Mahzeni" (V11 -> V12).

Built on the existing, working single-guardian dungeon path (Demir Mahzen / km388Start / km3107Grant):
same admission, daily right ledger (bossLife), 180 s timer, attack patterns, victory snapshot save.
Proposed values (user: "Devam"), all in KM1101_RES / km3107Loot:
  * opens at Sv 25 and 12 main quests; 2 daily rights, Turkey 00.00 reset (same ledger as other dungeons);
  * guardian: arena boss type, level 25, HP x5, ATK x1.8, DEF x1.3; patterns line + mark;
  * victory: gold 150 + 8*Sv and dust 12 + floor(Sv/4) (Sv capped at 500); no equipment;
  * defeat, timeout and leaving give nothing; the right is spent on entry (existing rule).
The menu entry "Kaynak zindanı" (until now "Mekanik hazırlanıyor") becomes real.
usage: python3 patch_resource_vault.py <V11 index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path
BASE = 'cf1ef934e84e1fb5a4a8a864ce830de08b0be27f6fe6661039f6db39df925c81'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
UI = r"""<script id="km1101ResScript">
// 11.1: Hazine Mahzeni, the resource dungeon. Same admission, rights and victory path as Demir Mahzen; gold and dust only.
function km1101Lock(w=state){const d=KM1101_RES;return [w.missionIndex<d.unlock?d.unlock+'. ana görev':'',w.level<d.level?'Sv '+d.level:''].filter(Boolean).join(' · ');}
// the shared label assumes every lock is a story gate; name the real missing requirement here
function km1101State(a=km3102Access(KM1101_RES)){return a.locked?'Gerekli: '+km1101Lock():km3102Label(KM1101_RES);}
function km1101UI(){if(!km3134Can())return;km3124Current='dungeon';km3124Selected=0;km3124Parent=null;const d=KM1101_RES,a=km3102Access(d),l=km3107Loot(d),body=$('modalBody'),el=$('modal');state.paused=true;km395Release();el.classList.remove('hidden','km364open','km3106open','rewardVisible');body.classList.remove('km364','km3106body','worldpanel','rewardPanel','km3143bag','km3143forge');el.onclick=null;const row=(n,v,t)=>`<div><span>${n}</span><b class="${v>=t?'ok':''}">${v} / ${t}</b></div>`;
 body.innerHTML=`<section class="km3166 km1101"><div class="km3146head"><h1>HAZİNE MAHZENİ</h1><button class="outlined" id="km1101Close" aria-label="Oyuna dön">×</button></div><div class="km3166crest"><canvas id="km1101Portrait" width="100" height="116"></canvas><b>Hazine Bekçisi</b><small id="km1101Rights">Tek oyuncu · ${d.time} sn · Günlük ${a.remaining}/${d.daily} hak</small></div><div class="km3166req">${row('Seviye',state.level,d.level)}${row('Ana görev',state.missionIndex,d.unlock)}</div>${km3107Tiles(l)}<button class="primary" id="km1101Enter" ${a.allowed?'':'disabled'}>${a.allowed?'MÜCADELEYE GİR':'GİRİŞ KAPALI'}</button><p class="km3166note" id="km1101State">${km1101State(a)}</p><p class="km3166note">Kaynak zindanı: zaferde seviyeye göre altın ve ruh tozu, eşya yok. Hak girişte düşer; yenilgi, süre dolması veya çıkış ödül vermez. Haklar Türkiye saatiyle 00.00 yenilenir.</p><button class="outlined" id="km1101Back">‹ Zindan menüsü</button></section>`;
 km3106Portrait({...d,kind:'elite'},$('km1101Portrait'));$('km1101Close').onclick=closeModal;$('km1101Back').onclick=()=>km3124Category('dungeon',0);$('km1101Enter').onclick=async()=>{if(await km388Start(KM1101_RES))return;km1101UI()};body.scrollTop=0;}
{const det=km3123Detail;km3123Detail=function(e){if(e&&e.id==='resdungeon')return km1101UI();return det(e)};
 const ent=km3124Entries;km3124Entries=function(){return ent().map(e=>e.id==='resdungeon'?{...e,title:'Hazine Mahzeni',detail:'Sv25 · 12 ana görev · 2 günlük hak · altın ve ruh tozu',mode:'resvault',open:km3102Access(KM1101_RES).allowed}:e)};
 const om=openModal;openModal=function(mode){if(mode==='resvault')return km1101UI();return om(mode)};}
setInterval(()=>{const r=document.getElementById('km1101Rights');if(!r||$('modal').classList.contains('hidden'))return;const d=KM1101_RES,a=km3102Access(d),t='Tek oyuncu · '+d.time+' sn · Günlük '+a.remaining+'/'+d.daily+' hak';if(r.textContent!==t)r.textContent=t;const s=$('km1101State'),x=km1101State(a);if(s&&s.textContent!==x)s.textContent=x;const b=$('km1101Enter');if(b&&b.disabled===a.allowed){b.disabled=!a.allowed;b.textContent=a.allowed?'MÜCADELEYE GİR':'GİRİŞ KAPALI';}},1000);
</script>
</body>"""
pairs = [
# 1. definition next to Demir Mahzen, registered with every boss/dungeon (ledger sanitizer, labels)
("const KM3102_BOSSES=Object.freeze([KM3167_GEAR,",
 "const KM1101_RES=Object.freeze({id:'res_vault',zone:'arena',name:'Hazine Mahzeni',kind:'resvault',type:'boss',level:25,unlock:12,time:180,daily:2,respawn:0,entry:[850,600],boss:[930,445],hpMul:5,atkMul:1.8,defMul:1.3,visual:'elite'});\nconst KM3102_BOSSES=Object.freeze([KM3167_GEAR,KM1101_RES,"),
# 2. admission: level gate (mission gate is the shared rule)
("(def.kind==='gearvault'&&!km3159Qualified(def,world))",
 "(def.kind==='gearvault'&&!km3159Qualified(def,world))||(def.kind==='resvault'&&world.level<def.level)"),
# 3. loot: gold + dust scaled by level, no gear
("function km3107Loot(def){",
 "function km3107Loot(def){\n if(def.kind==='resvault'){const w=km388Run?.snapshot||state,lv=Math.max(1,Math.min(500,Number(w.level)||1));return {gold:150+8*lv,dust:12+Math.floor(lv/4),slot:null,tier:0,rarity:0,stars:0};}"),
("try{state=world; {const id=km332Make(l.slot,l.tier,l.rarity,l.stars||0);result.mailed=km200Place(id,world)==='mail';result.item=id;result.name=itemdefs[id].name;}",
 "try{state=world; if(l.slot){const id=km332Make(l.slot,l.tier,l.rarity,l.stars||0);result.mailed=km200Place(id,world)==='mail';result.item=id;result.name=itemdefs[id].name;}"),
("const gear=l.converted?", "const gear=!l.slot?'':l.converted?"),
# 4. guardian name and attack patterns
("name:def.kind==='gearvault'?'Mahzen Muhafızı':", "name:def.kind==='gearvault'?'Mahzen Muhafızı':def.kind==='resvault'?'Hazine Bekçisi':"),
("tower:['mark','line','pulse']});", "tower:['mark','line','pulse'],resvault:['line','mark']});"),
# 5. menu rule: real status, real screen
("if(id==='offline')return known(",
 "if(id==='resdungeon'){const a=km3102Access(KM1101_RES);return known(a.allowed,a.locked?km1101Lock(w):km3102Label(KM1101_RES),()=>km1101UI(),'Sv 25 · 12 ana görev · altın ve ruh tozu');}\n if(id==='offline')return known("),
("</body>", UI),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor count', s.count(old), old[:80]); s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1, ('reverse', new[:80]); r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8')); print(hashlib.sha256(s.encode('utf-8')).hexdigest())
