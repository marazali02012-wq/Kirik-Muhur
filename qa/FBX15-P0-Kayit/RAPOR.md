# FBX15-P0-Kayit — ilk göreve yeniden giriş

Dal `kirik-muhur-3-224-superpowers-qa`. Temel commit `6f9de22196a695814672cde460d49f0b0a88f462`. Bu kaydın değişiklik SHA’sı Git geçmişindeki ekleme commitidir. Ana dal yayınlanmadı.

18 uzak dalın uçları ve dosya envanterleri incelendi. main P0.6, aktif QA FBX15 Kolos/Tilki, G01 ekipman renk çalışması, KayKit FBX arşivi, eski onarım ve aşama dalları ile 11 KFS referans dalı ayrı. Yeni geyik prototipinin binici entegrasyonu açık. Diğer dallar bu oyun adayına birleştirilmedi. M01–M23, R01–R07, Q01–Q04 ve V01–V06 eski kabul kayıtları korundu.

## Hata ve düzeltme

İlk görevi durdurup oyunu yeniden açınca IndexedDB okuması sonraki scriptler yüklenmeden bitebiliyordu. restore, km186Seen yüklenmeden çağrılınca “Kayıt kontrol ediliyor” düğmesi kilitleniyordu. Başlangıç artık DOMContentLoaded sonrasında bir kez çalışır. Ayrıca test tarayıcısında Object.hasOwn bulunmadığı için karakter oluşturma duruyordu. Oyunun kendi alan kontrolü Object.prototype.hasOwnProperty.call kullanır. Kayıt şeması ve anahtarları aynı.

## Kanıt

build.py temel HTML hash’ini denetler ve güncel oyun HTML’sini üretir. test.py gerçek karakter oluşturma ve HUD düğmelerini kullanır. before.json ve after.json üç boyutun sonuçlarını içerir. before/after JPG dosyaları gerçek oyun ekranlarıdır. Önceki sürümde kayıt yarışını ayrı ölçmek için yalnız test ortamına Object.hasOwn desteği verildi. Düzeltilen sürümde tarayıcıya destek eklenmedi. Üç genişlikte (360/393/412) önce 3/3 yükleme hatası, sonra 3/3 açılış, aynı konum/bakiye/görev ve duraklatma, devam ve NPC kabulü. Fiziksel Android, otomatik Replica Diff ve tüm görev zinciri bu test kapsamında değil. Ayrı eski 123 kontrol yeniden koşulmadı. HUD üst sol bölgedeki metin sıkışıklığı görsel takipte açık. Referans: Kung Fu Saga Google Play, com.rxsjus.an.watt. Oyuna harici varlık eklenmedi. Test araçları Python Playwright ve chrome-aws-lambda Chromium.

## Tam paket

Kirik_Muhur_FBX15_P0_Kayit_TEST.zip, 49235405 bayt, SHA256 71f493daab4eae50faa777ea159745c04460eecce1301462778aa824450deccd. Tek index.html, 65732898 bayt, SHA256 651985187bea417b883c8c64926e6167a335e4809bb7d01506b2eefffc196768. CRC ve özel Drive’dan yeniden indirilen ZIP baytları karşılaştırıldı. Kaynak ZIP tabanı 364e855a03252a9e18a1dae3c4ffc5943418aee512f5cc344bd7918bced00db1. Tam paket Kirik Muhur Yedekleri klasöründe sürüm adıyla saklandı.
