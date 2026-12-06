'use strict';
// Ortak test yardımcıları: yerel PostgreSQL'e postgres olarak bağlanır, istekleri Supabase'deki gibi
// `authenticated` rolü + JWT sub ile çalıştırır.
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const { Pool } = require('pg');

const pool = new Pool({ host: process.env.PGHOST || '/tmp', port: +(process.env.PGPORT || 54329),
  database: process.env.PGDATABASE || 'km_test', user: process.env.PGUSER || 'postgres',
  password: process.env.PGPASSWORD, max: 12 });

const idem = (p = 'k') => `${p}-${crypto.randomUUID()}`;
const owner = (sql, args = []) => pool.query(sql, args);
async function as(uid, sql, args = [], role = 'authenticated') {
  const c = await pool.connect();
  try {
    await c.query('begin');
    await c.query(`set local role ${role}`);
    if (uid) await c.query(`select set_config('request.jwt.claims', $1, true)`, [JSON.stringify({ sub: uid, role })]);
    const r = await c.query(sql, args);
    await c.query('commit');
    return r;
  } catch (e) { await c.query('rollback').catch(() => {}); throw e; } finally { c.release(); }
}
const toArg = (v) => (v !== null && typeof v === 'object' ? JSON.stringify(v) : v);
async function rpc(uid, fn, args) {
  const ph = args.map((_, i) => `$${i + 1}`).join(',');
  return (await as(uid, `select public.${fn}(${ph}) as r`, args.map(toArg))).rows[0].r;
}
async function newUser() {
  const id = crypto.randomUUID();
  await owner('insert into auth.users(id, email) values ($1, $2)', [id, `${id}@test.local`]);
  return id;
}
let seq = 0;
async function newChar(uid, slot = 1, cls = 'guardian', gender = 'f') {
  const r = await rpc(uid, 'km_create_character', [slot, 'Kahraman' + (++seq % 100), cls, gender, idem('c')]);
  return r.character_id;
}
const setClock = (s) => owner(`insert into km_private.clock(id, offset_s) values (true, $1)
  on conflict (id) do update set offset_s = excluded.offset_s`, [Math.round(s)]);
const rejects = (p, re) => assert.rejects(p, (e) => { assert.match(e.message, re); return true; });

// Sunucu kurallarıyla tutarlı (geçerli) XP Zindanı öldürme olayları üretir: her dalga `waveMs` sürer.
function dungeonEvents(untilMs, waveMs = 2000, gap = 300, maxPerWave = 4) {
  const ev = []; let start = 0;
  for (let w = 1; ; w++) {
    const t = start + (typeof waveMs === 'function' ? waveMs(w) : waveMs); if (t > untilMs) break;
    const cnt = Math.min(maxPerWave, w + 1);
    for (let i = 0; i < cnt; i++) ev.push({ w, i, t });
    start = t + gap;
  }
  return ev;
}

module.exports = { pool, idem, owner, as, rpc, newUser, newChar, setClock, rejects, dungeonEvents };
