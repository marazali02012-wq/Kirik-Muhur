# 10.1 Uçan Ayakkabı: açık ana görev hedefine ışınlanma (V11)

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Temel → aday | V10 `a7bdaafd…` → V11 `cf1ef934…` ([paket](../../releases/10.1-V11-Ucan-Ayakkabi/BIRLESTIRME.md)) |
| Karar | Kullanıcı "Devam" / "Listeye devam" dedi: önerilen değerler (`KM1010`). |
| Değişiklik | [Hash kilitli, geri dönüşlü yama](patch_flying_shoes.py). 32/32 JS sözdizimi temiz. |

## Önceki durum
Oyunda ışınlanma eşyası yoktu; tek yol ücretsiz otomatik yürüyüştü. Dükkan henüz uygulanmamış. Bu yüzden ayakkabının kaynağı mağaza olamaz.

## Kurallar (önerilen)
- **Kaynak:** gerçek günlük giriş ödülü (Etkinlik › Ödüller › Günlük giriş) artık +30 altın ve +3 tozun yanında **1 Uçan Ayakkabı** veriyor. Ödül kartında yazıyor. Aynı sıkı kayıt kullanılıyor; kayıt başarısız olursa ayakkabı, altın ve toz birlikte geri alınıyor. Yığın sınırı 99.
- **Kullanım:** görev panelindeki "UÇAN AYAKKABI ×n" düğmesi. Yalnız ana görev rotası açıkken görünüyor (yolculuk/av/dönüş). Mevcut hedefin (NPC, nokta veya av bölgesi) yanındaki yürünebilir bir noktaya ışınlıyor. Bölge farklıysa da çalışıyor, ama yalnız açık bölgeye. 1 adet otomatik harcanıyor; otomatik rota açık kalıyor.
- **Reddedilen durumlar (hiçbir şey harcanmaz, nedeni uyarıda yazar):** zindan/kule/arena koşusu, açık pencere veya duraklatma, ölüm, beceri animasyonu, giriş eğitimi veya kapılı rota, hedef yok, kilitli bölge, hedefe 150 px'ten yakın, ayakkabı yok ("Günlük giriş ödülünden alınır").
- **Kayıt:** sıkı kayıt. Başarısız olursa ayakkabı, bölge ve konum geri alınıyor.
- Ücretsiz yürüme rotası değişmedi; ayakkabı zorunlu değil.

## TEST
[test_flying_shoes.py](test_flying_shoes.py), Chromium, dokunmatik 360×800 ve 393×852, sentetik profil (Sv40). Gerçek dokunuş: GÖREVE BAŞLA, Etkinlik › Ödüller › Al, görev panelindeki düğme.

| Kontrol | 360 | 393 |
|---|---|---|
| Görev başlamadan düğme gizli | geçti | geçti |
| Rota açık: ×0, pasif; dokunuş kaynak ipucu veriyor, konum değişmiyor | geçti | geçti |
| Giriş ödülü kartı "1 Uçan Ayakkabı" yazıyor | geçti | geçti |
| RED: ödülde kayıt reddi → ayakkabı, altın, alındı işareti yok | geçti | geçti |
| Ödül tam 1 ayakkabı (+30 altın) | geçti | geçti |
| Duraklatılmışken red, ayakkabı korunuyor | geçti | geçti |
| Başka bölgede düğme etkin ×1 | geçti | geçti |
| RED: kullanımda kayıt reddi → ayakkabı, bölge, konum geri | geçti | geçti |
| Işınlanma: hedef bölgesine, hedefe <230 px, 1 harcandı; görev aşaması aynı, otomatik rota açık; iniş noktası yürünebilir | geçti | geçti |
| Yeniden açılış: bölge ve sayı kalıcı (iade veya çift harcama yok) | geçti | geçti |
| Hedefin yanında red; ölüyken red; kilitli Sis Vadisi hedefinde red | geçti | geçti |
| XP Zindanı içinde düğme gizli, red, anlık görüntüde 3 adet korunuyor | geçti | geçti |
| Temizleyici 500→99, −3/"5"/2,5/null→0; `restore()` temizleyiciyi kullanıyor | geçti | geçti |
| Düğme görev paneli içinde; sayfa hatası 0 | geçti | geçti |
| Toplam | **21/21** | **21/21** |

Son yapı her iki genişlikte de geçti. Önceki ara yapı (aynı mantık, düğme renk kuralı öncesi) 4 ardışık koşuda 21/21 verdi.

Regresyon V11'de:
- Çevrim dışı eğitim 20/20 (360 ve 393).
- XP zindanı 19/19 (360 ve 393).
- Arşiv VM 50/50 ([TAP](legacy-vm-v11.tap)).
- Renk kuralı öncesi ara yapıda (aynı JS): kule/Peri 19/19, yoldaş/kanat 31/31, malzeme 35/35.

### KÖK NEDEN notları (test düzeneği, oyun hatası değil)
- Sv40'taki kahraman köy avını yaklaşık 1 saniyede bitiriyor, aşama "hazır"a dönüyor ve düğme doğru biçimde gizleniyor. Test, rotayı açık tutmak için otomatik savaşı kapatıp kahramanı Ruh Ormanı'na koyuyor. V10'da da aynı hız ölçüldü.
- Playwright, `aria-disabled` düğmeye dokunmayı reddediyor. Gerçek parmak dokunuşu geçiyor ve neden uyarısını gösteriyor. Pasif dokunuşlar `force` ile yapıldı.
- Elle bozulan kayıt 4 koşunun 1'inde yüklenmedi: oyunun IndexedDB yedeği eş zamansız. Kontrol, `restore()` içindeki aynı temizleyicinin doğrudan testine çevrildi. Kalıcılık yeniden açılış kontrolüyle doğrulandı.

### Bulunan ve düzeltilen gerçek sorunlar
- Ödül alınıp pencere kapandıktan sonra düğme en geç 0,7 sn sonra etkinleşiyordu. Artık ödül alındığında ve pencere kapandığında hemen güncelleniyor.
- **/GÖRSEL-DENETİM:** görev panelinin genel `#questPanel button` kuralı (`!important`) düğmenin arka planını eziyordu; koyu zeminde koyu yazı okunmuyordu. Düğme panelin kendi yarı saydam dilini kullanıyor. Kullanılabilirken altın çerçeve ve altın yazı var, pasifken sade. [Açık/kapalı](gorsel/dugme-acik-kapali-393.jpg).

## Görseller
- Işınlanma öncesi (Ruh Ormanı): [360](gorsel/once-forest-360.jpg) · [393](gorsel/once-forest-393.jpg)
- Işınlanma sonrası (Fener Köyü, Bilge'nin yanı): [360](gorsel/isinlandi-360.jpg) · [393](gorsel/isinlandi-393.jpg)
- Giriş ödülü kartı: [360](gorsel/kaynak-giris-odulu-360.jpg) · [393](gorsel/kaynak-giris-odulu-393.jpg)

## Sınırlar
- Dükkan (14.x/12.x) gelince ikinci kaynak olarak eklenebilir. Referanstaki VIP/ücret şartı alınmadı.
- Yan görev ve günlük sefer hedeflerine ışınlanma yok; yalnız ana görev.
- **Fiziksel Android yapılmadı.**
