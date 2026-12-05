# Drive 3D kaynak kurtarma — 05.12.2026

Kaynak: Google Drive `Kirik Muhur Yedekleri`. Dosyalar Drive'dan indirildi ve **bayt bayt aynen** konuldu (ZIP CRC `unzip -t` temiz). Oyun HTML'i değişmedi: 2.5D oyun bu modellerin önceden çizilmiş WebP atlaslarını kullanıyor (V15 içinde adlarıyla mevcut). Bunlar özgün kaynak dosyalar; referans görseli kopyası yok.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `Ay_Isigi_Geyigi_V4_3D.zip` | 435977 | `b666a0d3e7541a4063a1a9de6635d7103bb942b0013230e63b5d321698e75eb2` |
| `Kirik_Muhur_21_Animasyonlu_GLB.zip` | 413237 | `8da5f6a92fd5201a92380fd474a60106f9d58458fff2a117ef1723352d59fc2a` |
| `Kirik_Muhur_3D_Cevre_Kaynak_QA.zip` | 1512118 | `845589a1ec19782b0946e0043a8a8b81902448bbfddfec93777b90a0e67c4ab6` |
| `Kirik_Muhur_Demir_Nobetcisi_3D_QA.zip` | 969256 | `d9e6ba2557f28dd18fd6b5e2a621b558e2f65a24d42d163140a6d67da6d8c597` |
| `Kirik_Muhur_Diken_Kurdu_3D_QA.zip` | 1721653 | `31c25488e1b52b258f23cbc0218dc7f9e2defcb85424febbe126111ef5bac1c6` |
| `Kirik_Muhur_G01_Ekipman_Kaynak_QA.zip` | 355104 | `3d778a60c57e6e9f0dce53cfd169429478771e7c0a42b84e5753567edbc8117e` |
| `Kirik_Muhur_G01_Gorsel_3D_Kaynak_QA.zip` | 1357292 | `bd81d9330a32f0395b785c7ef83dd93bf52cf43af9e41f893bf8a93666eea9f5` |
| `Kirik_Muhur_Golge_II_III_3D_QA.zip` | 1519082 | `19fb1b5ae112d23c8e0448d794f62d61b8f0a46056540c4b248ae1c6d5388c6e` |
| `Kirik_Muhur_Kadim_Kolos_3D_QA.zip` | 1010075 | `16ebd6666b4d64c4a59b891ad166e7bb6c8e0a2265c1b1b0eb72833a5e190706` |
| `Kirik_Muhur_Kemik_Nobetcisi_3D_QA.zip` | 1303423 | `d6413918d6b64c75df88ecf392e78df73ef9b93ff9f6d8ea52bdbe9de4b56152` |
| `Kirik_Muhur_Kolos_ve_Tilki_3D_Kaynak.zip` | 2381857 | `95741b75a19568462391551e4049a580c4fcf0e2eb86a03db4fae1c7e31d20e4` |
| `Kirik_Muhur_Kristal_Bekcisi_3D_QA.zip` | 1065886 | `c4cb85fa8c4639fd939db6779b4af0f645d3a47a37afa0e4ae05dc68295509f5` |
| `Kirik_Muhur_Kul_Kivilcimi_3D_QA.zip` | 854102 | `1d50ffee56bdf387538795950e8fd481e714d7665152d5d74ee29a502d0a5574` |
| `Kirik_Muhur_Kul_Lordu_3D_QA.zip` | 994046 | `fc611a33142ae09e50c6e618fc5b5424c32f6063a3f04011a4577c4a663c42aa` |
| `Kirik_Muhur_Kule_Golge_Bicagi_3D_QA.zip` | 1500817 | `76da1c5a34ace60c7636604e4fc2c861220028d0690ddb48c4c3365477dd60dd` |
| `Kirik_Muhur_Kule_Run_Askeri_3D_QA.zip` | 1475672 | `a93f3d4a8628678234a619f88dfcbff5edc2706bd22d5e99b8f4d5a5f2e339ac` |
| `Kirik_Muhur_Orman_Golgesi_3D_QA.zip` | 541219 | `2bb6db85f6ad2aa2aa0e8d42ef8a51d9bcce1bc94c5a603259e6e8e3394492bd` |
| `Kirik_Muhur_Run_Bekcisi_3D_QA.zip` | 914926 | `712f454fe46d5e094986372a3695a6ff52e26ab2b8dd54611e0503d4622bd13c` |
| `Kirik_Muhur_Tas_Nobetci_3D_QA.zip` | 795810 | `96d19c58e95bab8171466c64b0d7cc2844d2ca1abd679ead3a25ffdbb739ed3c` |
| `Kirik_Muhur_Yanki_Muhafizi_3D_QA.zip` | 1040011 | `e802284c41bfd6ef7be3815e00ae7d6905952ba4f9115f9fc17449a35ce35e6c` |
| `Kirik_Muhur_Yesim_Muhur.glb` | 39624 | `6ea7242840dba30aafa0a0605c9ae591444b3d5dcc4d2bdfd0a359e7fb595a31` |

