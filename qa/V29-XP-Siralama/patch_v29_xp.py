"""V29: tavansız XP. V27 (b7334fc1…) üzerine; V28 tavanları İPTAL (qa/V28-XP-Ekonomi/IPTAL.md).
 - Günlük seviye sınırı yok (km1106CapAt = 500). Eski bankadaki XP sonraki kazanımda/açılışta seviyeye işlenir (kayıp yok).
 - Normal av günlük XP bütçesi yok (öldürme başı XP değişmedi; ölçülen 17–22).
 - XP Zindanı öldürme başı: floor(Lt·95·8·round(zXP·100) / (1000·K_z)), K = [63,76,69,49] (ölçülen tipik zafer öldürmesi).
   Koşu tavanı YOK; giriş hakları ve süreler değişmez. Sunucu: km_private.xpd_per_kill (migration 0005) birebir.
 - Seviye ihtiyacı: v29_egri.json (ilk 200 akıcı, sonrası giderek ağır). Peri (km3165Need) değişmez.
 - Eski kayıt: seviye korunur; XP ve banka bir kez yeni/eski ihtiyaç oranıyla ölçeklenir (cap106.v = 29 işareti).
 - Sıralama oyuna AKTARILMAZ (3A–3E aşama kilidi). Kayıt anahtarı değişmez.
usage: patch_v29_xp.py <v27.html> <v29.html>   (ters: --revert <v29.html> <v27.html>)"""
import hashlib, json, os, sys
BASE = 'b7334fc14b631169209ba58073f4856a8c9837ba638be634384e160fba914741'
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, 'v29_egri.json')))
NEED = E['need']; KREF = E['kref']
assert len(NEED) == 501 and NEED[1] == 95 and NEED[500] == 0 and all(NEED[i] < NEED[i + 1] for i in range(1, 499))
assert all(NEED[i] >= 95 * i for i in range(1, 500)) and KREF == [63, 76, 69, 49]

def data():
    return ("// V29 (29): tavansız XP. need = v29_egri.json, kref = XP Zindanı tipik zafer öldürmesi (Normal/Zor/Kâbus/Cehennem).\n"
            "const KM29=Object.freeze({v:29,kref:Object.freeze(%s),need:Object.freeze(%s)});\n"
            "const KM29_CUM=(()=>{const c=[0,0];for(let l=1;l<500;l++)c[l+1]=c[l]+KM29.need[l];return Object.freeze(c);})();\n"
            "function km29Need(lv){lv=Math.floor(Number(lv)||1);return lv<1?KM29.need[1]:lv>=500?0:KM29.need[lv];}\n"
            "function km29Scale(x,lv){lv=Math.max(1,Math.min(500,Math.floor(Number(lv)||1)));x=Math.max(0,Math.floor(Number(x)||0));return lv>=500?0:Math.floor(x*km29Need(lv)/(95*lv));}\n"
            "function km29OldXp(o){return o&&o.cap106&&o.cap106.v===29?Math.max(0,Math.floor(Number(o.xp)||0)):km29Scale(o?.xp,o?.level);}\n"
            ) % (json.dumps(KREF), json.dumps(NEED, separators=(',', ':')))

