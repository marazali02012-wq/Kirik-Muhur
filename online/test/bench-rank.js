// N14 — YEREL ölçüm (gerçek servis değil): V29 seviye sıralaması ölçeği.
// 1k / 10k / 50k karakter toplu eklenir; km_rank_level (ilk 100), km_rank_level_me ve sezon kapatma süresi ölçülür.
// Kullanım: test/local-db.sh reset && node test/bench-rank.js   (sonuç: ../qa/V29-XP-Siralama/bench-rank.jsonl)
'use strict';
const fs = require('node:fs'), path = require('node:path');
const { Pool } = require('pg');
const pool = new Pool({ host: '/tmp', port: 54329, database: 'km_test', user: 'postgres', max: 4 });
const OUT = path.join(__dirname, '..', '..', 'qa', 'V29-XP-Siralama', 'bench-rank.jsonl');

async function asUser(uid, sql, args) {
  const c = await pool.connect();
  try {
    await c.query('begin'); await c.query('set local role authenticated');
    await c.query(`select set_config('request.jwt.claims', $1, true)`, [JSON.stringify({ sub: uid })]);
    const r = (await c.query(sql, args)).rows[0].r; await c.query('commit'); return r;
  } catch (e) { await c.query('rollback'); throw e; } finally { c.release(); }
}
const ms = async (f, n = 5) => { const a = []; for (let i = 0; i < n; i++) { const s = process.hrtime.bigint(); await f(); a.push(Number(process.hrtime.bigint() - s) / 1e6); } a.sort((x, y) => x - y); return +a[Math.floor(n / 2)].toFixed(1); };

async function grow(total) {
  const have = +(await pool.query('select count(*) n from public.km_character')).rows[0].n;
  const add = total - have; if (add <= 0) return;
  await pool.query(`with u as (insert into auth.users(id) select gen_random_uuid() from generate_series(1, $1) returning id),
      a as (insert into public.km_account(user_id) select id from u returning user_id)
    insert into public.km_character(user_id, slot, name, class, gender, born_day, content_version, level, xp)
    select user_id, 1, 'B' || substr(md5(user_id::text), 1, 8), 'guardian', 'f', 20000,
           (select id from public.km_content_version where active), 1 + floor(random() * 499)::int, floor(random() * 1000)::bigint
      from a`, [add]);
  await pool.query('analyze');
}

(async () => {
  const lines = [];
  const me = (await pool.query(`select c.user_id, c.id from public.km_character c limit 1`)).rows[0];
  for (const n of [1000, 10000, 50000]) {
    await grow(n);
    const row = (await pool.query('select user_id, id from public.km_character order by random() limit 1')).rows[0];
    const top = await ms(() => asUser(row.user_id, 'select public.km_rank_level(100) r', []));
    const mine = await ms(() => asUser(row.user_id, 'select public.km_rank_level_me($1) r', [row.id]));
    const sid = 'bench-' + n + '-' + Date.now();
    await pool.query(`select km_private.rank_season_open($1, 'opening', now() - interval '2 days', now() - interval '1 second', 100)`, [sid]);
    const s = process.hrtime.bigint(); await pool.query('select km_private.rank_close($1)', [sid]);
    const close = +(Number(process.hrtime.bigint() - s) / 1e6).toFixed(1);
    const l = { characters: n, rank_top100_p50_ms: top, rank_me_p50_ms: mine, opening_close_ms: close, note: 'yerel PG, tek bağlantı, medyan/5' };
    console.log(JSON.stringify(l)); lines.push(JSON.stringify(l));
  }
  fs.writeFileSync(OUT, lines.join('\n') + '\n'); void me; await pool.end();
})().catch((e) => { console.error(e); process.exit(1); });
