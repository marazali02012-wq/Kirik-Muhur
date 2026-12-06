"""V28: XP eğrisi, günlük seviye tavanı, XP Zindanı koşu tavanı ve Sınav Mührü fiyat tavanı. V27 (b7334fc1…) üzerine.
Kaynak: v28_egri.json (calib.py; DÜZENLİ oyuncu Sv500 P50 191 gün, RAPOR.md).
 - İhtiyaç: KM28.need[Sv] (95·Sv yerine). 200 sonrası kademeli ağırlaşır. Peri (km3165Need) değişmez.
 - Günlük tavan: KM28.cap[gün-1] (eski 10+10·gün yerine). Seviye düşmez; tavanın üstündeki eski oyuncu tavan yetişene kadar bekler.
 - XP Zindanı: koşu tavanı = km3132DiffPrize (zafer ödülü), öldürme başına tavan/40. Ölçülmüş koşular 49–93 öldürme.
 - Sınav Mührü: k·min(40·Sv, 6000) (k = 1, 2). Sv≤150'de fiyat aynı.
 - Eski kayıt: seviye korunur. XP ve banka bir kez yeni_ihtiyaç/eski_ihtiyaç oranıyla ölçeklenir (cap106.v = 28 işareti).
Kayıt anahtarı değişmez.
usage: patch_v28_xp.py <v27.html> <v28.html>   (ters: --revert <v28.html> <v27.html>)"""
import hashlib, json, os, sys
BASE = 'b7334fc14b631169209ba58073f4856a8c9837ba638be634384e160fba914741'
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, 'v28_egri.json')))
NEED = E['need']; CAP = [E['cap'][str(d)] for d in range(1, 400)]
assert len(NEED) == 501 and NEED[1] == 95 and NEED[500] == 0 and all(NEED[i] < NEED[i + 1] for i in range(1, 499))
assert all(CAP[i] <= CAP[i + 1] for i in range(398)) and CAP[-1] == 500 and E['kill_div'] == 40

def data():
    return ("// V28 (28): XP eğrisi (need), günlük seviye tavanı (cap, gün 1…), zindan koşu tavanı/öldürme, mühür fiyat tavanı. Kaynak qa/V28-XP-Ekonomi/v28_egri.json.\n"
            "const KM28=Object.freeze({v:28,kill:%d,sealTop:6000,need:Object.freeze(%s),cap:Object.freeze(%s)});\n"
            "const KM28_CUM=(()=>{const c=[0,0];for(let l=1;l<500;l++)c[l+1]=c[l]+KM28.need[l];return Object.freeze(c);})();\n"
            "function km28Need(lv){lv=Math.floor(Number(lv)||1);return lv<1?KM28.need[1]:lv>=500?0:KM28.need[lv];}\n"
            "function km28Scale(x,lv){lv=Math.max(1,Math.min(500,Math.floor(Number(lv)||1)));x=Math.max(0,Math.floor(Number(x)||0));return lv>=500?0:Math.floor(x*km28Need(lv)/(95*lv));}\n"
            "function km28OldXp(o){return o&&o.cap106&&o.cap106.v===28?Math.max(0,Math.floor(Number(o.xp)||0)):km28Scale(o?.xp,o?.level);}\n"
            "function km28DayFor(lv){const i=KM28.cap.findIndex(c=>c>=lv);return i<0?KM28.cap.length:i+1;}\n"
            ) % (E['kill_div'], json.dumps(NEED, separators=(',', ':')), json.dumps(CAP, separators=(',', ':')))

