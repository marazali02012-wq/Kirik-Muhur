"""P1 Akın / hızlı tamamlama (V22 -> V23). Command 05.12.2026 P1: "Akın bileti / daha önce temizlenmiş uygun içeriklerin
hızlı tamamlanması; gerçek giriş hakkı, tek ödül ve bilet kaydı." Reference KFS 098/099 (Hızlı Akın, hak seçimi).
Scope: only the two vaults whose victory reward is fixed and visible before entry (Hazine Mahzeni, Demir Mahzen).
 - Open only after at least one real victory in that vault (wins>0 in bossLife) and only while a daily right is left.
 - Spends exactly one daily right (km3101Reserve) and records a win (km3101Won), like a real victory.
 - Pays exactly the victory reward of km3107Grant (same function, same Demir Mahzen slot rotation, bag-full -> mail),
   counts the daily 'boss' activity exactly like a real victory. No new reward, no new number.
 - One strict save; if it fails every touched field is restored and the generated item definition is removed.
 - Clock moved back / no right / never won / run active / save blocked -> refused.
Not done (needs approval): an Akın Bileti item, its sources and prices; XP Arena/Zindanı sweep (reward depends on play).
usage: patch_sweep.py <v22.html> <v23.html>; hash-locked, every anchor exactly once, reversible."""
import hashlib, sys
from pathlib import Path
BASE = '1787949a773e2789654ac13cec35d018d23bad06538590c578c02fa4de290a49'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
JS = r"""
// P1 Akın (V23): quick clear of a vault the player has already beaten. Same right, same reward, one strict save.
const KM206_DEFS=()=>[KM1101_RES,KM3167_GEAR];let km206Last=null;
function km206Wins(def,w=state){return km3101San(w.bossLife)[def.id]?.wins||0;}
function km206Can(def,w=state,now=Date.now()){return KM206_DEFS().includes(def)&&!!w.classId&&km206Wins(def,w)>0&&km3102Access(def,w,now).allowed;}
function km206Sweep(def,now=Date.now()){
 if(!KM206_DEFS().includes(def)||km388Run||km390Entering||km325RewardOpen||km325SaveBlocked||km395Suspended()||state.mode!=='game'||!state.classId||state.player.hp<=0)return null;
 if(!km206Can(def,state,now)){notify(km206Wins(def)>0?km3102Label(def)+' • akın kapalı':'Akın için önce mahzeni bir kez kazan');return null;}
 const prev={bossLife:state.bossLife,coins:state.coins,materials:state.materials,inv:[...state.inv],mail200:JSON.parse(JSON.stringify(km200Mail(state))),gearSeq:state.gearSeq,event131:state.event131&&JSON.parse(JSON.stringify(state.event131))};
 const reserved=km3101Reserve(def,state.bossLife,now);if(!reserved)return null;
 // Grant before the win is recorded: Demir Mahzen's slot order then matches a real victory (km3107Loot reads wins).
 const r=km3107Grant({def,snapshot:state,status:'won',reward:null});
 state.bossLife=km3101Won(def,reserved,now);
 if(!r||!save(false,null,true)){if(r?.item){delete state.gear[r.item];delete itemdefs[r.item];}state.bossLife=prev.bossLife;state.coins=prev.coins;state.materials=prev.materials;state.inv=prev.inv;state.mail200=prev.mail200;state.gearSeq=prev.gearSeq;state.event131=prev.event131;notify('Kayıt doğrulanamadı • akın iptal edildi, hak ve ödül geri alındı');return null;}
 km206Last={id:def.id,gold:r.gold,dust:r.dust,name:r.item?r.name:'',mailed:!!r.mailed};
 km331Gain([['◆','Altın',r.gold],['❖','Ruh tozu',r.dust],...(r.item?[[itemdefs[r.item].icon,r.name+(r.mailed?' · posta':''),1]]:[])]);try{syncUI()}catch(e){}notify('Hızlı akın tamamlandı: '+def.name);return r;
}
function km206Add(def,enterId,redraw){const enter=$(enterId);if(!enter||$('km206Sweep'))return;const wins=km206Wins(def),ok=km206Can(def),btn=document.createElement('button');
 btn.className='outlined km206sweep';btn.id='km206Sweep';btn.disabled=!ok;btn.textContent=ok?'HIZLI AKIN · 1 hak':wins>0?'HIZLI AKIN · hak yok':'HIZLI AKIN · önce 1 zafer';
 const note=document.createElement('p');note.className='km3166note km206note';note.id='km206Note';
 const last=km206Last&&km206Last.id===def.id?'Son akın: +'+km206Last.gold+' altın, +'+km206Last.dust+' ruh tozu'+(km206Last.name?', '+km206Last.name+(km206Last.mailed?' (Ödül postası)':''):'')+'. ':'';
 note.textContent=last+'Hızlı akın, daha önce kazandığın mahzeni dövüşmeden bitirir: 1 günlük hak düşer, zafer ödülünün aynısı verilir. Kayıt yazılamazsa iptal edilir.';
 enter.after(btn,note);btn.onclick=()=>{btn.disabled=true;km206Sweep(def);redraw();};}
{const ui1=km1101UI;km1101UI=function(){ui1();km206Add(KM1101_RES,'km1101Enter',km1101UI);};
 const ui2=km3167VaultUI;km3167VaultUI=function(){ui2();km206Add(KM3167_GEAR,'km3167Enter',km3167VaultUI);};}
"""
pairs = [
 ("const om=openModal;openModal=function(mode){if(mode==='resvault')return km1101UI();return om(mode)};}\n",
  "const om=openModal;openModal=function(mode){if(mode==='resvault')return km1101UI();return om(mode)};}\n" + JS),
 (".km204exp{opacity:.62}",
  ".km204exp{opacity:.62}.km206sweep{display:block;width:100%;min-height:44px;margin-top:8px;font-weight:800}.km206sweep:disabled{opacity:.55}"),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor', old[:90], s.count(old)); s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1; r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8')); print(hashlib.sha256(s.encode('utf-8')).hexdigest())
