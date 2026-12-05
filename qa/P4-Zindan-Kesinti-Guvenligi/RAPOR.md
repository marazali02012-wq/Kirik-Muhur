# P4 son madde — zindanda kopma / ölüm / çıkış / yeniden giriş (V24 üzerinde doğrulama)

| ID | sürüm | durum | kanıt | dosyalar | önce/sonra | test | Android | SHA/ZIP | commit | risk | sonraki |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P4-KESINTI | V24 (oyun kodu değişmedi) | DOĞRULANDI | `test_interrupt_matrix.py`, 4 genişlik `sonuc-v24-*.json`, RED 24/35 | `qa/P4-Zindan-Kesinti-Guvenligi/*` | oyun: değişiklik yok · test düzeneği: saat kayması düzeltildi | 320/360/393/412: 35/35 | BEKLİYOR (fiziksel cihaz yok) | V24 `ab7d0fd7…` (yeni paket yok) | bu commit | aşağıda | XP Arenası 1–9 sn bitiş ölçümü |

## Kapsam
8 içerik, oyunun kendi giriş çağrısıyla (`km388Start`, menü düğmelerinin çağırdığı fonksiyon):
XP Arenası, XP Zindanı, Hazine Mahzeni, Demir Mahzen, Mühür Denemesi (bilet 2), Kül Lordu (elit), Kadim Kolos (dünya), Mühür Kulesi kat 1.

Her içerik için:
- **B** girişten hemen sonra sayfa kapandı (vuruş yok) → hak/bilet aynen geri, ödül yok, giriş öncesi dünya.
- **A** ilk gerçek vuruştan sonra sayfa kapandı (`km1104Mark` fought=1) → hak/bilet harcandı, ödül yok, giriş öncesi dünya, yeniden doğma sayacı yok.
- Her adımda karşılaştırılan ödül/ilerleme alanları: altın, toz, XP, seviye, çanta, posta, zafer, **ana görev** (`missionIndex`, görev makbuzları, `questPhase`, `missionKills`, `quest`).
- **B2** (Hazine Mahzeni, XP Arenası) aynı gün ikinci kapanış → ikinci iade yok (içerik başına günde bir).
- **C** (ertesi gün) boss kahramanı öldürdü (oyunun kendi ölüm yolu: `p.hp→0 → km388Finish('lost')`) → `lost`, hak/bilet harcandı, ödül yok, kahraman canlı, aynı bölge, sayaç yok, kule katı ilerlemedi.
- **D** savaş ortasında `ANA DÜNYAYA DÖN`/`İÇERİK MENÜSÜNE DÖN` → hak/bilet harcandı, ödül yok, dünya geri; giriş yalnızca hak kaldıysa açık.

Sonuç: 4 genişlikte 35/35 (görev alanları eklendikten sonraki son çalıştırma), sayfa hatası 0; görev alanları eklenmeden önceki iki ayrı çalıştırmada da 35/35 (kararlılık). Oyun kodunda kusur bulunmadı; V24 temel olarak kalır, yeni sürüm üretilmedi.

## RED TEAM
- `km1104Boot` iadesi bilerek kapatılan kopya (`old.dungeonInterrupted=false`) → 24/35: B, A ve B2 bütün haklı içeriklerde FAIL. Test sahte geçmiyor.

## KÖK NEDEN — test düzeneği (oyun değil)
Belirti: tam matriste rastgele bir içerikte B FAIL (`allowed:false`, `rollback:true`), C'de 60 sn zaman aşımı; tek başına çalıştırınca geçiyordu.
Kanıt: yeniden yüklemede test saati `__qaShift` 286938836 → 114138836 (tam 2 gün geri). `about:blank → file://` yeniden yüklemesinde bu localStorage yazısı bazen kayboldu; oyun saati geri alınmış gördü ve girişi (doğru olarak) kapattı.
Düzeltme: test saati Python tarafında tutulup her belgeye başlangıç betiğiyle veriliyor (`window.__qaS`). Oyunun kayıt anahtarlarına dokunulmadı.
Ek düzeltmeler (test): C'de boss bu senaryo için ölümsüz (70. seviye kahraman 1 HP'de bile Mühür Denemesi ve Kule bossunu önce öldürüyordu → `won`); gün kaymasından sonra `settle()`; reddedilen giriş artık çökme değil kanıtlı FAIL; `hit()` geç açılan ödül penceresini kapatıp işareti bekliyor; kurulumdan sonra bir yeniden yükleme (sentetik `missionIndex` 46 kurulumunda `state.quest` oyunun açılışta normalize ettiği değere geçer — bu zindan etkisi değil, taban çizgisi düzeltmesi).

## Gözlem (karar gerektirir, dokunulmadı)
- Zindan panellerinde oyuncuya görünen metin: "Bağımsız zindan motoru • Test aşaması" ve Kolos için "Yerel dünya bossu denemesi • ortak sunucu yok". Yayın metni kararı kullanıcıda.
- XP panelinde savaş ortasında "Savaş beklemede" yazıyor (D adımı, ilk vuruştan hemen sonra). Ayrı bir görsel denetim işi olarak not edildi.

## Açık
- Fiziksel Android: BEKLİYOR. Burada yalnızca Chromium mobil öykünmesi (dokunmatik, 320/360/393/412) kullanıldı.

Kullanım: `python3 test_interrupt_matrix.py <html> qa/G01-Etkinlik-Takvimi/seed.json <genişlik> <çıktı>`
