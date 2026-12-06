// A0 temel — yerel PostgreSQL üzerinde gerçek veritabanı testleri (RLS, yetki, idempotency, yarış, atomiklik).
// Çalıştırma: npm test   (test/local-db.sh reset önce çalışır)
// Not: Bu testler Supabase emülasyonu üzerinde çalışır; gerçek Supabase/iki cihaz kabulü DEĞİLDİR.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const { Pool } = require('pg');

const pool = new Pool({ host: process.env.PGHOST || '/tmp', port: +(process.env.PGPORT || 54329),
  database: process.env.PGDATABASE || 'km_test', user: 'postgres', max: 12 });

const idem = (p = 'k') => `${p}-${crypto.randomUUID()}`;
const owner = (sql, args = []) => pool.query(sql, args);

// Supabase'deki PostgREST gibi: rol = authenticated, JWT sub = kullanıcı.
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
const rpc = async (uid, fn, args) => {
  const ph = args.map((_, i) => `$${i + 1}`).join(',');
  return (await as(uid, `select public.${fn}(${ph}) as r`, args)).rows[0].r;
};
async function newUser() {
  const id = crypto.randomUUID();
  await owner('insert into auth.users(id, email) values ($1, $2)', [id, `${id}@test.local`]);
  return id;
}
let slotSeq = 0;
async function newChar(uid, slot = 1) {
  const r = await rpc(uid, 'km_create_character', [slot, 'Kahraman' + (++slotSeq % 100), 'savasci', 'kadin', idem('c')]);
  return r.character_id;
}
const setClock = (s) => owner(`insert into km_private.clock(id, offset_s) values (true, $1)
  on conflict (id) do update set offset_s = excluded.offset_s`, [s]);
const rejects = (p, re) => assert.rejects(p, (e) => { assert.match(e.message, re); return true; });

test.after(async () => { await setClock(0); await pool.end(); });

test('N05 yetki denetimi: tüm km tablolarında RLS açık, istemciye yazma yetkisi yok, definer fonksiyonlarda sabit search_path', async () => {
  const t = await owner(`select c.relname, c.relrowsecurity,
      has_table_privilege('authenticated', c.oid, 'INSERT') ins, has_table_privilege('authenticated', c.oid, 'UPDATE') upd,
      has_table_privilege('authenticated', c.oid, 'DELETE') del, has_table_privilege('anon', c.oid, 'SELECT') anon_sel
    from pg_class c join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public' and c.relname like 'km\\_%' and c.relkind = 'r'`);
  assert.equal(t.rows.length, 11);
  for (const r of t.rows) {
    assert.equal(r.relrowsecurity, true, `${r.relname} RLS`);
    assert.deepEqual([r.ins, r.upd, r.del, r.anon_sel], [false, false, false, false], r.relname);
  }
  const f = await owner(`select p.proname, p.proconfig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
    where p.prosecdef and n.nspname in ('public','km_private')`);
  assert.ok(f.rows.length >= 15);
  for (const r of f.rows) assert.ok((r.proconfig || []).includes('search_path=""'), `${r.proname} search_path`);
  const ex = await owner(`select p.proname, has_function_privilege('authenticated', p.oid, 'EXECUTE') a,
      has_function_privilege('anon', p.oid, 'EXECUTE') an
    from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'km_private'`);
  for (const r of ex.rows) assert.deepEqual([r.a, r.an], [false, false], r.proname);
});

test('N03/N05 oturumsuz ve anon erişim reddedilir', async () => {
  await rejects(as(null, `select public.km_server_time()`, [], 'anon'), /permission denied/);
  await rejects(rpc(null, 'km_create_character', [1, 'Ad', 'savasci', 'erkek', idem()]), /KM_AUTH/);
});

