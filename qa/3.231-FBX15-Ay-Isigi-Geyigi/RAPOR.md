# Ay Işığı Geyiği – 3D ve binici hizası prototipi

- Ana referans: [Kung Fu Saga resmî mağaza](https://play.google.com/store/apps/details?hl=tr&id=com.rxsjus.an.watt) ve `referans/kung-fu-saga` dalında 053 numaralı kayıt (gerçek binek oturuşu). Hiçbir Kung Fu Saga varlığı kullanılmadı. Binici denemesinde depolanmış Kay Lousberg KayKit Adventurers 2.0 FREE Knight (CC0) kullanıldı; oyuncunun altı görünümü değildir.
- Yeni özgün geyik: gerçek GLB, 6.128 üçgen, tek 12 kanallı yürüyüş döngüsü; dallı boynuzlar, çift tırnak, katmanlı eyer, kolan ve üzengi. Khronos: 0 hata / 0 uyarı. Model SHA-256 `4a914164c9056f7787edfb1bbf7cef02f0c59234677a37783553673057f0fe44`.
- GLB ve örnek binici: 8 yönde dörder kare (32+32), son kamera ayarında kenarda kırpılan kare yok. Bu yalnız görsel prototip kontrolü. Yanda binek küçük, binici/kask ağır basıyor; önden boynuzlarla kol ve dizgin birbirine giriyor. Oturuş/kuşanma altı oyuncu görünümünde doğrulanmadı. Bu nedenle oyun entegrasyonu reddedildi.
- Değişmeyen oyun HTML SHA-256 `7073f7687b3aff5886556f9d0f07d5099a44b3922952e76fd1475f3d5258413a`; eski tek dosya ZIP SHA-256 `364e855a03252a9e18a1dae3c4ffc5943418aee512f5cc344bd7918bced00db1` ve CRC doğrulandı, yeni oyun sürümü üretilmedi.
- Mevcut oyun Chromium mobil emülasyonu: 320 ve 393 pikselde altı görünüm × sekiz yön × yedi kare = 672 gerçek binek çizimi. Savaşta inme ve tekrar binme iki genişlikte geçti. Yeni geyik bu testte oyun içinde kullanılmadı. Fiziksel Android yok.
- Sırada: aynı geometriyi koruyarak geyik/binici boy oranını, boynuz-dizgin açıklığını ve mevcut altı görünümde eyer-ekipman hizasını düzelt. Altı görünüm gerçek oyunda geçmeden mevcut atlası değiştirme.

Prototip dosya paketi SHA-256 `866a1043508a48854737a1f0fb0998ad47a576a8e2864d1ebfa5f08025fda830`. Paket dağıtımı özel kullanıcı klasörü ile sınırlı.
