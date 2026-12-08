# C03 — Aynı oyun kaydında iki Chromium sekmesi: P0 ilk devir kanıtı

- Tam kaynak: V30a kostüm/kanat adayı `be1273fd149fda592af7226d986c5d5a2789e355`, HTML SHA256 `2a6d069ff92dd37f0beefa3e917b359fbc0036b240f57b54d4a3b373f5dabcb6`. Oyun kodu ve ZIP bu QA kaydında değişmedi.
- Aynı origin (yerel HTTP), aynı Chromium profili, iki gerçek sayfa. Birinci sayfada gerçek pelerin düğmesiyle IndexedDB yazımı başlatıldı. Native terminal callback test tarafından tutulurken ikinci sayfa açıldı. Beklerken ilk sayfa tek yazıcı, ikinci yazamaz. Henüz görünür harcama yok.
- Native başarıda ikinci sayfa 1900 altın/92 toz ve pelerin sahibini gördü. Native ret halinde 2000/100, pelerin alınmamış. Her iki durumda önbellek/IndexedDB/bellek eşit, ilk sayfa salt görüntüye döndü ve terk edilen sayfadan yeniden alım reddedildi. 360/412 × ret/onay = 4/4, JavaScript hatası yok.
- İlk abort testi `commit()` sonrasına mikro görevle iptal koyduğu için native abort yaratamadı; zaman aşımı/InvalidState sonucu [ham kayıtta](C03-SONUC.json). Test kancası aktif `put()` sırasında gerçek abort yapacak şekilde düzeltildi; oyun kodu değişmedi. Bu, tüm stres testleri ya da fiziksel Android kabulü değildir.
- [İki sayfa sonucunun gerçek görüntüsü](C03-IKI-SEKME.webp), [test](two_tab_probe.py). Açık: handoff'un kendi son snapshot yazısı reddedilince yeniden deneme, üç rakip sekme ve/veya ani süreç kapanması; diğer senkron ekonomi yolları.

## Devrin son kayıt yazısı iki kez reddedildi
360 ve 412 gerçek testlerinde birinci sekmenin yerel cüzdanı 1900/92 ve pelerin zaten alınmıştı. Devir sırasında iki gerçek native son snapshot yazımı iptal edildi; eski sekme sahip kalıp bekledi, ikinci yazamadı. Ret kaldırılınca sonraki doğal yeniden deneme ile yetki bir kez geçti; 1900/92 ve pelerin üç katmanda eşit, eski sekme tekrar yazamadı. [360](retry-360.json) · [412](retry-412.json) · [test kodu](handoff_retry_probe.py). Üç sekme ve ani süreç kapanması hâlâ açık. Kod, ZIP ve canlı değişmedi.