test('N05 kullanıcı A/B izolasyonu (RLS + RPC sahiplik)', async () => {
  const A = await newUser(), B = await newUser();
  const ca = await newChar(A);
  assert.equal((await as(B, 'select * from public.km_character where id = $1', [ca])).rows.length, 0);
  assert.equal((await as(B, 'select * from public.km_wallet where character_id = $1', [ca])).rows.length, 0);
  assert.equal((await as(A, 'select * from public.km_wallet where character_id = $1', [ca])).rows.length, 1);
  await rejects(rpc(B, 'km_claim_mission', [ca, 1, idem()]), /KM_FORBIDDEN/);
  await rejects(rpc(B, 'km_save_profile', [ca, 1, {}]), /KM_FORBIDDEN/);
  await rejects(rpc(B, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]), /KM_FORBIDDEN/);
  // Değiştirilmiş kimlik: B, JWT'de A'nın kimliğini taşımıyorsa A'nın verisi görünmez — sub sunucudan gelir.
  assert.equal((await as(B, 'select count(*)::int n from public.km_ledger')).rows[0].n, 0);
});

test('N05/K09 doğrudan wallet/XP/eşya yazma ve özel fonksiyon çağrısı reddedilir', async () => {
  const A = await newUser(); const ca = await newChar(A);
  await rejects(as(A, 'update public.km_wallet set gold = 999999 where character_id = $1', [ca]), /permission denied/);
  await rejects(as(A, 'update public.km_character set level = 500 where id = $1', [ca]), /permission denied/);
  await rejects(as(A, `insert into public.km_item(character_id, code, location) values ($1, 'x', 'bag')`, [ca]), /permission denied/);
  await rejects(as(A, `select km_private.apply_xp($1, 999999, gen_random_uuid())`, [ca]), /permission denied/);
  await rejects(as(A, `update km_private.clock set offset_s = 99999`), /permission denied/);
  // Negatif bakiye veritabanı kısıtıyla da imkânsız.
  await rejects(owner('update public.km_wallet set gold = -1 where character_id = $1', [ca]), /check constraint/);
});

test('N09 görev teslimi: sunucu ödülü, tek makbuz, tekrar paket aynı makbuz, ikinci teslim reddi', async () => {
  const A = await newUser(); const ca = await newChar(A);
  const k = idem('m');
  const r1 = await rpc(A, 'km_claim_mission', [ca, 1, k]);
  assert.equal(r1.ok, true);
  assert.deepEqual([r1.progress.level, r1.progress.xp, r1.gold, r1.item_location], [3, 215, 100, 'bag']);
  const r2 = await rpc(A, 'km_claim_mission', [ca, 1, k]);
  assert.equal(r2.receipt, r1.receipt); assert.equal(r2.replayed, true);
  await rejects(rpc(A, 'km_claim_mission', [ca, 1, idem()]), /KM_ALREADY/);
  await rejects(rpc(A, 'km_claim_mission', [ca, 2, k]), /KM_IDEM_CONFLICT/);
  const w = (await as(A, 'select gold from public.km_wallet where character_id = $1', [ca])).rows[0];
  assert.equal(Number(w.gold), 100);
  const n = (await as(A, `select count(*)::int n from public.km_item where character_id = $1`, [ca])).rows[0].n;
  assert.equal(n, 1);
});

test('N09 görev kapıları: önceki görev ve seviye şartı', async () => {
  const A = await newUser(); const ca = await newChar(A);
  await rejects(rpc(A, 'km_claim_mission', [ca, 2, idem()]), /KM_LOCKED/);
  await rejects(rpc(A, 'km_claim_mission', [ca, 999, idem()]), /KM_INPUT/);
  await rpc(A, 'km_claim_mission', [ca, 1, idem()]);
  await rpc(A, 'km_claim_mission', [ca, 2, idem()]);
  await rejects(rpc(A, 'km_claim_mission', [ca, 3, idem()]), /KM_LOCKED: seviye/);
});

test('N08/N13 yarış: aynı görev için 6 eşzamanlı farklı istek → tam 1 ödül', async () => {
  const A = await newUser(); const ca = await newChar(A);
  const res = await Promise.allSettled(Array.from({ length: 6 }, () => rpc(A, 'km_claim_mission', [ca, 1, idem()])));
  assert.equal(res.filter((r) => r.status === 'fulfilled').length, 1);
  for (const r of res.filter((r) => r.status === 'rejected')) assert.match(r.reason.message, /KM_ALREADY/);
  const g = (await owner('select gold from public.km_wallet where character_id = $1', [ca])).rows[0].gold;
  assert.equal(Number(g), 100);
});

