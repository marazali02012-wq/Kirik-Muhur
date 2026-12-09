# V30a · XP Zindanı duraklatma sayacı (09.12.2026)

**Kök neden:** Normal XP Zindanı 150 saniyelik sürekli dalga kullanıyor. Oyun HUD'u öldürme sayısını doğru kaynaktan okuyor, ancak aktif duraklatma penceresi XP Arenası gibi eski `def.waves=3` tanımını toplam olarak yazıyor. 360×778 ve 412×890 gerçek Chromium oyununda 4. dalgada menü açılınca iki ekranda da “Dalga 4/3” görüldü.

**Yama:** Yalnız aktif XP Zindanı metni “Dalga 4 · 9 öldürme” gibi canlı sayıyı gösterir. XP Arenası dalga paydası, gerçek süre, ödüller, haklar, maç mantığı ve kayıt değişmedi. Tek bayt dizisi değişimi; ters değişim tabanla birebir.

- RED: aynı test iki genişlikte hatalı `4/3` etiketi nedeniyle başarısız (çıkış 1 ve 1).
- GREEN: aynı iki genişlikte doğru etiket, 1,1 sn duraklatmada sayaç/öldürmeler donuk, SAVAŞA DÖN ile süre tekrar akar, tek hak ve 0 sayfa hatası (çıkış 0 ve 0). Dört önce/sonra karesi gözle incelendi.
- Taban HTML SHA-256 `a0e23986ffbbaef865fb95532195668046a86688256bd9509dd62578d91b3350`. İzole aday `be1e11aa5e7aa1e3b893c7184a11d0b52927be2b3863994d1c49d185bbc1f5ec`. Yerel tek HTML ZIP CRC geçti, 54.379.559 bayt, SHA-256 `baaa798b837959d344c2d87f1ec066fa237dd534560b451116cfab909c1819bd`.
- [Yama](https://github.com/marazali02012-wq/Kirik-Muhur/blob/dac5740f7cd740d7b7a445a748a46022d3786325/qa/P0-V30a-XP-Pause/patch.py), [aday CI](https://github.com/marazali02012-wq/Kirik-Muhur/commit/f23f868915444c1453ba5e54017f5a1847c42759/checks). Aday tam ZIP'inin uzak doğrulaması ve aday üzerinde tam süre/ödül kontrolü CI'da bekliyor. Ana oyun, canlı servis, Play ve fiziksel Android değiştirilmedi/test edilmedi. Birleşik sürüm değildir.
