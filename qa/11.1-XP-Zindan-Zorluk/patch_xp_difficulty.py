"""Hash-gated 11.1 patch: four XP dungeon difficulties with one shared daily right.

Values are the developer's proposal (user said "Devam" to proceed with proposed values); every
number lives in KM3132_DIFF so it can be tuned in one place.
  Normal   Sv4    XP x1     enemy HP x1    ATK x1     first win: -
  Zor      Sv30   XP x1.25  enemy HP x1.6  ATK x1.35  first win: 400 gold + 30 dust
  Kâbus    Sv80   XP x1.5   enemy HP x2.4  ATK x1.75  first win: 1500 gold + 90 dust
  Cehennem Sv150  XP x1.8   enemy HP x3.5  ATK x2.2   first win: 4000 gold + 220 dust
* The daily right stays the dungeon's single counter (2/day): difficulty does not add entries.
* Difficulty is fixed when the run starts (km388Run.diff); a locked choice falls back to Normal.
* First-win bonus is paid once per difficulty, recorded in the persisted bossLife ledger
  (id xpd_first_<n>) inside the same snapshot save as the XP; a failed save rolls both back.
* The wallet route 'dungeon-first' is a new grant route; the material table names the source.
usage: python3 patch_xp_difficulty.py <V8 index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path
BASE = '5b1eb20e9f1199a0cff7a04a66cf5bcab859d2cd3b4f2712738fb8d10b8e7f66'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
pairs = [
# 1. difficulty table and helpers
("""function km3132Prize(def,lv){return Math.max(1,Math.floor(lv*95*(def.kind==='xpdungeon'?0.8:0.45)));}""",
 """function km3132Prize(def,lv){return Math.max(1,Math.floor(lv*95*(def.kind==='xpdungeon'?0.8:0.45)));}
