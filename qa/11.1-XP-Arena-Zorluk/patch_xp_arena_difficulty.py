"""Hash-gated 11.1 patch: the XP Arena gets the same four difficulties as the XP dungeon (V13 -> V14).

Proposed values (user: "Listeden devam bitir hepsini"); the table is the existing KM3132_DIFF
(level gate, enemy HP/ATK and XP multipliers), so both XP modes stay one rule:
  Normal Sv4 · Zor Sv30 (XP x1.25, HP x1.6, ATK x1.35) · Kâbus Sv80 (x1.5, x2.4, x1.75)
  · Cehennem Sv150 (x1.8, x3.5, x2.2)
* the arena keeps its own 3 daily rights; difficulty never adds entries;
* the arena choice is separate from the dungeon choice (km1102Diff vs km3132Diff);
* first win on each harder arena difficulty pays once, half of the dungeon's bonus
  (Zor 200 gold + 15 dust, Kâbus 750 + 45, Cehennem 2000 + 110), recorded as xpa_first_<n>
  in the same bossLife ledger and the same snapshot save; a failed save rolls everything back.
usage: python3 patch_xp_arena_difficulty.py <V13 index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path
BASE = '1ff98dc805d72fb36a0191c5be3ef95293aaa33e482e5ff926e971d897806952'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
pairs = [
("function km3132DiffOf(run){return run?.def?.kind==='xpdungeon'&&",
 "// 11.1: XP Arena difficulties share KM3132_DIFF; separate choice and first-win ids, half the dungeon bonus.\nlet km1102Diff=0;\nfunction km1102Sel(def){return def?.kind==='xparena'?km1102Diff:km3132Diff;}\nfunction km1102Set(def,i){if(def?.kind==='xparena')km1102Diff=i;else km3132Diff=i;}\nfunction km1102First(def,i){const x=KM3132_DIFF[i]||KM3132_DIFF[0];return def?.kind==='xparena'?{gold:Math.floor(x.gold/2),dust:Math.floor(x.dust/2)}:{gold:x.gold,dust:x.dust};}\nfunction km3132DiffOf(run){return km3132IsXP(run?.def)&&"),
("function km3132FirstId(i){return 'xpd_first_'+i;}",
 "function km3132FirstId(i,k='xpdungeon'){return (k==='xparena'?'xpa_first_':'xpd_first_')+i;}"),
("function km3132FirstDone(i,w=state){return i>0&&(km3101San(w?.bossLife)[km3132FirstId(i)]?.wins||0)>0;}",
 "function km3132FirstDone(i,w=state,k='xpdungeon'){return i>0&&(km3101San(w?.bossLife)[km3132FirstId(i,k)]?.wins||0)>0;}"),
("(def.kind==='xpdungeon'&&KM3132_DIFF[i]?KM3132_DIFF[i].xp:1)", "(km3132IsXP(def)&&KM3132_DIFF[i]?KM3132_DIFF[i].xp:1)"),
("km388Run.diff=def.kind==='xpdungeon'&&km3132DiffOpen(km3132Diff,snapshot)?km3132Diff:0",
 "km388Run.diff=km3132IsXP(def)&&km3132DiffOpen(km1102Sel(def),snapshot)?km1102Sel(def):0"),
("if(di>0&&!km3132FirstDone(di,w)){const plan=km213WalletPlan(w,'dungeon-first',dm.gold,dm.dust);if(plan&&km213WalletApply(w,plan)){w.bossLife={...km3101San(w.bossLife),[km3132FirstId(di)]:{day:0,used:0,readyAt:0,lastAt:0,wins:1}};first={gold:dm.gold,dust:dm.dust};}}",
 "if(di>0&&!km3132FirstDone(di,w,run.def.kind)){const fb=km1102First(run.def,di),plan=km213WalletPlan(w,'dungeon-first',fb.gold,fb.dust);if(plan&&km213WalletApply(w,plan)){w.bossLife={...km3101San(w.bossLife),[km3132FirstId(di,run.def.kind)]:{day:0,used:0,readyAt:0,lastAt:0,wins:1}};first=fb;}}"),
("if(def.kind==='xpdungeon'&&!km3132DiffOpen(km3132Diff))km3132Diff=0;const di=def.kind==='xpdungeon'?km3132Diff:0,dx=KM3132_DIFF[di];",
 "if(km3132IsXP(def)&&!km3132DiffOpen(km1102Sel(def)))km1102Set(def,0);const di=km3132IsXP(def)?km1102Sel(def):0,dx=KM3132_DIFF[di],fb=km1102First(def,di);"),
("${def.kind==='xpdungeon'?`<div class=\"km3132diff\"", "${km3132IsXP(def)?`<div class=\"km3132diff\""),
("i&&!km3132FirstDone(i)?'İlk zafer ödülü'", "i&&!km3132FirstDone(i,state,def.kind)?'İlk zafer ödülü'"),
("${def.kind==='xpdungeon'?`<dt>Zorluk</dt>", "${km3132IsXP(def)?`<dt>Zorluk</dt>"),
("${di&&!km3132FirstDone(di)?`<dt>İlk zafer</dt><dd>+${dx.gold} altın · +${dx.dust} ruh tozu · bir kez</dd>`:''}",
 "${di&&!km3132FirstDone(di,state,def.kind)?`<dt>İlk zafer</dt><dd>+${fb.gold} altın · +${fb.dust} ruh tozu · bir kez</dd>`:''}"),
("${def.kind==='xpdungeon'?' Dört zorluk aynı günlük hakkı kullanır.':''}", "${km3132IsXP(def)?' Dört zorluk aynı günlük hakkı kullanır.':''}"),
("if(!km3132DiffOpen(i))return;km3132Diff=i;km3132Detail(def);", "if(!km3132DiffOpen(i))return;km1102Set(def,i);km3132Detail(def);"),
("${d.kind==='xpdungeon'?' · '+KM3132_DIFF[km3132DiffOf(r)].n:''}", "${km3132IsXP(d)?' · '+KM3132_DIFF[km3132DiffOf(r)].n:''}"),
("source:'Görev ödülü · Av · Boss ve kule zaferi · Zindan ilk zaferi · ",
 "source:'Görev ödülü · Av · Boss ve kule zaferi · Zindan ilk zaferi · Arena ilk zaferi · "),
("source:'Görev ödülü · Dünya ganimeti · Boss ve kule zaferi · Zindan ilk zaferi · ",
 "source:'Görev ödülü · Dünya ganimeti · Boss ve kule zaferi · Zindan ilk zaferi · Arena ilk zaferi · "),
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