def edits():
    return [
 ("const KM1106=Object.freeze({", data() + "const KM1106=Object.freeze({"),
 # günlük seviye sınırı yok
 ("function km1106CapAt(born,today){return Math.min(KM3132_CAP,KM1106.base+KM1106.step*Math.max(1,today-born+1));}",
  "function km1106CapAt(born,today){return KM3132_CAP;}"),
 ("function km1106BankMax(lv){let s=0;for(let l=lv;l<lv+KM1106.bankLv;l++)s+=95*l;return s;}",
  "function km1106BankMax(lv){let s=0;for(let l=lv;l<lv+KM1106.bankLv&&l<500;l++)s+=km29Need(l);return s;}"),
 ("const bank=Number.isSafeInteger(r.bank)&&r.bank>0?Math.min(r.bank,km1106BankMax(lv)):0;return {born,bank};}",
  "const bank=Number.isSafeInteger(r.bank)&&r.bank>0?Math.min(r.v===KM29.v?r.bank:km29Scale(r.bank,lv),km1106BankMax(lv)):0;return {born,bank,v:KM29.v};}"),
 ("function km1106Room(w,c){let L=w.level,x=w.xp,r=0;if(L<c.cap){r+=95*L-x;for(let l=L+1;l<c.cap;l++)r+=95*l;x=0;L=c.cap;}r+=Math.max(0,95*L-1-x);",
  "function km1106Room(w,c){let L=w.level,x=w.xp,r=0;if(L<c.cap){r+=KM29_CUM[c.cap]-KM29_CUM[L]-x;x=0;L=c.cap;}r+=Math.max(0,km29Need(L)-1-x);"),
 (" while(w.level<KM3132_CAP&&w.level<c.cap&&w.xp>=w.level*95){w.xp-=w.level*95;w.level++;}\n if(w.level===KM3132_CAP)w.xp=0;else if(w.xp>=w.level*95){c.bank=Math.min(w.xp-(w.level*95-1),km1106BankMax(w.level));w.xp=w.level*95-1;}\n w.cap106={born:c.born,bank:c.bank};",
  " while(w.level<KM3132_CAP&&w.level<c.cap&&w.xp>=km29Need(w.level)){w.xp-=km29Need(w.level);w.level++;}\n if(w.level===KM3132_CAP)w.xp=0;else if(w.xp>=km29Need(w.level)){c.bank=Math.min(w.xp-(km29Need(w.level)-1),km1106BankMax(w.level));w.xp=km29Need(w.level)-1;}\n w.cap106={born:c.born,bank:c.bank,v:KM29.v};"),
 ("const room=Math.max(0,95*(KM3132_CAP-w.level)*(KM3132_CAP+w.level-1)/2-w.xp);",
  "const room=Math.max(0,KM29_CUM[KM3132_CAP]-KM29_CUM[w.level]-w.xp);"),
 # normal av günlük bütçesi yok (sayaç istatistik olarak kalır)
 (" const budget=same?km3131Int(r.budget,KM3132_CAP*95):Math.max(95,Math.floor(Math.min(KM3132_CAP,Math.max(1,w.level||1))*95*.75));",
  " const budget=Number.MAX_SAFE_INTEGER;"),
 ("<dt>Normal av XP</dt><dd>${d.used}/${d.budget} bugün</dd><dt>Günlük seviye sınırı</dt><dd>${(()=>{const c=km1106Cap(state);return 'Sv '+c.cap+(c.bank?' · '+c.bank+' XP birikti':'')+' · her gün +10';})()}</dd>",
  "<dt>Normal av XP</dt><dd>${d.used} bugün · günlük sınır yok</dd><dt>Seviye sınırı</dt><dd>Günlük sınır yok · en yüksek Sv ${KM3132_CAP}</dd>"),
 ("<p>Normal av XP: ${d.used}/${d.budget} · 00.00 yenilenir</p><button id=\"km3132GateArena\"",
  "<p>Normal av XP bugün: ${d.used} · günlük sınır yok</p><button id=\"km3132GateArena\""),
 ("<h2>Karakter gelişimi</h2><p>Normal av XP: ${d.used}/${d.budget} · 00.00 yenilenir</p>",
  "<h2>Karakter gelişimi</h2><p>Normal av XP bugün: ${d.used} · günlük sınır yok</p>"),
 ("let txt='Normal av XP: '+l.used+'/'+l.budget+' · Yan görev: '+count;",
  "let txt='Normal av XP bugün: '+l.used+' · Yan görev: '+count;"),
 # canlı yenileyici (her saniye) aynı satırı yeniden yazıyordu — test 2.3 yakaladı
 ("if(dd[4])dd[4].textContent=d.used+'/'+d.budget+' bugün';",
  "if(dd[4])dd[4].textContent=d.used+' bugün · günlük sınır yok';"),
 # XP Zindanı: öldürme başı K_z ile; koşu tavanı yok
 ("function km1106PerKill(def,lv,i){const dm=KM3132_DIFF[i]||KM3132_DIFF[0];return Math.max(1,Math.floor(km1106Tier(lv,i)*95*8*Math.round(dm.xp*100)/9000));}",
  "function km1106PerKill(def,lv,i){const k=KM3132_DIFF[i]?i:0,dm=KM3132_DIFF[k];return Math.max(1,Math.floor(km1106Tier(lv,k)*95*8*Math.round(dm.xp*100)/(1000*KM29.kref[k])));}"),
 ("<dt>Öldürme başına</dt><dd>${km1106PerKill(def,state.level,di)} XP · ",
  "<dt>Öldürme başına</dt><dd>${km1106PerKill(def,state.level,di)} XP · koşu tavanı yok · "),
 # eski kayıt: seviye korunur, XP bir kez ölçeklenir
 ("state.xp=state.level>=KM3132_CAP?0:Math.min(old.xp||0,state.level*95-1);",
  "state.xp=state.level>=KM3132_CAP?0:Math.min(km29OldXp(old),km29Need(state.level)-1);"),
 # ekranlar
 ("state.xp/(state.level*95)*100))+'%';", "state.xp/Math.max(1,km29Need(state.level))*100))+'%';"),
 ("Math.round(state.xp/(state.level*95)*100))}%\"></span></div><p class=\"small\">Deneyim: ${state.xp}/${state.level*95} •",
  "Math.round(state.xp/Math.max(1,km29Need(state.level))*100))}%\"></span></div><p class=\"small\">Deneyim: ${state.xp}/${km29Need(state.level)} •"),
 ("need=a.lv?km3165Need(a.lv)||1:state.level*95,", "need=a.lv?km3165Need(a.lv)||1:Math.max(1,km29Need(state.level)),"),
 ("need=a.lv?km3165Need(a.lv):state.level*95;", "need=a.lv?km3165Need(a.lv):Math.max(1,km29Need(state.level));"),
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
    assert "'/'+d.budget" not in s and "'/'+l.budget" not in s and '}/${d.budget}' not in s, 'kalan bütçe gösterimi'
    out = s.encode('utf-8'); open(sys.argv[2], 'wb').write(out); print('V29', sha(out), len(out))
