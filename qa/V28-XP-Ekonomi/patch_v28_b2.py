# DURUM: TASLAK, TEST EDİLMEDİ. V28 tabanına (e97d9aa7…) yazıldı; V28 iptal edildiği için V29 tabanına taşınacak.
"""V28b: B2 Gelişim Zindanı gerçek malzemeleri (V28 komutu madde 5). V28 (e97d9aa7…) üzerine.
Sunucu migration 0004 km_boss_catalog.b2_extras ile aynı aile havuzu: her B2 boss iki tür verebilir, her tür için bir zar
(%35, KM27_LOOT['2'].ex); başarılı zar = 1 adet gerçek malzeme (sunucu grant_item 'mat.<tür>' ile aynı).
V27'de bu zarlar ruh tozu ekliyordu (1+⌊Sv/50⌋); V28b'de ruh tozu yerine türlü malzeme verir (zar sayısı/olasılık değişmez).
Kullanım (her adet bir yükseltme adımının ruh tozunu öder, altın aynen ödenir; malzeme varsa önce o kullanılır):
  Geliştirme Taşı → ekipman yükseltme · Kanat Özü → kanat yükseltme · Tilki/Geyik Evrim Özü → Ruh Tilkisi/binek yükseltme ·
  Mücevher → taş çantasına 1. seviye mücevher (saldırı/savunma/can rastgele).
Kayıt: isteğe bağlı yeni alan mat28. Kayıt anahtarı değişmez. usage: patch_v28_b2.py <v28.html> <v28b.html> (ters: --revert)"""
import hashlib, sys
BASE = 'e97d9aa78419c4fd171ec354a8ced3ca1006dcf0d7799812e4b132057f608d39'
F = r"""// V28b: B2 gelişim malzemeleri (sunucu km_boss_catalog.b2_extras ile aynı havuz). Her başarılı zar 1 adet gerçek malzeme.
const KM28_B2X=Object.freeze({'KM-B020':['upgrade_stone','pet_evo'],'KM-B035':['upgrade_stone','gem'],'KM-B050':['upgrade_stone','wing_essence'],'KM-B065':['upgrade_stone','mount_evo'],'KM-B080':['gem','pet_evo'],'KM-B100':['upgrade_stone','wing_essence'],'KM-B125':['gem','mount_evo'],'KM-B150':['wing_essence','pet_evo']});
const KM28_MAT=Object.freeze({upgrade_stone:'Geliştirme Taşı',wing_essence:'Kanat Özü',pet_evo:'Tilki Evrim Özü',mount_evo:'Geyik Evrim Özü',gem:'Mücevher'});
function km28MatSan(r){const o={};for(const k of ['upgrade_stone','wing_essence','pet_evo','mount_evo']){const n=Number(r?.[k]);o[k]=Number.isSafeInteger(n)&&n>0?Math.min(n,9999):0;}return o;}
function km28MatGrant(w,mats,u=km27Rand){const m=km28MatSan(w.mat28),out=[];for(const k of mats||[]){if(k==='gem'){const g=km3133San(w.gem133),id=['atk','def','hp'][Math.min(2,Math.floor(u()*3))]+'1';g.bag[id]=Math.min(KM3133_COUNT,(g.bag[id]||0)+1);w.gem133={...(w.gem133||{}),bag:g.bag,slots:g.slots};out.push(id);}else if(kmHasOwn(m,k)){m[k]=Math.min(9999,m[k]+1);out.push(k);}}w.mat28=m;return out;}
function km28Has(k,w=state){return km28MatSan(w.mat28)[k]>0;}
function km28Take(w,k,n=1){const m=km28MatSan(w.mat28);if(m[k]<n)return false;m[k]-=n;w.mat28=m;return true;}
function km28Bag(w=state){const m=km28MatSan(w.mat28);return Object.keys(m).map(k=>KM28_MAT[k]+' '+m[k]).join(' · ');}
"""
def edits():
    return [
 ("function km27Log(w,def,r){", F + "function km27Log(w,def,r){"),
 ("if(def.bz==='2')for(let k=0;k<(KM27_EXTRA[def.fam]||0);k++)if(u()*100<L.ex)extra+=1+Math.floor(lv/50);\n return {gold:Math.floor(lv*L.gold),dust:L.mb+Math.floor(lv/50)*L.m50+extra,extra,slot,",
  "const mats=[];if(def.bz==='2'){const x=KM28_B2X[def.fam]||[];for(let k=0;k<x.length;k++)if(u()*100<L.ex)mats.push(x[k]);}extra=mats.length;\n return {gold:Math.floor(lv*L.gold),dust:L.mb+Math.floor(lv/50)*L.m50,extra,mats,slot,"),
 ("world.coins+=result.gold;world.materials+=result.dust;run.reward=result;if(run.def.bz)km27Log(world,run.def,result);",
  "world.coins+=result.gold;world.materials+=result.dust;if(result.mats&&result.mats.length)result.got=km28MatGrant(world,result.mats);run.reward=result;if(run.def.bz)km27Log(world,run.def,result);"),
 # kayıt
 ("bz27:src.classId?km27San(src.bz27):null,", "bz27:src.classId?km27San(src.bz27):null,mat28:src.classId?km28MatSan(src.mat28):null,"),
 ("state.cap106=null;state.bz27=null;", "state.cap106=null;state.bz27=null;state.mat28=null;"),
 ("state.bz27=km27San(old.bz27);", "state.bz27=km27San(old.bz27);state.mat28=km28MatSan(old.mat28);"),
 # kanat
 ("bag=wing?d.wings:d.costumes,coins=state.coins,", "bag=wing?d.wings:d.costumes,mat28=state.mat28,coins=state.coins,"),
 ("const p=km3134Price(id,bag[id]);const plan=km213WalletPlan(state,\"appearance\",p.gold,p.dust);if(!plan||!km213WalletApply(state,plan))return false;bag[id]++;}",
  "const p=km3134Price(id,bag[id]),ess=km28Has('wing_essence');const plan=km213WalletPlan(state,\"appearance\",p.gold,ess?0:p.dust);if(!plan||!km213WalletApply(state,plan))return false;if(ess)km28Take(state,'wing_essence');bag[id]++;}"),
 ("if(!save(false,null,true)){state.look134=old;state.coins=coins;state.materials=dust;", "if(!save(false,null,true)){state.look134=old;state.mat28=mat28;state.coins=coins;state.materials=dust;"),
 # Ruh Tilkisi / binek
 ("!!km213WalletPlan(state,\"companion\",c.gold,c.toz)}", "!!km213WalletPlan(state,\"companion\",c.gold,km28Has(kind==='pet'?'pet_evo':'mount_evo')?0:c.toz)}"),
 ("const plan=km213WalletPlan(state,'companion',c.gold,c.toz);if(!Number.isSafeInteger(l)||l<1||!plan){notify('Altın veya ruh tozu yetersiz');return false;}\n const before={level:state[key],coins:state.coins,materials:state.materials,hp:state.player.hp,mp:state.player.mp};if(!km213WalletApply(state,plan))return false;",
  "const mk=kind==='pet'?'pet_evo':'mount_evo',ess=km28Has(mk),plan=km213WalletPlan(state,'companion',c.gold,ess?0:c.toz);if(!Number.isSafeInteger(l)||l<1||!plan){notify('Altın veya ruh tozu yetersiz');return false;}\n const before={level:state[key],mat28:state.mat28,coins:state.coins,materials:state.materials,hp:state.player.hp,mp:state.player.mp};if(!km213WalletApply(state,plan))return false;if(ess)km28Take(state,mk);"),
 ("if(!save(false,null,true)){state[key]=before.level;state.coins=before.coins;", "if(!save(false,null,true)){state[key]=before.level;state.mat28=before.mat28;state.coins=before.coins;"),
 # ekipman yükseltme
 ("let count=0,gold=0,dust=0,wallet=null;", "let count=0,gold=0,dust=0,wallet=null,stones=0;const sAv=km28MatSan(state.mat28).upgrade_stone;"),
 ("const g=20*(l+count+1)*tier,t=l+count+1,next=km213WalletPlan(state,'forge',gold+g,dust+t);if(!next)break;gold+=g;dust+=t;wallet=next;count++;}return count?{id,k,l,count,gold,dust,wallet}:null;}",
  "const g=20*(l+count+1)*tier,s=stones<sAv?1:0,t=s?0:l+count+1,next=km213WalletPlan(state,'forge',gold+g,dust+t);if(!next)break;gold+=g;dust+=t;stones+=s;wallet=next;count++;}return count?{id,k,l,count,gold,dust,stones,wallet}:null;}"),
 ("const {k,l,count,wallet}=plan;const gold=state.coins,dust=state.materials,", "const {k,l,count,wallet,stones}=plan;const mat28=state.mat28,gold=state.coins,dust=state.materials,"),
 ("if(!km213WalletApply(state,wallet))return null;state.slotEn[k]=l+count;", "if(!km213WalletApply(state,wallet))return null;if(stones)km28Take(state,'upgrade_stone',stones);state.slotEn[k]=l+count;"),
 ("state.coins=gold;state.materials=dust;state.slotEn[k]=l;", "state.coins=gold;state.materials=dust;state.mat28=mat28;state.slotEn[k]=l;"),
 ("${batch.gold} altın · ${batch.dust} ruh tozu`", "${batch.gold} altın · ${batch.dust} ruh tozu${batch.stones?' · '+batch.stones+' Geliştirme Taşı':''}`"),
 # zafer ekranı: kazanılan malzemeler
 ("<small>Ruh tozu</small></div>${gear}</div>`;}", "<small>Ruh tozu</small></div>${(l.mats||[]).map(k=>`<div class=\"km3107loot\"><b>✦</b><span>1</span><small>${KM28_MAT[k]||k}</small></div>`).join('')}${gear}</div>`;}"),
 # B2 ekranı: malzeme çantası ve kural
 ("(VIP0–3: 2 · VIP4–5: 3 · VIP6–7: 4) · tüm bölgelerde ortak · Ekipman zindanıyla paylaşılmaz</p>`;",
  "(VIP0–3: 2 · VIP4–5: 3 · VIP6–7: 4) · tüm bölgelerde ortak · Ekipman zindanıyla paylaşılmaz</p><p class=\"km27stat\" id=\"km28Bag\">Çanta: ${km28Bag()}</p><p class=\"km3106note\">Ödül: ekipman şansı + boss türüne göre Geliştirme Taşı / Kanat Özü / Evrim Özü / Mücevher. Her adet bir yükseltme adımının ruh tozunu öder.</p>`;"),
]
def sha(b): return hashlib.sha256(b).hexdigest()
if __name__ == '__main__':
    if sys.argv[1] == '--revert':
        s = open(sys.argv[2], encoding='utf-8').read()
        for a, b in reversed(edits()):
            assert s.count(b) == 1, b[:80]; s = s.replace(b, a)
        out = s.encode('utf-8'); assert sha(out) == BASE, 'revert mismatch'
        open(sys.argv[3], 'wb').write(out); print('reverted', sha(out)); sys.exit()
    raw = open(sys.argv[1], 'rb').read(); assert sha(raw) == BASE, 'base mismatch ' + sha(raw)
    s = raw.decode('utf-8')
    for a, b in edits():
        assert s.count(a) == 1, ('anchor', a[:80], s.count(a)); s = s.replace(a, b)
    out = s.encode('utf-8'); open(sys.argv[2], 'wb').write(out); print('V28b', sha(out), len(out))
