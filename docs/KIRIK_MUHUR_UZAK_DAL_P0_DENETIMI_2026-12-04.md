# Kırık Mühür · uzak dal denetimi ve P0 çalışma sırası (04.12.2026)

Kullanıcı komutu: bozmadan geliştir, test et, GitHub’a gerçek gönderimi doğrula ve en son test ZIP’ini sakla. Yalnız `kirik-muhur-3-224-superpowers-qa` yazma dalı. `main`, canlı, Play Store ve diğer projeler korunur.

## 18 uzak dal
GitHub'un dal başları ve her başın özyineli dosya listesi okundu; hiçbir ağaç eksik dönmedi. Dosya sayısı depodaki ağaç girdileridir, doğrulanmış işlev sayısı değildir.

| Dal | Denetlenen SHA | Girdi | Karar |
|---|---|---:|---|
| `ccr-8065385b-gkmyx1` | `44decbb3d7761bfc812eecff87e907bcabff68f9` | 219 | Forge Studio kodu içeriyor; Kırık Mühür’e taşınmaz |
| `claude/claude-onarim-komutu-3dd6oy` | `e6c0fd735ec3b6ebfa20ea4757e18c9de6971875` | 436 | Eski 3.37 onarım ve QA kıyas kaynağı |
| `g01-gorsel-varliklar` | `6d568fa5128928f9c5c5a3a1955540a094322f4d` | 97 | Yıldız renkleri izole Chromium testinde; P0'a alınmadı |
| `kaykit-archive` | `7e0d373f8eca8d79f41a3b3c9f0235e892f5e179` | 40 | Arşiv ve SHA envanteri; binek eşleşmesi değildir |
| `kirik-muhur-3-224-superpowers-qa` | `47861da93126ad33374af1055e850cae9486c26d` | 541 | Aktif doğrulama ve tek yazma dalı |
| `main` | `4206974d80e89ef5b4b5aa6d9ef4f46849088143` | 83 | Korunan eski P0.6; birleştirme yok |
| `referans/kung-fu-saga` | `e826d1e223a3d7e11a56c2c3898cf353bf5b3cac` | 48 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-01` | `3e1d35f6c0bbfd7100c48354fb8632b9e9af226f` | 42 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-02` | `1a2a3312e3557d148d5c6ff790a69665bfa7797b` | 42 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-03` | `057a2a0e60a877af66c032d2cddbc2063cdf88c2` | 42 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-04` | `f0fcb23456844ead3a8e3c5786bdfde515d5b5be` | 42 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-05` | `bc51cae91bfe9981a72425cdfd83bf55d292f6f2` | 42 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-06` | `6863f803d6598ea39249d00e497f42d205fd5c2b` | 42 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-07` | `989ea74f7167ccaf19a75130eda5b85b7a85e615` | 42 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-08` | `237cb4c3590464de788e5c3b023f97cbf813b6d0` | 48 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-09` | `d9c5cbe8fdb9b8e8412bb4415ef9532729da6df5` | 48 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `referans/kung-fu-saga-10` | `11d1b8b783a8ef406e1e182a1a420093ccc788e3` | 48 | Referans, arşiv metni ve eski HTML; oyun kodu taşınmadı |
| `stage3-reward-ui-314` | `bd686de8d626988d254b31277eb1614c4098512f` | 56 | Eski 3.24 ödül/FPS kabul referansı |

G01'deki yıldız rengi CSS'si izole gerçek Chromium’da 360 ve 393 genişlikte 100’er kombinasyonda doğrulandı: R1–R10, 1–5 yıldız ve iki cinsiyet etiketi. Bu test CSS davranışını ölçer; 3D görsel veya çalışan çanta entegrasyonu değildir. P0 bitmeden birleştirilmedi. KayKit arşivi ve eski onarım dalları bu adımda değiştirilmedi. Referans dalları: kullanıcı kayıtlarının metin denetimi var; orijinal 154 dosyanın bu tur yeniden tek tek açıldığı iddia edilmez.

## Aşama kilidi ve listeler
- Yetkili [kesin şartname](./KIRIK_MUHUR_KULLANICI_KESIN_SARTNAME.md), [temel kabul kapıları](./TEMEL_MIMARI_KABUL_KAPILARI_3_202.md) ve [ana M01–M23 / R01–R07 / Q01–Q04 / V01–V06 listesi](./ANA_DUZEN_KONTROL_LISTESI.md) birlikte okundu; açık işaretler değiştirilmedi.
- **Şimdi P0/Q01, M04–05 ve ilgili kayıt güvenliği.** Son doğrulanmış sanatlı test tabanı: commit `47861da93126ad33374af1055e850cae9486c26d`, HTML SHA-256 `748a03696359ecf985c4d2b018a3f4ad091783ee29bd6c1b10a3794416fce443`. İlk üç görev doğal ve tek ödül/yeniden girişle geçti, dördüncü görevin doğal gelişim avı daha eski Kemik Nöbetçisi sürümünde kayıtlı (`d66b16a`). Bu sürümde yeniden doğrulama, ardından 5. görev Ormandaki Ruh Parçaları, 6. görev Tapınağın Yitik Yazıtı. Açık 16 ana +12 yan görevin tamamı kabul edilmiş sayılmaz.
- **Sonraki sıra:** Q01 doğal açık görevler, ilgili Q02 tek ödül/açılış, Q03 ölüm–dönüş ve kayıt, sonra Q04 ve sonraki aşamalar yalnız şartname kapıları açılırsa. Kule Kat 4 Demir Muhafız, G01 ve diğer görseller silinmedi; bekliyor. Fiziksel Android ve canlı çok oyunculu altyapı doğrulanmadı.
- [Kung Fu Saga resmî Play](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) yalnız mekanik/ekran referansı. Kullanıcı ekranlarının kayıtlı analizi referans dallarında. Depodaki Replica araç paketi MIT (`.agents/skills/REPLICA_LICENSE.txt`); yerel Playwright ve gerçek oyun ekranları kabul kanıtı olarak kullanılır. Başka oyuna ait varlık oyuna eklenmedi.