test('N08/N13 yarış: aynı idempotency anahtarıyla 6 eşzamanlı istek → aynı makbuz, tek ödül', async () => {
  const A = await newUser(); const ca = await newChar(A); const k = idem('same');
  const res = await Promise.all(Array.from({ length: 6 }, () => rpc(A, 'km_claim_mission', [ca, 1, k])));
  assert.equal(new Set(res.map((r) => r.receipt)).size, 1);
  const l = await owner(`select count(*)::int n from public.km_ledger where character_id = $1 and kind = 'gold'`, [ca]);
  assert.equal(l.rows[0].n, 1);
});

test('N09/K04 atomiklik: ödülün ortasında hata → kısmi XP/altın/makbuz kalmaz', async () => {
  const A = await newUser(); const ca = await newChar(A);
  await owner(`create or replace function public.km_test_fail() returns trigger language plpgsql as $$ begin raise exception 'enjekte hata'; end $$`);
  await owner(`create trigger km_test_fail before insert on public.km_item for each row execute function public.km_test_fail()`);
  try { await rejects(rpc(A, 'km_claim_mission', [ca, 1, idem()]), /enjekte hata/); }
  finally { await owner('drop trigger km_test_fail on public.km_item'); await owner('drop function public.km_test_fail()'); }
  const c = (await owner('select level, xp from public.km_character where id = $1', [ca])).rows[0];
  assert.deepEqual([c.level, Number(c.xp)], [1, 0]);
  assert.equal(Number((await owner('select gold from public.km_wallet where character_id = $1', [ca])).rows[0].gold), 0);
  assert.equal((await owner('select count(*)::int n from public.km_receipt where character_id = $1 and op = $2', [ca, 'claim_mission'])).rows[0].n, 0);
  assert.equal((await rpc(A, 'km_claim_mission', [ca, 1, idem()])).ok, true); // sonra normal teslim çalışır
});

test('N06/X03 günlük seviye sınırı + XP bankası (V26 taslak değerleri) ve gün geçişi', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  const born = (await owner('select born_day from public.km_character where id = $1', [ca])).rows[0].born_day;
  const r = await rpc(A, 'km_claim_mission', [ca, 4, idem()]);
  const bankMax = Array.from({ length: 10 }, (_, i) => 95 * (20 + i)).reduce((a, b) => a + b, 0);
  assert.deepEqual([r.progress.level, r.progress.cap, Number(r.progress.bank_xp), r.progress.xp], [20, 20, bankMax, 95 * 20 - 1]);
  assert.ok(r.progress.clipped > 0);
  // 1 gün sonra: sınır 30; bankadaki XP 0 XP'lik bir işlemle de seviyeye çevrilir.
  await setClock(86400);
  const run = await rpc(A, 'km_run_reserve', [ca, 'xp_arena', 1, idem()]);
  await setClock(86400 + 91);
  const f = await rpc(A, 'km_run_finish', [run.run_id, 'victory', 0, idem()]);
  assert.equal(f.progress.cap, 30);
  assert.ok(f.progress.level > 20 && f.progress.level <= 30, `seviye ${f.progress.level}`);
  const c = (await owner('select born_day, level from public.km_character where id = $1', [ca])).rows[0];
  assert.equal(c.born_day, born); // doğum günü değişmez
  // Saat geri alınsa bile seviye düşmez.
  await setClock(0);
  const g = await rpc(A, 'km_claim_mission', [ca, 1, idem()]);
  assert.ok(g.progress.level >= c.level);
  await setClock(0);
});

