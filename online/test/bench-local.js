// N14 — YEREL ölçüm (gerçek servis değil). 2/10/50 sanal kullanıcı; her biri karakter açar, görev 1-2 teslim eder,
// XP Zindanı rezerve eder ve yenilgiyle kapatır. Kullanım: test/local-db.sh reset && node test/bench-local.js
'use strict';
const crypto = require('node:crypto');
const { Pool } = require('pg');
const pool = new Pool({ host: '/tmp', port: 54329, database: 'km_test', user: 'postgres', max: 50 });

async function rpc(uid, fn, args) {
  const c = await pool.connect();
  try {
    await c.query('begin'); await c.query('set local role authenticated');
    await c.query(`select set_config('request.jwt.claims', $1, true)`, [JSON.stringify({ sub: uid })]);
    const r = (await c.query(`select public.${fn}(${args.map((_, i) => `$${i + 1}`).join(',')}) r`, args)).rows[0].r;
    await c.query('commit'); return r;
  } catch (e) { await c.query('rollback'); throw e; } finally { c.release(); }
}
const k = () => 'b-' + crypto.randomUUID();
const pct = (a, p) => a[Math.min(a.length - 1, Math.floor(a.length * p))];

async function player(lat) {
  const uid = crypto.randomUUID();
  await pool.query('insert into auth.users(id) values ($1)', [uid]);
  const t = async (fn, args) => { const s = process.hrtime.bigint(); const r = await rpc(uid, fn, args); lat.push(Number(process.hrtime.bigint() - s) / 1e6); return r; };
  const ch = (await t('km_create_character', [1, 'Bench', 'savasci', 'erkek', k()])).character_id;
  await t('km_claim_mission', [ch, 1, k()]);
  await t('km_claim_mission', [ch, 2, k()]);
  const run = await t('km_run_reserve', [ch, 'xp_zindan', 1, k()]);
  await t('km_run_finish', [run.run_id, 'defeat', 3, k()]);
}

(async () => {
  const before = Number((await pool.query(`select pg_database_size('km_test') s`)).rows[0].s);
  for (const n of [2, 10, 50]) {
    const lat = []; const s = Date.now(); let err = 0;
    await Promise.all(Array.from({ length: n }, () => player(lat).catch(() => err++)));
    const ms = Date.now() - s; lat.sort((a, b) => a - b);
    console.log(JSON.stringify({ users: n, rpc_calls: lat.length, errors: err, wall_ms: ms, rpc_per_s: +(lat.length / ms * 1000).toFixed(1),
      p50_ms: +pct(lat, 0.5).toFixed(2), p95_ms: +pct(lat, 0.95).toFixed(2), max_ms: +lat[lat.length - 1].toFixed(2) }));
  }
  const rows = (await pool.query(`select (select count(*) from public.km_character) ch, (select count(*) from public.km_ledger) led, (select count(*) from public.km_receipt) rec`)).rows[0];
  const after = Number((await pool.query(`select pg_database_size('km_test') s`)).rows[0].s);
  const per = (await pool.query(`select sum(pg_column_size(t.*))::int b from public.km_receipt t`)).rows[0].b;
  console.log(JSON.stringify({ characters: +rows.ch, ledger_rows: +rows.led, receipts: +rows.rec, db_growth_bytes: after - before,
    receipt_bytes_per_player: Math.round(per / Math.max(1, +rows.ch)) }));
  await pool.end();
})();