def edits():
    return [
 # veri: KM1106'dan önce
 ("const KM1106=Object.freeze({", data() + "const KM1106=Object.freeze({"),
 # günlük tavan tablosu
 ("function km1106CapAt(born,today){return Math.min(KM3132_CAP,KM1106.base+KM1106.step*Math.max(1,today-born+1));}",
  "function km1106CapAt(born,today){const d=Math.max(1,today-born+1);return Math.min(KM3132_CAP,d<=KM28.cap.length?KM28.cap[d-1]:KM3132_CAP);}"),
 ("function km1106BankMax(lv){let s=0;for(let l=lv;l<lv+KM1106.bankLv;l++)s+=95*l;return s;}",
  "function km1106BankMax(lv){let s=0;for(let l=lv;l<lv+KM1106.bankLv&&l<500;l++)s+=km28Need(l);return s;}"),
 # kökeni olmayan kayıtta doğum günü yeni tavandan; eski banka bir kez ölçeklenir; v işareti
 ("today-Math.max(0,Math.ceil((lv-KM1106.first)/KM1106.step));", "today-(km28DayFor(lv)-1);"),
 ("const bank=Number.isSafeInteger(r.bank)&&r.bank>0?Math.min(r.bank,km1106BankMax(lv)):0;return {born,bank};}",
  "const bank=Number.isSafeInteger(r.bank)&&r.bank>0?Math.min(r.v===KM28.v?r.bank:km28Scale(r.bank,lv),km1106BankMax(lv)):0;return {born,bank,v:KM28.v};}"),
 ("function km1106Room(w,c){let L=w.level,x=w.xp,r=0;if(L<c.cap){r+=95*L-x;for(let l=L+1;l<c.cap;l++)r+=95*l;x=0;L=c.cap;}r+=Math.max(0,95*L-1-x);",
  "function km1106Room(w,c){let L=w.level,x=w.xp,r=0;if(L<c.cap){r+=KM28_CUM[c.cap]-KM28_CUM[L]-x;x=0;L=c.cap;}r+=Math.max(0,km28Need(L)-1-x);"),
 (" while(w.level<KM3132_CAP&&w.level<c.cap&&w.xp>=w.level*95){w.xp-=w.level*95;w.level++;}\n if(w.level===KM3132_CAP)w.xp=0;else if(w.xp>=w.level*95){c.bank=Math.min(w.xp-(w.level*95-1),km1106BankMax(w.level));w.xp=w.level*95-1;}\n w.cap106={born:c.born,bank:c.bank};",
  " while(w.level<KM3132_CAP&&w.level<c.cap&&w.xp>=km28Need(w.level)){w.xp-=km28Need(w.level);w.level++;}\n if(w.level===KM3132_CAP)w.xp=0;else if(w.xp>=km28Need(w.level)){c.bank=Math.min(w.xp-(km28Need(w.level)-1),km1106BankMax(w.level));w.xp=km28Need(w.level)-1;}\n w.cap106={born:c.born,bank:c.bank,v:KM28.v};"),
 ("const room=Math.max(0,95*(KM3132_CAP-w.level)*(KM3132_CAP+w.level-1)/2-w.xp);",
  "const room=Math.max(0,KM28_CUM[KM3132_CAP]-KM28_CUM[w.level]-w.xp);"),
 # XP Zindanı: koşu tavanı = zafer ödülü; öldürme başına tavan/40
 ("function km1106PerKill(def,lv,i){const dm=KM3132_DIFF[i]||KM3132_DIFF[0];return Math.max(1,Math.floor(km1106Tier(lv,i)*95*8*Math.round(dm.xp*100)/9000));}",
  "function km1106PerKill(def,lv,i){return Math.max(1,Math.floor(km3132DiffPrize(def,lv,i)/KM28.kill));}"),
 ("function km1106RunPrize(run,di){return run.def.kind==='xpdungeon'?km1106Kills(run)*km1106PerKill(run.def,run.startLevel,di):km3132DiffPrize(run.def,run.startLevel,di);}",
  "function km1106RunPrize(run,di){const cap=km3132DiffPrize(run.def,run.startLevel,di);return run.def.kind==='xpdungeon'?Math.min(cap,km1106Kills(run)*km1106PerKill(run.def,run.startLevel,di)):cap;}"),
 ("<dt>Öldürme başına</dt><dd>${km1106PerKill(def,state.level,di)} XP · ",
  "<dt>Öldürme başına</dt><dd>${km1106PerKill(def,state.level,di)} XP · koşu tavanı ${km3132DiffPrize(def,state.level,di)} XP (${KM28.kill} öldürme) · "),
 # görsel denetim: "her gün +10" artık doğru değil (tavan tablosu) → yarının gerçek sınırı
 ("+(c.bank?' · '+c.bank+' XP birikti':'')+' · her gün +10';",
  "+(c.bank?' · '+c.bank+' XP birikti':'')+(c.cap<KM3132_CAP?' · yarın Sv '+km1106CapAt(c.born,km3101Day(Date.now())+1):'');"),
 # Sınav Mührü: k·min(40·Sv, 6000)
 ("return j.buy<KM1106.buy?Math.max(1,w.level)*KM1106.mul[j.buy]:0;}",
  "return j.buy<KM1106.buy?Math.min(Math.max(1,w.level)*KM1106.mul[0],KM28.sealTop)*KM1106.mul[j.buy]/KM1106.mul[0]:0;}"),
 # eski kayıt: seviye korunur, XP bir kez ölçeklenir
 ("state.xp=state.level>=KM3132_CAP?0:Math.min(old.xp||0,state.level*95-1);",
  "state.xp=state.level>=KM3132_CAP?0:Math.min(km28OldXp(old),km28Need(state.level)-1);"),
 # ekranlar
 ("state.xp/(state.level*95)*100))+'%';", "state.xp/Math.max(1,km28Need(state.level))*100))+'%';"),
 ("Math.round(state.xp/(state.level*95)*100))}%\"></span></div><p class=\"small\">Deneyim: ${state.xp}/${state.level*95} •",
  "Math.round(state.xp/Math.max(1,km28Need(state.level))*100))}%\"></span></div><p class=\"small\">Deneyim: ${state.xp}/${km28Need(state.level)} •"),
 ("need=a.lv?km3165Need(a.lv)||1:state.level*95,", "need=a.lv?km3165Need(a.lv)||1:Math.max(1,km28Need(state.level)),"),
 ("need=a.lv?km3165Need(a.lv):state.level*95;", "need=a.lv?km3165Need(a.lv):Math.max(1,km28Need(state.level));"),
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
    assert 'level*95' not in s.replace('lv*95', ''), 'kalan level*95'
    out = s.encode('utf-8'); open(sys.argv[2], 'wb').write(out); print('V28', sha(out), len(out))
