#!/usr/bin/env bash
# C07 lonca sunucu adayı: RED (yalnız 0001–0008 + C06) → GREEN (+C07) → mevcut online test paketi + C06 + C07 → geri alma (down).
# Yerel PostgreSQL 16 emülasyonu (online/test/local-db.sh). Gerçek Supabase/bulut DEĞİL.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; ON="$HERE/../../../online"; C06="$HERE/../../C06-Cevrimici-Hazirlik/server/c06_yoldas_ekonomi.sql"
export PGOPTIONS="-c client_min_messages=warning" PGHOST=/tmp PGPORT=54329 PGDATABASE=km_test PGUSER=postgres NODE_PATH="$ON/node_modules"
P=(psql -h /tmp -p 54329 -U postgres -d km_test -v ON_ERROR_STOP=1 -q)
T() { node --test --test-concurrency=1 "$HERE/c07_server.test.js" 2>&1 | grep -E "^(not ok|ok) |^# (pass|fail)"; }
echo "### RED: 0001–0008 + C06, C07 yok"; bash "$ON/test/local-db.sh" reset >/dev/null 2>&1; "${P[@]}" -f "$C06"; T
echo "### GREEN: C07 uygulandı"; bash "$ON/test/local-db.sh" reset >/dev/null 2>&1; "${P[@]}" -f "$C06" -f "$HERE/c07_lonca.sql"; T | tee /tmp/c07_green.txt; G=$(grep -c "^not ok" /tmp/c07_green.txt)
echo "### REGRESYON: mevcut online/test/*.test.js + C06 + C07"; bash "$ON/test/local-db.sh" reset >/dev/null 2>&1; "${P[@]}" -f "$C06" -f "$HERE/c07_lonca.sql"
(cd "$ON" && node --test --test-concurrency=1 test/*.test.js 2>&1 | grep -E "^not ok|^# (tests|pass|fail)"); R=${PIPESTATUS[0]}
echo "### GERİ ALMA: C07 down; C06 nesneleri yerinde; testler tekrar başarısız"; "${P[@]}" -f "$HERE/c07_lonca.down.sql"
T | grep -E "^# (pass|fail)"; "${P[@]}" -At -c "select count(*) from pg_class where relname in ('km_comp_item','km_comp_state','km_loot_log','km_wallet')"
echo "GREEN_FAILS=$G REGRESSION_EXIT=$R"