## GLB içeriği

"Depoda" sütunu: aynı bayt dizisi daha önce `qa/**/3d/` altında var mıydı.

| Paket | GLB | Mesh | Üçgen | Animasyon | SHA-256 (ilk 16) | Depoda |
|---|---|---:|---:|---:|---|---|
| Ay_Isigi_Geyigi_V4_3D | `v4/ay-isigi-geyigi.glb` | 97 | 8476 | 1 | `1e51854aba6079b6` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/ambient-guard.glb` | 24 | 916 | 6 | `dfd4f6f4df8f92bc` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/ambient-scout.glb` | 24 | 968 | 6 | `413e81d5bfac6224` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/crystalGuide.glb` | 25 | 928 | 6 | `fbd121496ae6bfb4` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/crystalKeeper.glb` | 30 | 1136 | 6 | `e5e0ea4f26f5d664` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/diken-kurdu.glb` | 32 | 1480 | 7 | `d06df17b159565d3` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/elder.glb` | 24 | 1016 | 6 | `3a66d29c07a319a5` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/groom.glb` | 23 | 912 | 6 | `4b98ac9366ecac19` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/herbalist.glb` | 28 | 1104 | 6 | `b49871652dd1dfc6` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/hermit.glb` | 24 | 1052 | 6 | `04bdb7c73f513fe1` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/ironGuide.glb` | 25 | 1004 | 6 | `74181dc7c33561ec` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/ironSmith.glb` | 29 | 1076 | 6 | `aacacf5b34e1e3df` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/kadim-kolos.glb` | 38 | 632 | 6 | `f8ed750f89d58e41` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/keeper.glb` | 24 | 916 | 6 | `6df0ce421de325d6` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/kul-lordu.glb` | 34 | 536 | 6 | `6e533757f49e6149` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/muhur-kolosu.glb` | 26 | 376 | 6 | `b12f6b1f6958026f` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/ranger.glb` | 24 | 1036 | 6 | `c62d39e64a200657` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/ruh-tilkisi.glb` | 28 | 1504 | 7 | `b0591a555fe11163` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/scribe.glb` | 25 | 996 | 6 | `ff1a8fd69acf74e7` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/smith.glb` | 27 | 1044 | 6 | `aebda994d52e8730` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/valeGuide.glb` | 24 | 968 | 6 | `7696624272dad6d2` | **hayır → kurtarıldı** |
| Kirik_Muhur_21_Animasyonlu_GLB | `3d/valeScribe.glb` | 27 | 1028 | 6 | `d1e45e5c97814f70` | **hayır → kurtarıldı** |
| Kirik_Muhur_3D_Cevre_Kaynak_QA | `3d/orman-koprusu.glb` | 73 | 1116 | 0 | `40ef8f19d80054dc` | **hayır → kurtarıldı** |
| Kirik_Muhur_3D_Cevre_Kaynak_QA | `3d/fener-diregi.glb` | 13 | 248 | 0 | `ce5840f62c7cbf22` | **hayır → kurtarıldı** |
| Kirik_Muhur_3D_Cevre_Kaynak_QA | `3d/ruyani.glb` | 19 | 356 | 0 | `ec4792530842c0d5` | **hayır → kurtarıldı** |
| Kirik_Muhur_Demir_Nobetcisi_3D_QA | `3d/demir-nobetcisi.glb` | 42 | 1344 | 12 | `20f479c381e4b97e` | evet |
| Kirik_Muhur_Diken_Kurdu_3D_QA | `3d/diken-kurdu.glb` | 62 | 3124 | 13 | `0e1838254ff10770` | **hayır → kurtarıldı** |
| Kirik_Muhur_G01_Gorsel_3D_Kaynak_QA | `3d/Kirik_Muhur_Yesim_Muhur.glb` | 13 | 736 | 0 | `6ea7242840dba30a` | **hayır → kurtarıldı** |
| Kirik_Muhur_Golge_II_III_3D_QA | `3d/golge-2.glb` | 33 | 1192 | 8 | `517c72b93244e82a` | **hayır → kurtarıldı** |
| Kirik_Muhur_Golge_II_III_3D_QA | `3d/golge-3.glb` | 41 | 1280 | 6 | `72582f511428b468` | **hayır → kurtarıldı** |
| Kirik_Muhur_Kadim_Kolos_3D_QA | `3d/kadim-kolos.glb` | 105 | 4766 | 13 | `5ad222885d505f5e` | **hayır → kurtarıldı** |
| Kirik_Muhur_Kemik_Nobetcisi_3D_QA | `3d/kemik-nobetcisi.glb` | 77 | 1862 | 14 | `7516b9e0567c8f12` | evet |
| Kirik_Muhur_Kolos_ve_Tilki_3D_Kaynak | `3d/muhur-kolosu.glb` | 74 | 3680 | 8 | `dcf0f869afbfd7fe` | **hayır → kurtarıldı** |
| Kirik_Muhur_Kolos_ve_Tilki_3D_Kaynak | `3d/ruh-tilkisi.glb` | 39 | 2372 | 12 | `673179098a476a6d` | **hayır → kurtarıldı** |
| Kirik_Muhur_Kristal_Bekcisi_3D_QA | `3d/kristal-bekcisi.glb` | 35 | 1176 | 9 | `4f7603cd94f9aaf8` | evet |
| Kirik_Muhur_Kul_Kivilcimi_3D_QA | `3d/kul-kivilcimi.glb` | 22 | 808 | 5 | `e6373a51cc52f7db` | **hayır → kurtarıldı** |
| Kirik_Muhur_Kul_Lordu_3D_QA | `3d/kul-lordu.glb` | 97 | 3608 | 8 | `dd94411c73b032cf` | **hayır → kurtarıldı** |
| Kirik_Muhur_Kule_Golge_Bicagi_3D_QA | `3d/kule-golge-bicagi.glb` | 40 | 1422 | 16 | `ee4bd3170e45e76e` | evet |
| Kirik_Muhur_Kule_Run_Askeri_3D_QA | `3d/kule-run-askeri.glb` | 46 | 1558 | 18 | `c01e70b9fd77bdca` | evet |
| Kirik_Muhur_Orman_Golgesi_3D_QA | `3d/golge.glb` | 41 | 1494 | 11 | `2a6e51e2b66d17f6` | **hayır → kurtarıldı** |
| Kirik_Muhur_Run_Bekcisi_3D_QA | `3d/run-bekcisi.glb` | 43 | 1040 | 8 | `8acb750bff6d9f67` | evet |
| Kirik_Muhur_Tas_Nobetci_3D_QA | `3d/tas-nobetci.glb` | 44 | 2118 | 7 | `7604d240c086e9b8` | **hayır → kurtarıldı** |
| Kirik_Muhur_Yanki_Muhafizi_3D_QA | `3d/yanki-muhafizi.glb` | 40 | 1420 | 8 | `4fecef82027f3229` | **hayır → kurtarıldı** |
| Kirik_Muhur_Yesim_Muhur.glb | `Kirik_Muhur_Yesim_Muhur.glb` | 13 | 736 | 0 | `6ea7242840dba30a` | **hayır → kurtarıldı** |

Toplam 44 GLB; 38 tanesi daha önce GitHub'da yoktu. `Kirik_Muhur_21_Animasyonlu_GLB.zip` SHA-256, [3D Kadro raporundaki](../../../qa/3.231-FBX15-3D-Kadro/RAPOR.md) `8da5f6a9…` değeriyle aynı.