test('N10/X05 XP Zindanı: rezervasyon, tek aktif koşu, erken zafer reddi, öldürme sınırı, tek ödül, günlük hak', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  const k = idem('rz');
  const r = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, k]);
  assert.equal(r.entries_left, 1);
  assert.equal((await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, k])).run_id, r.run_id); // tekrar paket
  await rejects(rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]), /KM_CONFLICT/);
  await rejects(rpc(A, 'km_run_finish', [r.run_id, 'victory', 10, idem()]), /KM_EARLY/);
  await setClock(150);
  const fk = idem('fz');
  const f = await rpc(A, 'km_run_finish', [r.run_id, 'victory', 99999, fk]);
  assert.deepEqual([f.kills_accepted, Number(f.xp_added), Number(f.gold_added)], [100, 5000, 20]);
  assert.equal((await rpc(A, 'km_run_finish', [r.run_id, 'victory', 99999, fk])).receipt, f.receipt);
  await rejects(rpc(A, 'km_run_finish', [r.run_id, 'victory', 1, idem()]), /KM_ALREADY/);
  // 2. hak: yenilgi = 0 ödül
  const r2 = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  const d = await rpc(A, 'km_run_finish', [r2.run_id, 'defeat', 50, idem()]);
  assert.deepEqual([Number(d.xp_added), Number(d.gold_added)], [0, 0]);
  await rejects(rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]), /KM_NO_ENTRY/);
  // TSİ 00:00 sonrası hak yenilenir
  await setClock(86400);
  assert.equal((await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()])).entries_left, 1);
  await setClock(0);
});

test('N10/N11 süresi geçen koşu ödülsüz kapanır; başkasının koşusu bitirilemez', async () => {
  await setClock(0);
  const A = await newUser(), B = await newUser(); const ca = await newChar(A); await newChar(B);
  const r = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  await rejects(rpc(B, 'km_run_finish', [r.run_id, 'victory', 1, idem()]), /KM_FORBIDDEN/);
  await setClock(150 + 121);
  await rejects(rpc(A, 'km_run_finish', [r.run_id, 'victory', 1, idem()]), /KM_EXPIRED/);
  const s = (await owner('select status from public.km_run where id = $1', [r.run_id])).rows[0].status;
  assert.equal(s, 'active'); // hata transaction'ı geri aldı; bir sonraki rezervasyon onu 'expired' yapar
  const r2 = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  assert.ok(r2.run_id);
  assert.equal((await owner('select status from public.km_run where id = $1', [r.run_id])).rows[0].status, 'expired');
  await setClock(0);
});

test('N08 iki cihaz profil senkronu: eski revizyon reddi, yetkili alan yazılamaz', async () => {
  const A = await newUser(); const ca = await newChar(A);
  const ok = await rpc(A, 'km_save_profile', [ca, 1, { ses: 0.5 }]);
  assert.deepEqual(ok, { ok: true, revision: 2 });
  const stale = await rpc(A, 'km_save_profile', [ca, 1, { ses: 1 }]); // ikinci cihaz eski revizyonla
  assert.deepEqual(stale, { ok: false, error: 'KM_STALE', revision: 2 });
  await rejects(rpc(A, 'km_save_profile', [ca, 2, { gold: 1e9 }]), /yetkili alan/);
  await rejects(rpc(A, 'km_save_profile', [ca, 2, { a: 'x'.repeat(40000) }]), /çok büyük/);
});

test('N11 makbuz sorgusu: bilinen/bilinmeyen anahtar, başkasının makbuzu görünmez', async () => {
  const A = await newUser(), B = await newUser(); const ca = await newChar(A); const k = idem('q');
  await rpc(A, 'km_claim_mission', [ca, 1, k]);
  assert.equal((await rpc(A, 'km_receipt_lookup', [k])).mission, 1);
  assert.equal((await rpc(A, 'km_receipt_lookup', [idem()])).error, 'KM_UNKNOWN');
  assert.equal((await rpc(B, 'km_receipt_lookup', [k])).error, 'KM_UNKNOWN');
});

test('N05 hız sınırı ve girdi doğrulama', async () => {
  const A = await newUser(); const ca = await newChar(A);
  await rejects(rpc(A, 'km_create_character', [2, '<script>', 'savasci', 'erkek', idem()]), /check constraint/);
  await rejects(rpc(A, 'km_create_character', [4, 'Ad', 'savasci', 'erkek', idem()]), /check constraint/);
  await rejects(rpc(A, 'km_create_character', [1, 'İkinci', 'okcu', 'erkek', idem()]), /KM_CONFLICT/);
  await rejects(rpc(A, 'km_claim_mission', [ca, 1, 'kısa']), /idempotency/);
  let rate = null;
  for (let i = 0; i < 70 && !rate; i++) {
    try { await rpc(A, 'km_save_profile', [ca, 999, {}]); } catch (e) { rate = e; }
  }
  assert.ok(rate && /KM_RATE/.test(rate.message), 'hız sınırı devreye girmeli');
});
