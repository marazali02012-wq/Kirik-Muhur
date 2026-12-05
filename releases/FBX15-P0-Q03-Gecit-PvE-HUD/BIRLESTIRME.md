# FBX15-P0-Q03-Geçit-PvE-HUD TEST paketi (V5)

ZIP içeriği tek `index.html`. Zincir: V3 Yeni-Oyun-Niyeti (`c22315f4…`) → [patch_pve_hud.py](../../qa/FBX15-P0-PvE-Sonuc-HUD/patch_pve_hud.py) (V4 `41671ace…`) → [patch_gate_edge.py](../../qa/FBX15-P0-Q03-Gecit-Kenar/patch_gate_edge.py). ZIP CRC, parçaların birleştirilmesi ve çıkarılan HTML SHA-256 doğrulandı. V4 ayrı paketlenmedi; V3 + yama ile birebir üretilebilir.

| Dosya | Bayt | SHA-256 |
|---|---:|---|
| `index.html` | 69981544 | `82b30d82b68bd84c8029afe12dd0de5359371313b4e81ce778e5add1683061f3` |
| `Kirik_Muhur_FBX15_P0_Q03_Gecit_PvE_HUD_TEST.zip` | 52429808 | `9ecc97a3f288077247717c273f74ffdf6e9076a3bae5f92a9118b9a2063b4dd8` |
| `…TEST.zip.part00` | 27000000 | `cb409cae82d014f35405d034abff8653a97a8afed579c79f25d55504f3fd24d4` |
| `…TEST.zip.part01` | 25429808 | `41b4e6585d2f7e82387d6d37c6eb31e390337525065b8708d3ba43c61222046a` |

```sh
cat Kirik_Muhur_FBX15_P0_Q03_Gecit_PvE_HUD_TEST.zip.part00 Kirik_Muhur_FBX15_P0_Q03_Gecit_PvE_HUD_TEST.zip.part01 > Kirik_Muhur_FBX15_P0_Q03_Gecit_PvE_HUD_TEST.zip
unzip -t Kirik_Muhur_FBX15_P0_Q03_Gecit_PvE_HUD_TEST.zip
```
Windows: `copy /b …part00+…part01 Kirik_Muhur_FBX15_P0_Q03_Gecit_PvE_HUD_TEST.zip`. Drive yüklemesi yapılmadı. Ana dal ve `index.html` değişmedi.
