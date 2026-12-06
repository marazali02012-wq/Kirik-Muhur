"""V29c: Boss Zindanları menüsü — Kung Fu Saga ARAYÜZ DİLİNE göre görsel düzen (yalnız CSS). V29b (921954bc…) üzerine.
Referanstan alınan kurallar (qa/V29-Gorsel-Icerik/GORSEL_ICERIK.md):
  açık parşömen panel + köşelerde soluk mürekkep-bulut lekesi · koyu ahşap başlık bandı · turuncu-kırmızı yuvarlak eylem
  düğmesi · altın kenarlı açık kart · seçili sekme altın · kilitli içerik soluk gri parşömen.
Bölge kartları: her bölgeye özgün eskizdeki sahne kimliğinden (eskiz_kfs/) sol renk şeridi ve hafif zemin tonu.
Renkler oyunun var olan --km-ui-* değişkenleridir; bölge tonları palet_kfs.json'dan. Hiçbir referans görseli, adı ya da yazısı
oyuna girmez. JS, kayıt anahtarı ve kayıt biçimi değişmez. usage: patch_v29c_kfs_ui.py <v29b.html> <v29c.html> (ters: --revert)"""
import hashlib, sys
BASE = '921954bc61fa'  # önek; tam karma aşağıda dosyadan doğrulanır
BASE_FULL = None
CSS = r"""<style id="km29cKfsUi">
/* V29c: KFS arayüz dili — yalnız boss zindanları menüsü (sekmeli) */
/* özgüllük (3,3,0): #modal:not()x3 #modalBody (2,3,0) çerçeve kuralını yalnız bu menüde geçer */
#app #modal.km3106open #modalBody.km3106body:has(.km27tabs){background:radial-gradient(120px 70px at 0 0,#7f6a5a33,transparent 70%),radial-gradient(140px 80px at 100% 100%,#7f6a5a2e,transparent 70%),linear-gradient(180deg,#efe5d1,#e1d2c3 55%,#d7cbbf)!important;color:var(--km-ui-ink)!important;box-shadow:inset 0 0 0 2px #8a653a,inset 0 0 0 5px #efe5d1,inset 0 0 0 6px #bd945599!important}
#modalBody.km3106body:has(.km27tabs) .km3106head{margin:-8px -10px 8px!important;padding:8px 10px!important;border-radius:0!important}
#modalBody.km3106body:has(.km27tabs) .km3106head h1{color:var(--km-ui-ivory)!important;text-shadow:0 1px 0 #1d140d,0 0 6px #d6a24e66}
#modalBody.km3106body:has(.km27tabs) .km3106head button{background:var(--km-ui-action)!important;border:1px solid #e0c788!important;color:var(--km-ui-ivory)!important;border-radius:50%!important}
#modalBody.km3106body:has(.km27tabs) .km27tab{background:linear-gradient(180deg,#e5d8c8,#c7b7a6)!important;color:var(--km-ui-ink)!important;border:1px solid #aca298!important;box-shadow:inset 0 1px #fff8}
#modalBody.km3106body:has(.km27tabs) .km27tab.on{background:var(--km-ui-selected)!important;outline:0!important;border-color:#8a653a!important;box-shadow:0 0 0 2px #d6a24e88,inset 0 1px #fff9}
#modalBody.km3106body:has(.km27tabs) p{color:var(--km-ui-ink)!important}
#modalBody.km3106body:has(.km27tabs) .km27wallet,#modalBody.km3106body:has(.km27tabs) .km27stat{color:var(--km-ui-ink)!important}
#modalBody.km3106body:has(.km27tabs) .km3106note,#modalBody.km3106body:has(.km27tabs) .km27log{color:var(--km-ui-muted)!important}
#modalBody.km3106body:has(.km27tabs) h3{color:#6a3e22!important;border-bottom:1px solid #bd945577;padding-bottom:3px}
#modalBody.km3106body:has(.km27tabs) .km27card{--km29c-reg:#bd9455;--km29c-bg:#efe5d1;background:linear-gradient(100deg,var(--km29c-bg),#efe5d1 62%)!important;border:1px solid #bd9455!important;border-left:6px solid var(--km29c-reg)!important;box-shadow:0 2px 0 #aca29855,inset 0 1px #fff9!important;color:var(--km-ui-ink)!important}
#modalBody.km3106body:has(.km27tabs) .km27card b{color:#3e3024!important}
#modalBody.km3106body:has(.km27tabs) .km27card small{color:var(--km-ui-muted)!important;opacity:1!important}
#modalBody.km3106body:has(.km27tabs) .km27card button{background:var(--km-ui-action)!important;color:var(--km-ui-ivory)!important;border:1px solid #e0c788!important;border-radius:22px!important;font-weight:800!important;box-shadow:0 2px 0 #4a1f15,inset 0 1px #ffd9a855!important;text-shadow:0 1px 0 #3a160f}
#modalBody.km3106body:has(.km27tabs) .km27card button:disabled{background:linear-gradient(180deg,#b2aaa0,#8c857b)!important;color:#efe5d1!important;border-color:#aca298!important;box-shadow:none!important;text-shadow:none}
#modalBody.km3106body:has(.km27tabs) .km27card.lock{opacity:1!important;filter:grayscale(.75) brightness(.97)}
#modalBody.km3106body:has(.km27tabs) .km27leave{background:var(--km-ui-secondary)!important;color:var(--km-ui-ivory)!important;border-radius:22px!important}
#modalBody.km3106body:has(.km27tabs) .km27card[data-km27region="1"]{--km29c-reg:#5f7a3a;--km29c-bg:#d9dcb8}
#modalBody.km3106body:has(.km27tabs) .km27card[data-km27region="2"]{--km29c-reg:#4f6070;--km29c-bg:#dfe4d0}
#modalBody.km3106body:has(.km27tabs) .km27card[data-km27region="3"]{--km29c-reg:#c2602a;--km29c-bg:#e8cdb4}
#modalBody.km3106body:has(.km27tabs) .km27card[data-km27region="4"]{--km29c-reg:#4f8db0;--km29c-bg:#d3e2ea}
#modalBody.km3106body:has(.km27tabs) .km27card[data-km27region="5"]{--km29c-reg:#8a9aa0;--km29c-bg:#e0e3df}
#modalBody.km3106body:has(.km27tabs) .km27card[data-km27region="6"]{--km29c-reg:#692d1e;--km29c-bg:#e3c9a8}
#modalBody.km3106body:has(.km27tabs) .km27card[data-km27region="7"]{--km29c-reg:#3fb0b6;--km29c-bg:#ecd6e2}
</style>
"""
def edits():
    return [("</head>", CSS + "</head>")]
def sha(b): return hashlib.sha256(b).hexdigest()
if __name__ == '__main__':
    if sys.argv[1] == '--revert':
        s = open(sys.argv[2], encoding='utf-8').read()
        for a, b in reversed(edits()):
            assert s.count(b) == 1, b[:80]; s = s.replace(b, a)
        out = s.encode('utf-8'); assert sha(out).startswith(BASE), 'revert mismatch'
        open(sys.argv[3], 'wb').write(out); print('reverted', sha(out)); sys.exit()
    raw = open(sys.argv[1], 'rb').read(); assert sha(raw).startswith(BASE), 'base mismatch ' + sha(raw)
    s = raw.decode('utf-8')
    for a, b in edits():
        assert s.count(a) == 1, ('anchor', a[:80], s.count(a)); s = s.replace(a, b)
    out = s.encode('utf-8'); open(sys.argv[2], 'wb').write(out); print('V29c', sha(out), len(out))
