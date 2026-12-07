#!/usr/bin/env bash
# C01 sunucu adayı: RED (aday yok) → GREEN (aday uygulanmış) → mevcut online test paketi aday ile → geri alma.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; ON="$HERE/../../../online"; export PGHOST=/tmp PGPORT=54329 PGDATABASE=km_test PGUSER=postgres
P=(psql -h /tmp -p 54329 -U postgres -d km_test -v ON_ERROR_STOP=1 -q)
echo "### RED: 0001–0008, aday yok"; bash "$ON/test/local-db.sh" reset >/dev/null
node --test --test-concurrency=1 "$HERE/c01_server.test.js" 2>&1 | grep -E "^(not ok|ok) |^# (pass|fail)"
echo "### GREEN: aday uygulandı"; bash "$ON/test/local-db.sh" reset >/dev/null; "${P[@]}" -f "$HERE/c01_yildiz_siniri.sql"
node --test --test-concurrency=1 "$HERE/c01_server.test.js" 2>&1 | grep -E "^(not ok|ok) |^# (pass|fail)"; G=${PIPESTATUS[0]}
echo "### REGRESYON: mevcut online/test/*.test.js aday ile"; bash "$ON/test/local-db.sh" reset >/dev/null; "${P[@]}" -f "$HERE/c01_yildiz_siniri.sql"
(cd "$ON" && node --test --test-concurrency=1 test/*.test.js 2>&1 | grep -E "^not ok|^# (tests|pass|fail)"); R=${PIPESTATUS[0]}
echo "### GERİ ALMA: down + GREEN testlerin tekrar başarısız olması"; "${P[@]}" -f "$HERE/c01_yildiz_siniri.down.sql"
node --test --test-concurrency=1 "$HERE/c01_server.test.js" 2>&1 | grep -E "^# (pass|fail)"
echo "GREEN_EXIT=$G REGRESSION_EXIT=$R"
