# Kırık Mühür — TEK GELİŞTİRME MERKEZİ

**Aktif geliştirme dalı:** `handoff/claude-v30-20261207`  
**Durum:** Aşama 1 P0 açık. Canlı oyun / main değiştirilmedi.  
**Güncel aday:** V30a + güvenli bekleme yaması; yayın sürümü DEĞİL.

## 1. Önce buraya bak
| İhtiyaç | Tek adres |
|---|---|
| Kullanıcının kesin istediği oyun | [Kesin şartname](docs/KIRIK_MUHUR_KULLANICI_KESIN_SARTNAME.md) |
| Sıralı gelişim ve açık işler | [Güncel çalışma listesi](00_GUNCEL_CALISMA.md) |
| Tam oyun ZIP'i, tek index.html | [Güncel aday Drive klasörü](https://drive.google.com/drive/folders/1vRRg5R3W6GkiIF9CP6in11Vc37AjJUCz) |
| Test ve hata sonuçları | [P0 güncel rapor](qa/P0-Q01-Gate-Safe-Wait/RAPOR.md) · [GitHub Actions](https://github.com/marazali02012-wq/Kirik-Muhur/actions) |
| Geliştirme kuralları / devir | [AGENTS](AGENTS.md) · [Claude devir](docs/CLAUDE_DEVIR_2026-12-07.md) |
| Eski tam sürümler | [GitHub releases klasörü](releases/) · [Drive arşivi](https://drive.google.com/drive/folders/1tPgxTV5NPSXzSlWIyAZcuhOuy7cGGDTw) |
| Test kanıtları | [QA](qa/) · [Drive test arşivi](https://drive.google.com/drive/folders/1Xqpxt_MuLE0F9z77mIuMyh5Wa305MLqh) |
| Görsel, model ve animasyon | [assets](assets/) · [Drive görselleri](https://drive.google.com/drive/folders/1Mee_bCE7E5VUCqd51m0O3njEzGyfuR1w) |

## 2. Sistem şartnameleri
- [Bütün eksik sistemler](docs/KFS_EKSIK_SISTEMLER_TAKIP_2026-12-07.md)
- [Ekipman ve füzyon](docs/KFS_FUZYON_KURALLARI_2026-12-07.md)
- [Boss ve zindan](docs/KOMUT_BOSS_ZINDANI_06122026/)
- [Lonca, depo, kasa](docs/LONCA_SISTEMI_VE_DEPO_2026-12-07.md)
- [İleri savaş ve iç zırh](docs/LONCA_ILERI_SAVAS_VE_IC_ZIRH_2026-12-07.md)
- [İleri MMO sistemleri](docs/MMO_ILERI_SISTEMLER_TAMAMLAMA_2026-12-07.md)
- [Çapraz referanslar](docs/MMO_CAPRAZ_REFERANS_SISTEMLERI_2026-12-07.md)
- [Açık kararlar](docs/ONAY_BEKLEYENLER.md) — tarihsel öneriler; son kullanıcı kararlarıyla çelişenler uygulanmaz.

## 3. Dosya düzeni
`online/` gerçek çevrim içi altyapı; `qa/` test, yama ve kanıt; `releases/` eski ve aday kaynak paketleri; `docs/` şartnameler; `referanslar/` ve `replica/` referans araştırması; `assets/` oyun varlıkları; `tools/` geliştirme araçları. `index.html` ve kökteki eski HTML'ler tarihsel prototiplerdir, güncel V30a kaynağı olarak kullanılmaz.

Yeni çalışma açıldığında önce bu README ve **00_GUNCEL_CALISMA.md** okunur, ardından AGENTS ve ilgili kesin şartname uygulanır. Her doğrulanmış committen sonra çalışma listesi güncellenir. Tarihsel kayıtlar silinmez; mevcut kod/test bağlantılarını bozmamak için fiziksel GitHub dosya yolları korunur.
