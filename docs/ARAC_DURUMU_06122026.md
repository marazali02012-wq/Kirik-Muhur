# Claude Code araç envanteri: 06.12.2026 (bulut oturumu, güncelleme 2)

Bu güncelleme, kullanıcının "DEVAM VE KURULUM ONAYI" talimatından sonra yapıldı. Talimatın ilgili maddesi: "Superpowers, GitHub MCP, Supabase MCP, Context7 ve Chrome DevTools araçlarının güvenilir kaynaklarını kontrol ederek kur. Çalıştıklarını test et."

**Ortam:**
- Claude Code uzak (bulut) kapsayıcısında çalışıyor.
- `claude plugin` ve `claude mcp` CLI'leri var.
- Kapsayıcı geçici. Proje kapsamındaki ayarlar (`.claude/settings.json`, `.mcp.json`) depoda kalıcıdır; eklenti dosyaları her yeni oturumda yeniden indirilir.

## Kaynak denetimi

| Araç | Kaynak | Sürüm sabitleme |
|---|---|---|
| Superpowers, GitHub, Supabase, Context7 | `anthropic-plugin-directory`: Anthropic'in resmî eklenti dizini | Dizinin işlem kimliği (`claude plugin list`'te görünür) |
| Chrome DevTools MCP | npm `chrome-devtools-mcp`, Chrome DevTools ekibi (ChromeDevTools/chrome-devtools-mcp) | `.mcp.json` içinde `@1.15.0` olarak sabit |

**Superpowers kancası incelendi:**
- SessionStart, yalnız kendi `using-superpowers` beceri metnini bağlama ekliyor.
- Ağ çağrısı ya da dosya yazımı yok.

## Durum (kanıtlı)

| Araç | Kurulum | Çalışma testi | Sonuç |
|---|---|---|---|
| **Superpowers** 7.0.2 | Proje kapsamı (`.claude/settings.json`) | `claude plugin list`: `√ enabled`. Beceriler oturum listesinde. | **ÇALIŞIR** |
| **GitHub MCP** (eklenti) | Proje kapsamı | `claude mcp list`: `HTTP 400 … Authorization header is badly formatted` | **ENGELLI: kimlik doğrulama yok.** Depo işlemleri `gh` ve `git` ile çalışıyor; yalnız bu daldaki push yapıldı. |
| **Supabase MCP** 0.1.17 | Proje kapsamı | `claude mcp list`: `! Needs authentication` | **ENGELLI: Supabase hesabı ya da erişim anahtarı yok.** Yerine Supabase CLI 3.5.0 ve gerçek yerel Supabase yığını kullanıldı (`online/`): e2e 7/7, lint ve advisors temiz. |
| **Context7** | Proje kapsamı | `claude mcp list`: `! Needs authentication` | **ENGELLI: OAuth gerekiyor.** |
| **Chrome DevTools MCP** 1.15.0 | Proje kapsamı (`.mcp.json`): headless, isolated, kullanım istatistiği kapalı, kapsayıcıdaki Chromium | [tools/mcp/chrome_devtools_smoke.js](../tools/mcp/chrome_devtools_smoke.js). Testin adımları: stdio `initialize`, 33 araç, `navigate_page`, `evaluate_script` → `"KM \| Kirik Muhur MCP"`. Sonuç: `SONUC GECTI`. | **ÇALIŞIR** (doğrudan stdio testi). Oturuma yüklenmesi için `.mcp.json` onayı gerekir. `claude mcp list` bunu `Pending approval` olarak gösteriyor; onay kullanıcı arayüzünden verilir. |
| Playwright (Node ve Python) | Kapsayıcıda hazır; Python `playwright` pip ile kuruldu | V26 test seti 4 genişlikte 34/34; 16 V25 regresyon testi | **ÇALIŞIR** |
| Supabase CLI 3.5.0 | `online/` devDependency olarak | `supabase start`, `db reset`, `db lint`, `db advisors` | **ÇALIŞIR** |
| Docker | Kapsayıcıda `dockerd` elle başlatıldı | Yerel Supabase imajları: [listesi](../qa/A0-Cevrimici-Temel/supabase-yerel-imajlar.txt) | **ÇALIŞIR** (yalnız bu oturumda) |
| claude-code-setup, claude-security, claude-md-management | claude.ai'den eşitlenmiş | `√ loaded` | ÇALIŞIR (yüklü) |
| Fiziksel Android | — | Cihaz erişimi yok | **BEKLİYOR** |

## Engelleri kaldırmak için (kullanıcı kararı)

1. **GitHub, Supabase ve Context7 MCP:** OAuth ya da belirteç gerekir. Bulut oturumunda en güvenli yol:
   - Anahtarlar ortamın "network secrets" ayarına girer.
   - Depoya, HTML'e, ZIP'e ya da günlüklere girmez.
2. **Supabase MCP:**
   - Önce ücretsiz katmanda **ayrı** bir "kirik-muhur-test" projesi açılmalı.
   - MCP yalnız o projeye ve tercihen salt okunur (`read_only=true`, `project_ref=<test>`) bağlanmalı.
   - Arena Forge Pro ve Forge Studio projelerine bu oturumda hiç dokunulmadı.

Not: Bir dosyanın bulunması, aracın çalıştığını kanıtlamaz. "ÇALIŞIR" yalnız yukarıdaki test komutu geçtiyse yazıldı.
