---
name: kirik-muhur-playtest
description: Kırık Mühür HTML5 RPG projesinde yalnızca oyun geliştirme, referans karşılaştırma, işlevsel test ve görsel denetim için kullan.
---
# Kırık Mühür geliştirme ve test akışı
Bu proje-özel beceri, resmi Game Playtest yaklaşımına ve Replica QA yöntemine dayanır; OpenAI'nin orijinal paketinin kurulduğu anlamına gelmez.
1. Yetkili docs/KIRIK_MUHUR_KULLANICI_KESIN_SARTNAME.md ve docs/ANA_DUZEN_KONTROL_LISTESI.md dosyalarını oku. En yeni doğrulanmış test ZIP'ini SHA256 ile eşleştir; main/index.html eski sürümdür. Açık maddeyi atlama.
2. İlgili kullanıcı referans ekranını incele. Replica Recon ile ekran/akış envanteri çıkar, yalnız kanıtlı işlevleri işaretle. Mevcut özgün KayKit ve ortak tema korunur.
3. Superpowers ile hatayı yeniden üret, kök nedeni bul, önce başarısız testi yaz, en küçük düzeltmeyi yap. Tüm mevcut testleri tekrar çalıştır.
4. Playwright ile normal giriş/dokunma/ekran geçişlerini test et; 320,360,393,412 px dikey genişliklerde ekran görüntüsü al ve gerçekten incele. Kontrollü state, set_content ve kayıtsız önizlemeyi normal oynanış/kalıcı kayıt testi diye sunma. Tarayıcı güvenlik sınırlarını gevşetme.
5. Replica Diff araçları yalnız erişilebilir olduklarında kullan; benzerlik puanı fiziksel cihaz veya oynanış kabulü değildir. Referans görselleri oyun varlığı olarak dağıtma.
6. Blender/glTF ve Khronos doğrulaması gerçek GLB varlığı gerektiğinde; ücretli servis açma veya oyuna gereksiz ağır 3D motor ekleme.
7. Test, ekran kanıtı, açıklar ve kaynak değişikliklerini ayrı dalda sakla. Ana HTML'yi değiştirme, onaysız merge yapma. ZIP <=30 MB parça gereksinimi ve fiziksel Android kabulü ayrı.
Kaynaklar: https://github.com/openai/plugins/tree/main/plugins/game-studio/skills/game-playtest ; https://github.com/Jakeschincariol/replica-skill ; https://github.com/openai/skills/tree/main/skills/.curated/playwright-interactive ; https://github.com/openai/skills/tree/main/skills/.curated/screenshot .
## 29.11.2026 doğrulama
Replica Recon/Test/Diff ve şablonlar, MIT lisansı ile .agents/skills içine kaydedildi. 3 SKILL.md ve 2 Python dosyasının Git blob SHA değerleri kaynakla eşleşti. Python araçları henüz yerelde çalıştırılmadı. Codex çalışma alanında proje-local skill keşfi için dalı checkout etmek gerekir; ChatGPT'de küresel kurulum yapılmadı.
Playwright Python 1.57.0 / Chromium 144: 3.224 kaynakta 4/4 mobil ekran ve 17/17 Node test sonucu. Kayıtsız kontrollü test, fiziksel Android veya kalıcı kayıt değil. Game Playtest resmi talimatı okundu; ekran görüntüsü Playwright ile alındı ve incelendi. Screenshot OS helper gerekli değil. Eski develop-web-game yolu 404; güncel Game Playtest bulundu. Git ve npm DNS erişimi kapalı, Blender ve Khronos Validator kurulumları tamamlanmadı.
