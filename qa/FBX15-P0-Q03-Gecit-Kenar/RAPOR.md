# FBX15-P0/Q03 · Geçit etiketi ekran kenarında kırpılıyor

| Alan | Kayıt |
|---|---|
| Tarih ve dal | 5 Aralık 2026 · `ccr-73eb4179-ft2htl` |
| Açık madde | Ana liste "Q03 görsel kenar durumu. Ruh Ormanı geçit etiketi kamera kenarındayken sol taraftan kırpılıyor." |
| Temel | V4 `41671ace…` (PvE HUD) |
| Aday | V5 HTML `82b30d82…061f3`. [Yama](patch_gate_edge.py), tek fonksiyon; [TEST ZIP](../../releases/FBX15-P0-Q03-Gecit-PvE-HUD/BIRLESTIRME.md) |

## Kök neden
`kmQ03GateLabel` etiketi yalnız sabit şeffaf görev paneliyle çakıştığında yeniden yerleştiriyordu. Diğer tüm yollarda etiket geçidin ortasına çiziliyordu; geçit kamera kenarına geldiğinde ("FENER KÖYÜ" x=145) metnin yarısı ekran dışında kalıyordu ("KÖYÜ").

## ALT3
1. Kamerayı geçit görünür kalacak şekilde sınırlamak — oyuncu takibini ve harita kenarı davranışını değiştirir. Reddedildi.
2. Kenara yakın geçitlerde etiketi gizlemek — oyuncu çıkışı okuyamaz. Reddedildi.
3. **Uygulanan:** Etiketin herhangi bir kısmı ekranda kalacaksa metin yatayda [4, genişlik−4] aralığına kaydırılır. Kaydırma görev paneline değerse mevcut panelden kaçınma araması devreye girer. Tamamen ekran dışındaki etiketler yine çizilmez. Geçit görseli, dokunma alanı, rota ve çarpışma değişmedi.

## TEST
Chrome for Testing 158, 360×800 ve 393×852 dokunmatik. Oyuncu Ruh Ormanı ve Kırık Tapınak'ta 23×3 konumda (x 150–1250, y 420/560/650) bekletildi; her karede `badgeText` üzerinden gerçek ekran kutusu ölçüldü. Sentetik kayıt (tüm bölgeler açık) [yeni oyun niyeti testindeki](../FBX15-P0-Kayit-Sekme/yeni-oyun-atomik-niyet/seed.json) profil.

| Ölçüm | V4 | V5 |
|---|---|---|
| Kırpılan etiket çizimi 360 / 393 | **16/200 · 20/200** | **0/202 · 0/200** |
| Görev paneliyle çakışma | 0 · 0 | 0 · 0 |
| Savaş duraklatma, dirilme, PvE yenilgi HUD'ı | — | geçti |
| Kayıt güvenliği paketi (sekme kapanışı, sıfırlama, devir, çift ret, kenar E1–E7) | — | 20/20 |
| Doğal 75 sn oyun + Yeni Oyun (393) | — | görev 3 / 426 altın, hata 0 |
| Arşiv VM | — | 50/50 |

İlk V5 denemesi sağ kenarda geçidin kendisi ekran dışındayken 2–4 yarım etiket bıraktı; koşul "etiket kutusu ekranla kesişiyor" olarak genişletildi ve ölçüm tekrarlandı ([ölçümler](olcum-v5-360.json)).

## /GÖRSEL-DENETİM
[Önce/sonra 393](gorsel/gecit-once-sonra.jpg): önce "ÖYÜ", sonra "FENER KÖYÜ" tam ve okunur; görev paneli, HUD, karakterler ve renkler aynı. Etiket kenarda geçidin hemen içinde kalıyor. Replica Diff aracı yok; ölçüm + elle karşılaştırma.

## Sınırlar
Kül Geçidi ve diğer ileri bölgeler aynı fonksiyonu kullanıyor ama bu turda ayrı ölçülmedi. Fiziksel Android yok.
