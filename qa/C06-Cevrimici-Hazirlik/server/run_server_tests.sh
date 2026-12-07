#!/usr/bin/env bash
# C06 sunucu adayı: RED (aday yok) → GREEN (aday uygulanmış) → mevcut online test paketi aday ile → geri alma (down) ve yeniden RED.
# Yerel PostgreSQL 16 emülasyonu (online/test/local-db.sh). Gerçek Supabase/bulut DEĞİL; A0 kabulü için gerçek test projesi gerekir.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; ON="$HERE/../../../online"; export PGHOST=/tmp PGPORT=54329 PGDATABASE=km_test PGUSER=postgres NODE_PATH="$ON/node_modules"
P=(psql -h /tmp -p 54329 -U postgres -d km_test -v ON_ERROR_STOP=1 -q)
T() { node --test --test-concurrency=1 "$HERE/c06_server.test.js" 2>&1 | grep -E "^(not ok|ok) |^# (pass|fail)"; }
echo "### RED: 0001–0008, aday yok"; bash "$ON/test/local-db.sh" reset >/dev/null 2>&1; T
echo "### GREEN: aday uygulandı"; bash "$ON/test/local-db.sh" reset >/dev/null 2>&1; "${P[@]}" -f "$HERE/c06_yoldas_ekonomi.sql"; T; G=${PIPESTATUS[0]}
echo "### REGRESYON: mevcut online/test/*.test.js aday ile"; bash "$ON/test/local-db.sh" reset >/dev/null 2>&1; "${P[@]}" -f "$HERE/c06_yoldas_ekonomi.sql"
(cd "$ON" && node --test --test-concurrency=1 test/*.test.js 2>&1 | grep -E "^not ok|^# (tests|pass|fail)"); R=${PIPESTATUS[0]}
echo "### GERİ ALMA: down + testlerin tekrar başarısız olması; 0001–0008 nesneleri yerinde"; "${P[@]}" -f "$HERE/c06_yoldas_ekonomi.down.sql"
T | grep -E "^# (pass|fail)"; "${P[@]}" -At -c "select count(*) from pg_class where relname in ('km_loot_log','km_boss_fight','km_wallet','km_receipt')"
echo "GREEN_EXIT=$G REGRESSION_EXIT=$R"