// 11.1: four XP dungeon difficulties share the dungeon's single daily right; the first win on each harder one pays once.
const KM3132_DIFF=Object.freeze([{n:'Normal',lv:4,xp:1,hp:1,atk:1,gold:0,dust:0},{n:'Zor',lv:30,xp:1.25,hp:1.6,atk:1.35,gold:400,dust:30},{n:'Kâbus',lv:80,xp:1.5,hp:2.4,atk:1.75,gold:1500,dust:90},{n:'Cehennem',lv:150,xp:1.8,hp:3.5,atk:2.2,gold:4000,dust:220}].map(Object.freeze));
let km3132Diff=0;
function km3132DiffOpen(i,w=state){return Number.isInteger(i)&&!!KM3132_DIFF[i]&&Number.isSafeInteger(w?.level)&&w.level>=KM3132_DIFF[i].lv;}
function km3132DiffOf(run){return run?.def?.kind==='xpdungeon'&&Number.isInteger(run.diff)&&KM3132_DIFF[run.diff]?run.diff:0;}
function km3132FirstId(i){return 'xpd_first_'+i;}
function km3132FirstDone(i,w=state){return i>0&&(km3101San(w?.bossLife)[km3132FirstId(i)]?.wins||0)>0;}
function km3132DiffPrize(def,lv,i){return Math.max(1,Math.floor(km3132Prize(def,lv)*(def.kind==='xpdungeon'&&KM3132_DIFF[i]?KM3132_DIFF[i].xp:1)));}"""),
# 2. enemy scaling
("""const hp=Math.round((dungeon?55+wave*19:135)+lv*(dungeon?13:33));""",
 """const dm=KM3132_DIFF[km3132DiffOf(run)],hp=Math.round(((dungeon?55+wave*19:135)+lv*(dungeon?13:33))*dm.hp);"""),
("""attack:Math.round(5+lv*(dungeon?.95:1.6)),""", """attack:Math.round((5+lv*(dungeon?.95:1.6))*dm.atk),"""),
# 3. difficulty fixed at entry
("""if(km3132IsXP(def)){km388Run.wave=1;km388Run.startLevel=snapshot.level;""",
 """if(km3132IsXP(def)){km388Run.wave=1;km388Run.startLevel=snapshot.level;km388Run.diff=def.kind==='xpdungeon'&&km3132DiffOpen(km3132Diff,snapshot)?km3132Diff:0;"""),
# 4. settle: scaled XP + one-time first-win bonus, same save, full rollback
("""const w=run.snapshot,old={level:w.level,xp:w.xp,peri165:w.peri165,xp132:w.xp132,bossLife:w.bossLife,player:{...w.player}},battle=state;
 const result=km3132Award(w,km3132Prize(run.def,run.startLevel),run.def.kind);w.bossLife=km3101Won(run.def,w.bossLife);""",
 """const w=run.snapshot,old={level:w.level,xp:w.xp,peri165:w.peri165,xp132:w.xp132,bossLife:w.bossLife,coins:w.coins,materials:w.materials,player:{...w.player}},battle=state;
 const di=km3132DiffOf(run),dm=KM3132_DIFF[di];let first=null;
 const result=km3132Award(w,km3132DiffPrize(run.def,run.startLevel,di),run.def.kind);w.bossLife=km3101Won(run.def,w.bossLife);
 if(di>0&&!km3132FirstDone(di,w)){const plan=km213WalletPlan(w,'dungeon-first',dm.gold,dm.dust);if(plan&&km213WalletApply(w,plan)){w.bossLife={...km3101San(w.bossLife),[km3132FirstId(di)]:{day:0,used:0,readyAt:0,lastAt:0,wins:1}};first={gold:dm.gold,dust:dm.dust};}}"""),
("""run.reward={xp:result.xp,levels:result.levels};return true;\n}""",
 """run.reward={xp:result.xp,levels:result.levels,diff:di,first};return true;\n}"""),
# 5. wallet route
("""grant=['smelt','smelt-batch','event-reward','growth-reward','quest-reward','world-loot'].includes(route)""",
 """grant=['smelt','smelt-batch','event-reward','growth-reward','quest-reward','world-loot','dungeon-first'].includes(route)"""),
# 6. material table names the new source (gold and dust)
("""source:'Görev ödülü · Av · Boss ve kule zaferi · Eşya eritme · Etkinlik ve gelişim ödülü'""",
 """source:'Görev ödülü · Av · Boss ve kule zaferi · Zindan ilk zaferi · Eşya eritme · Etkinlik ve gelişim ödülü'"""),
("""source:'Görev ödülü · Dünya ganimeti · Boss ve kule zaferi · Eşya eritme · Etkinlik ve gelişim ödülü'""",
 """source:'Görev ödülü · Dünya ganimeti · Boss ve kule zaferi · Zindan ilk zaferi · Eşya eritme · Etkinlik ve gelişim ödülü'"""),
# 7. detail screen: selector, scaled prize, shared-right note, wiring
("""const a=km3102Access(def),d=km3132Ledger(state),prize=km3132Prize(def,state.level);""",
 """if(def.kind==='xpdungeon'&&!km3132DiffOpen(km3132Diff))km3132Diff=0;const di=def.kind==='xpdungeon'?km3132Diff:0,dx=KM3132_DIFF[di];
 const a=km3102Access(def),d=km3132Ledger(state),prize=km3132DiffPrize(def,state.level,di);"""),
("""<em>${km3102Label(def)}</em></div><dl class="km3126facts">""",
 """<em>${km3102Label(def)}</em></div>${def.kind==='xpdungeon'?`<div class="km3132diff" role="radiogroup" aria-label="Zorluk">${KM3132_DIFF.map((x,i)=>`<button data-km3132-diff="${i}" role="radio" aria-checked="${i===di}" ${km3132DiffOpen(i)?'':'disabled'}><b>${x.n}</b><small>${!km3132DiffOpen(i)?'Sv '+x.lv:i&&!km3132FirstDone(i)?'İlk zafer ödülü':'XP ×'+String(x.xp).replace('.',',')}</small></button>`).join('')}</div>`:''}<dl class="km3126facts">"""),
# the live refresh (km3132 detail timer) rewrites dd[1] and dd[4] by index: new rows go after the original five
("""<dt>Normal av XP</dt><dd>${d.used}/${d.budget} bugün</dd></dl>""",
 """<dt>Normal av XP</dt><dd>${d.used}/${d.budget} bugün</dd>${def.kind==='xpdungeon'?`<dt>Zorluk</dt><dd>${dx.n} · düşman can ×${String(dx.hp).replace('.',',')} · saldırı ×${String(dx.atk).replace('.',',')}</dd>${di&&!km3132FirstDone(di)?`<dt>İlk zafer</dt><dd>+${dx.gold} altın · +${dx.dust} ruh tozu · bir kez</dd>`:''}`:''}</dl>"""),
("""<p class="km3126note">Hak girişte düşer. Yenilgi, süre dolması ve çıkışta XP verilmez. Boss bileti kullanılmaz.</p>""",
 """<p class="km3126note">Hak girişte düşer. Yenilgi, süre dolması ve çıkışta XP verilmez. Boss bileti kullanılmaz.${def.kind==='xpdungeon'?' Dört zorluk aynı günlük hakkı kullanır.':''}</p>"""),
("""$('km3132Enter').onclick=()=>km388Start(def);body.scrollTop=0;\n}""",
 """$('km3132Enter').onclick=()=>km388Start(def);body.querySelectorAll('[data-km3132-diff]').forEach(x=>x.onclick=()=>{const i=+x.dataset.km3132Diff;if(!km3132DiffOpen(i))return;km3132Diff=i;km3132Detail(def);});body.scrollTop=0;\n}"""),
# 8. result screen: difficulty and first-win line
("""<small>${d.name}</small><h1>${a==='active'?'MÜCADELE'""",
 """<small>${d.name}${d.kind==='xpdungeon'?' · '+KM3132_DIFF[km3132DiffOf(r)].n:''}</small><h1>${a==='active'?'MÜCADELE'"""),
("""<p class="km3126note">${km3102Label(d,r.snapshot)}</p>${a==='active'?'<button class="primary" id="km3132Resume">""",
 """${r.reward?.first?`<p class="km3126note km3132first">İlk ${KM3132_DIFF[r.reward.diff].n} zaferi: +${r.reward.first.gold} altın · +${r.reward.first.dust} ruh tozu</p>`:''}<p class="km3126note">${km3102Label(d,r.snapshot)}</p>${a==='active'?'<button class="primary" id="km3132Resume">"""),
# 10. countdowns over an hour read h:mm:ss instead of "600:09" (seen on the result screen's daily reset)
("""function km3102Time(sec){sec=Math.max(0,Math.ceil(sec));return String(Math.floor(sec/60)).padStart(2,'0')+':'+String(sec%60).padStart(2,'0');}""",
 """function km3102Time(sec){sec=Math.max(0,Math.ceil(sec));const h=Math.floor(sec/3600),m=String(Math.floor(sec%3600/60)).padStart(2,'0'),x=String(sec%60).padStart(2,'0');return h?h+':'+m+':'+x:m+':'+x;}"""),
# 9. style
("""</script><style id="km3166style">""",
 """</script><style id="km3132diffstyle">.km3132diff{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px;margin:6px 0}.km3132diff button{min-height:46px;display:grid;align-content:center;gap:1px;padding:4px 2px;border:1px solid #6d6a52;border-radius:8px;background:#17262c;color:#f3e3bd;font-size:11.5px;line-height:1.15}.km3132diff button[aria-checked=true]{border-color:#e2c271;background:#2f4a3f;box-shadow:inset 0 0 0 1px #e2c271}.km3132diff button:disabled{opacity:.45}.km3132diff small{font-size:9.5px;color:#d6cba9}.km3132first{color:#ffe39a!important}</style><style id="km3166style">"""),
]
for old, new in pairs:
    a = old.encode(); assert b.count(a) == 1, (b.count(a), old[:100]); b = b.replace(a, new.encode(), 1)
back = b
for old, new in reversed(pairs):
    assert back.count(new.encode()) == 1, new[:90]; back = back.replace(new.encode(), old.encode(), 1)
assert back == src.read_bytes(), 'patch is not reversible'
out.write_bytes(b); print(hashlib.sha256(b).hexdigest(), len(b))
