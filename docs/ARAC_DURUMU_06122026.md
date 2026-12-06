# Claude Code araç envanteri — 06.12.2026 (bulut oturumu)

Komut: `docs/KOMUT_TUM_SISTEMLER_ONLINE_06122026/07_CLAUDE_ARAC_KURULUM_KOMUTU.md`.
Ortam: Claude Code 2.1.337, uzak (bulut) kapsayıcı; `/plugin` menüsü yok, `claude plugin` CLI var. Kapsayıcı geçicidir: kullanıcı kapsamına kurulan eklenti oturum bitince kaybolur.

| Araç | Durum | Kanıt / not |
|---|---|---|
| Replica v1.0 (11 komut) | KURULU | `.claude/skills/replica-*` bu oturumda yüklendi (oturum skill listesinde 11 komut). Yeniden kurulmadı. |
| claude-code-setup | ÇALIŞIR (yüklü) | `claude plugin list`: claude.ai'den eşitlenmiş, `√ loaded`. |
| claude-security (Security Guidance karşılığı değil; tarama/inceleme) | ÇALIŞIR (yüklü) | `claude plugin list`, 0.13.1. Bu turda tarama çalıştırılmadı. |
| claude-md-management | ÇALIŞIR (yüklü) | eşitlenmiş. |
| Playwright | ÇALIŞIR (eklenti değil) | Kapsayıcıda Playwright 1.63 + Chromium hazır (`npx playwright --version`). Bu turda oyun UI testi çalıştırılmadı. |
| Superpowers, GitHub, Supabase, Security Guidance, Code Review (eklenti), Context7, Chrome DevTools MCP | KURULMADI | Proje kapsamına kurulum, `.claude/settings.json` ile üçüncü taraf kodunu gelecekteki her oturumda otomatik yükler; komut "kaynağı incele, sürüme sabitle" diyor. Bu turda öncelik A0 oyun altyapısıydı; inceleme + sürüm sabitleme ayrı turda. Supabase MCP için ayrıca erişim/anahtar gerekir (yok). |
| GitHub erişimi | ÇALIŞIR | `git push` ile yalnız `claude/new-session-5q0boy` dalı. Ana dal/merge/force push yok. |
| Supabase | ENGELLI | Proje erişimi ve anahtar yok. Yerine yerel PostgreSQL 16 + Supabase rol emülasyonu (bkz. `online/`). |
| Fiziksel Android | ENGELLI | Cihaz erişimi yok → FIZIKSEL_ONAY_BEKLIYOR. |
| Claude Code modları (blast-radius vb.) | KURULMADI | İsteğe bağlı; gerek görülmedi. |
| /km-red-team, /km-qa, /km-online, /km-checkpoint | KURULMADI | Özel skill; mevcut skill'ler ve `online/` testleri yeterli görüldü. |

Not: Dosyanın bulunması çalıştığını kanıtlamaz; "ÇALIŞIR (yüklü)" yalnız CLI'nin `loaded` bildirdiği anlamına gelir.
