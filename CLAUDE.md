# Kırık Mühür — Claude Code oturum notu

Önce `AGENTS.md`'yi oku ve uygula. Onay bekleyen kararlar: `docs/ONAY_BEKLEYENLER.md`.

## /replica-* komutları

**Kaynak:** Replica paketi v1.0 (Jakeschincariol/replica-skill, commit `77c9436`, MIT).
- Kurulum yeri: `.claude/skills/`; aynı kopya `.agents/skills/` altında.
- Sıra: recon → architect → design → build → backend → test → diff → entrepreneur → brand → launch → deploy.
- Çıktılar depo kökündeki `replica/` klasörüne yazılır.

**Bu projedeki sınırlar** (paketin kendi kurallarına ek):
- **Referansın kullanımı:** Kung Fu Saga yalnız sistem, akış ve denge mantığı için kullanılır. Oyundaki adlar, karakterler, çizimler, müzik, harita/bölümler ve görünüm özgün kalır. Referans görselleri oyuna girmez.
  - `imgdiff.py`'ı referansa karşı puan kovalamak için kullanma.
  - Piksel modu yalnız kendi önce/sonra karşılaştırmamız içindir.
- **Teknoloji:** Tek dosya HTML5 ve yerel kayıt (localStorage + IndexedDB). Onaysız çatı ya da yığın değişikliği yapılmaz; architect'in Next.js/Supabase varsayılanları uygulanmaz.
- **Sunucu ve ödeme:** Ödeme yok (T06). Sunucu: 06.12.2026 komutuyla (`docs/KOMUT_TUM_SISTEMLER_ONLINE_06122026/`) çevrim içi altyapı A0 ilk öncelik; yalnız ayrı test ortamında ve `online/` klasöründe. Canlı veri, ücretli kaynak, ana dal ve yayın hâlâ kullanıcı onayı ister.
  - **VIP (06.12.2026 boss komutu, dar kapsam):** VIP seviyesi yalnız boss içeriğinde kural olarak modellenir: B1 ücret muafiyeti ve B2 günlük giriş hakkı. Bu, gerçek para, ödeme ya da VIP satışı açma izni değildir. VIP yetkisi yalnız sunucuda doğrulanır; istemci VIP yazamaz. Test ortamında VIP yalnız test yöneticisi tarafından atanır.
  - Boss komutu: `docs/KOMUT_BOSS_ZINDANI_06122026/`. Çelişen boss/XP kurallarında bu paket önceliklidir.
  - Arena Forge sunucusu ayrı projedir; karıştırma.
- **Korunanlar:** Ana `index.html`, kayıt anahtarları ve canlı sürüm onaysız değişmez. Merge ve yayın yok. launch/deploy yalnız hazırlıktır; "yayınla" kararı kullanıcınındır.
- **Test:** Sahte sonuç yok. Fiziksel Android erişimi yoksa durum BEKLİYOR kalır.
  - Her sürüm: tam HTML + tek index ZIP + SHA-256/CRC, commit ve Drive yedeği.
- **Kullanıcı yorumları (entrepreneur):** Yalnız gerçek, bağlantılı, birebir alıntı. Kişisel veri yok.
