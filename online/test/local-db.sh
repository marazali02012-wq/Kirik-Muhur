#!/usr/bin/env bash
# Yerel, geçici PostgreSQL kümesi kurar; Supabase emülasyonu + migration + test tohumu uygular.
# Kullanım: test/local-db.sh start|stop|reset   (PGHOST/PGPORT değerlerini yazdırır)
# Bu YEREL EMÜLASYONDUR; A0 kabulü için gerçek Supabase test projesi gerekir.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
PGBIN="${PGBIN:-$(ls -d /usr/lib/postgresql/*/bin 2>/dev/null | sort -V | tail -1)}"
DATA="${KM_PGDATA:-/tmp/km-online-pg}"
PORT="${KM_PGPORT:-54329}"
RUN_AS=()
if [ "$(id -u)" = 0 ]; then RUN_AS=(runuser -u postgres --); fi

start() {
  if [ ! -s "$DATA/PG_VERSION" ]; then
    mkdir -p "$DATA"; [ "$(id -u)" = 0 ] && chown postgres "$DATA"
    "${RUN_AS[@]}" "$PGBIN/initdb" -D "$DATA" -U postgres -A trust >/dev/null
  fi
  if ! "${RUN_AS[@]}" "$PGBIN/pg_ctl" -D "$DATA" status >/dev/null 2>&1; then
    "${RUN_AS[@]}" "$PGBIN/pg_ctl" -D "$DATA" -o "-p $PORT -k /tmp -c listen_addresses=''" -l "$DATA/log.txt" -w start >/dev/null
  fi
}
apply() {
  local psql=(psql -h /tmp -p "$PORT" -U postgres -v ON_ERROR_STOP=1 -q)
  "${psql[@]}" -d postgres -c "drop database if exists km_test" -c "create database km_test"
  for f in "$HERE/db/local/00_supabase_auth_stub.sql" "$HERE"/db/migrations/[0-9]*[0-9]_*.sql "$HERE/db/local/10_seed_test.sql"; do
    case "$f" in *.down.sql) continue;; esac
    "${psql[@]}" -d km_test -f "$f"
  done
}
case "${1:-reset}" in
  start) start;;
  stop) "${RUN_AS[@]}" "$PGBIN/pg_ctl" -D "$DATA" -m fast stop >/dev/null || true;;
  reset) start; apply;;
esac
echo "PGHOST=/tmp PGPORT=$PORT PGDATABASE=km_test PGUSER=postgres"
