"""P0: an instance entry interrupted before the fight really started gives the right back (V15 -> V16).
The entry checkpoint carries the exact pre-entry rows (daily row, boss wallet, Sınav Mührü ledger).
The first real damage writes one more checkpoint with fought=1. On boot an unfought marker of the same day,
with the clock not moved back, restores the rows once per mode per day. Normal saves always write the marker as null.
If the boot save fails the refund stays applied in memory; the next successful save makes it durable together with the cap.
usage: patch_entry_refund.py <v15.html> <v16.html>; hash-locked, every anchor exactly once, reversible."""
import hashlib, sys
from pathlib import Path
BASE = 'dd4224a4027f0faaff8678e2493dbaee1a042922802f9537eb6150a2b386e2d4'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
CORE = r"""// P0 (FBX15 XP entry RED): interrupted entry before the fight started -> exact pre-entry rows back, once per mode per day.
let km1104Marking=false,km1104Note='';
function km1104San(raw){if(!raw||typeof raw!=='object'||Array.isArray(raw))return null;const id=String(raw.id||'');if(!/^[a-z0-9_]{1,40}$/.test(id)||!Number.isSafeInteger(raw.day)||!Number.isSafeInteger(raw.at)||raw.day<0||raw.at<0)return null;const p=raw.prev&&typeof raw.prev==='object'&&!Array.isArray(raw.prev)?raw.prev:{};const row=p.row?km3101San({[id]:p.row})[id]||null:null;if(p.row&&!row)return null;const wallet=p.wallet&&km3103ValidWallet(p.wallet)?JSON.parse(JSON.stringify(p.wallet)):null;if(p.wallet&&!wallet)return null;return {id,day:raw.day,at:raw.at,fought:raw.fought===1?1:0,ticket:raw.ticket===1?1:0,prev:{row,wallet,jade:p.jade?km1103San(p.jade):null}};}
function km1104Cap(raw,now=Date.now()){const d=km3101Day(now),r=raw&&typeof raw==='object'&&!Array.isArray(raw)?raw:{};const ids=Number(r.day)===d&&Array.isArray(r.ids)?r.ids.filter(x=>typeof x==='string'&&/^[a-z0-9_]{1,40}$/.test(x)).slice(0,40):[];return {day:d,ids:[...new Set(ids)]};}
function km1104Mark(){if(!km388Run||km388Run.status!=='active'||km388Run.km1104)return;const e=km388Run.snapshot&&km388Run.snapshot.entry1104;if(!e)return;const p=state.player;if(!(p.hp<p.maxHp||state.enemies.some(x=>x.dead||x.hp<x.maxHp)))return;km388Run.km1104=true;e.fought=1;km1104Marking=true;let js=null;try{js=save(true,km388Run.snapshot,true)}catch(err){}finally{km1104Marking=false;}
 // localStorage reaches disk late; a sudden kill could leave only the entry copy (fought=0) in IndexedDB -> write the mark there too.
 if(js&&typeof js==='string'&&km328Db&&!(typeof KM220_PREVIEW!=='undefined'&&KM220_PREVIEW)){km328Pending=null;kmWriteSnapshot(js).catch(()=>{});}}
function km1104Boot(old,now=Date.now()){const e=km1104San(old&&old.entry1104);state.entry1104=null;if(!old||!old.dungeonInterrupted||!e)return '';const cap=km1104Cap(old.refund1104,now);
 if(e.fought||km3101Day(now)!==e.day||now<e.at||cap.ids.includes(e.id))return '';
 const life=km3101San(state.bossLife);if(e.prev.row)life[e.id]=e.prev.row;else delete life[e.id];state.bossLife=life;if(e.prev.wallet)state.bossWallet=e.prev.wallet;if(e.ticket&&e.prev.jade)state.jade110=e.prev.jade;
 cap.ids.push(e.id);state.refund1104=cap;
 // A failed write keeps the refund in memory: the disk still holds the marker without the cap, and the next successful save
 // (local or IndexedDB mirror) writes refund + cap together, so the marker is never dropped and never paid twice.
 const what=e.ticket?'Sınav Mührü':'giriş hakkı';
 if(!save(false,null,true))return 'Giriş tamamlanamadı • '+what+' iade edildi • kayıt yazılamadı, ilk başarılı kayıtta kalıcı olacak';
 return 'Giriş tamamlanamadı • '+what+' iade edildi';}
function km3101Reserve(def,ledger,now=Date.now()){"""
pairs = [
 ('function km3101Reserve(def,ledger,now=Date.now()){', CORE),
 ("if((km388Run&&(!world||km388Run.status==='active'))||(km390Entering&&checkpoint!==true))return;",
  "if((km388Run&&!km1104Marking&&(!world||km388Run.status==='active'))||(km390Entering&&checkpoint!==true))return;"),
 ("jade110:src.jade110?km1103San(src.jade110):null,",
  "jade110:src.jade110?km1103San(src.jade110):null,entry1104:checkpoint===true?km1104San(src.entry1104):null,refund1104:km1104Cap(src.refund1104),"),
 ("const oldWallet=state.bossWallet,spent=km3103Spend(def,state);if(!spent)return false;",
  "const oldWallet=state.bossWallet,spent=km3103Spend(def,state);if(!spent)return false;{const now=Date.now();state.entry1104={id:def.id,day:km3101Day(now),at:now,fought:0,ticket:km1103Pass?1:0,prev:{row:oldLedger[def.id]||null,wallet:km3103Wallet(state),jade:km1103Pass&&oldJade?km1103San(oldJade):null}};}"),
 ("if(!safe){state.bossLife=oldLedger;state.bossWallet=oldWallet;state.jade110=oldJade;save();",
  "if(!safe){state.bossLife=oldLedger;state.bossWallet=oldWallet;state.jade110=oldJade;state.entry1104=null;save();"),
 ("if(km395Suspended()){state.bossLife=oldLedger;state.bossWallet=oldWallet;state.jade110=oldJade;save();",
  "if(km395Suspended()){state.bossLife=oldLedger;state.bossWallet=oldWallet;state.jade110=oldJade;state.entry1104=null;save();"),
 ("function km388Tick(dt){if(km388Run.status!=='active')return true;",
  "function km388Tick(dt){if(km388Run.status!=='active')return true;km1104Mark();"),
 ("km388Run=null;km3110Cache=null;state=snapshot;",
  "km388Run=null;km3110Cache=null;state=snapshot;state.entry1104=null;"),
 ("state.jade110=old.jade110?km1103San(old.jade110):null;",
  "state.jade110=old.jade110?km1103San(old.jade110):null;state.refund1104=km1104Cap(old.refund1104);state.entry1104=null;"),
 ("notify(old.dungeonInterrupted?'Zindan yarıda kaldı • ana dünya kaydı geri yüklendi':",
  "notify(old.dungeonInterrupted?((km1104Note=km1104Boot(old))||'Zindan yarıda kaldı • ana dünya kaydı geri yüklendi'):"),
 # the IndexedDB boot notice is shown right after restore(); keep the refund line visible instead of overwriting it
 ("if(km328FromIdb)notify('Kayıt güvenli kopyadan (IndexedDB) yüklendi')",
  "if(km328FromIdb)notify(km1104Note?km1104Note+' • güvenli kopyadan yüklendi':'Kayıt güvenli kopyadan (IndexedDB) yüklendi')"),
 ("state.jade110=null;state.fly1010=0;", "state.jade110=null;state.entry1104=null;state.refund1104=null;state.fly1010=0;"),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor', old[:90], s.count(old)); s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1, ('reverse', new[:80]); r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8')); print(hashlib.sha256(s.encode('utf-8')).hexdigest())
