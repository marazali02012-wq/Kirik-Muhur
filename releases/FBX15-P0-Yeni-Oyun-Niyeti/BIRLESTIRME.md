# FBX15-P0-Yeni-Oyun-Niyeti TEST paketi

ZIP içeriği tek `index.html` dosyasıdır. Oyun temeli V2 (`880ed0bd…`), bu depodaki [Dirilme-Rotası HTML'i](../FBX15-P0-Dirilme-Rotasi/index.html) üzerine [patch_handoff_retry.py](../../qa/FBX15-P0-Kayit-Sekme/cift-ret/patch_handoff_retry.py) uygulanarak birebir yeniden üretildi; ardından [patch_reset_intent.py](../../qa/FBX15-P0-Kayit-Sekme/yeni-oyun-atomik-niyet/patch_reset_intent.py) uygulandı. ZIP CRC (`unzip -t`), parçaların yeniden birleştirilmesi ve çıkarılan HTML SHA-256 karşılaştırması başarılı. GitHub sürüm alanı yerine iki parça geliştirme dalına işlendi.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 69981348 | `c22315f49290b4cc4a61b90e4e4118f9fbbfe7c91689b1b98e4abbcc0bef1cef` |
| `Kirik_Muhur_FBX15_P0_Yeni_Oyun_Niyeti_TEST.zip` | 52429701 | `dc866f7f06725c50db71f9eae96faddb92b3c7f0c12d4c89c7e1073787d4c836` |
| `…TEST.zip.part00` | 27000000 | `e1c1e0dad8df3e5e79b12fb6f5ef8b7d0cb101f14498e384da2c8b24c02dba7a` |
| `…TEST.zip.part01` | 25429701 | `1e49fabee5b0f110db1ef1282c1d5f284b710547747db6a8949d21aa2ec0d73b` |

Linux/macOS

```sh
cat Kirik_Muhur_FBX15_P0_Yeni_Oyun_Niyeti_TEST.zip.part00 Kirik_Muhur_FBX15_P0_Yeni_Oyun_Niyeti_TEST.zip.part01 > Kirik_Muhur_FBX15_P0_Yeni_Oyun_Niyeti_TEST.zip
unzip -t Kirik_Muhur_FBX15_P0_Yeni_Oyun_Niyeti_TEST.zip
```

Windows Komut İstemi

```bat
copy /b Kirik_Muhur_FBX15_P0_Yeni_Oyun_Niyeti_TEST.zip.part00+Kirik_Muhur_FBX15_P0_Yeni_Oyun_Niyeti_TEST.zip.part01 Kirik_Muhur_FBX15_P0_Yeni_Oyun_Niyeti_TEST.zip
```

Kaynaktan yeniden üretme (git dışında dosya gerekmez):

```sh
git show HEAD:releases/FBX15-P0-Dirilme-Rotasi/index.html > dirilme.html   # 08b69bf7…
python3 qa/FBX15-P0-Kayit-Sekme/cift-ret/patch_handoff_retry.py dirilme.html v2.html        # 880ed0bd…
python3 qa/FBX15-P0-Kayit-Sekme/yeni-oyun-atomik-niyet/patch_reset_intent.py v2.html index.html  # c22315f4…
```

Drive'a ayrıca yükleme bu oturumda yapılmadı (oturumda Drive erişimi yok). Ana dal, `index.html`, Play ve canlı sürüm değişmedi.
