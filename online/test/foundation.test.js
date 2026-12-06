// A0 temel — yerel PostgreSQL üzerinde gerçek veritabanı testleri (RLS, yetki, idempotency, yarış, atomiklik).
// Çalıştırma: npm test   (test/local-db.sh reset önce çalışır)
// Not: Bu testler Supabase emülasyonu üzerinde çalışır; gerçek Supabase/iki cihaz kabulü DEĞİLDİR.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { pool, idem, owner, as, rpc, newUser, newChar, setClock, rejects } = require('./helpers');

test.after(async () => { await setClock(0); await pool.end(); });

test('N05 yetki denetimi: tüm km tablolarında RLS açık, istemciye yazma yetkisi yok, definer fonksiyonlarda sabit search_path', async () => {
  const t = await owner(`select c.relname, c.relrowsecurity,
      has_table_privilege('authenticated', c.oid, 'INSERT') ins, has_table_privilege('authenticated', c.oid, 'UPDATE') upd,
      has_table_privilege('authenticated', c.oid, 'DELETE') del, has_table_privilege('anon', c.oid, 'SELECT') anon_sel
    from pg_class c join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public' and c.relname like 'km\\_%' and c.relkind = 'r'`);
  // 0001–0003: 13 tablo; 0004 (boss): +8 tablo; 0005 (V29 sıralama): +3. Yeni tablo eklenince bu liste bilinçli güncellenir.
  assert.equal(t.rows.length, 26);                                              // +2: km_gear_fragment, km_loot_pity (0007)
  for (const n of ['km_gear_fragment', 'km_loot_pity']) assert.ok(t.rows.some((r) => r.relname === n), n);
  for (const n of ['km_rank_season', 'km_rank_snapshot', 'km_rank_claim']) assert.ok(t.rows.some((r) => r.relname === n), n);
  for (const n of ['km_boss_region', 'km_boss_catalog', 'km_boss_loot', 'km_vip_entitlement', 'km_boss_admission',
    'km_boss_spawn', 'km_boss_fight', 'km_loot_log']) assert.ok(t.rows.some((r) => r.relname === n), n);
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
  await rejects(rpc(null, 'km_create_character', [1, 'Ad', 'guardian', 'm', idem()]), /KM_AUTH/);
});

test('N05 kullanıcı A/B izolasyonu (RLS + RPC sahiplik)', async () => {
  const A = await newUser(), B = await newUser();
  const ca = await newChar(A);
  assert.equal((await as(B, 'select * from public.km_character where id = $1', [ca])).rows.length, 0);
  assert.equal((await as(B, 'select * from public.km_wallet where character_id = $1', [ca])).rows.length, 0);
  assert.equal((await as(A, 'select * from public.km_wallet where character_id = $1', [ca])).rows.length, 1);
  await rejects(rpc(B, 'km_claim_mission', [ca, 1, idem()]), /KM_FORBIDDEN/);
  await rejects(rpc(B, 'km_save_profile', [ca, 1, {}, 1]), /KM_FORBIDDEN/);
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
  assert.deepEqual([r1.progress.level, r1.progress.xp, r1.gold, r1.item_location], [3, 500 - 95 - 194, 100, 'bag']); // V29 eğrisi: Sv1→2 95, Sv2→3 194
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

test('N06/X03 V29: günlük seviye sınırı yok, banka/kırpma yok; saat geri alınsa da seviye düşmez', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  const born = (await owner('select born_day from public.km_character where id = $1', [ca])).rows[0].born_day;
  const r = await rpc(A, 'km_claim_mission', [ca, 4, idem()]);
  assert.equal(r.progress.cap, 500);
  assert.equal(Number(r.progress.bank_xp), 0);
  assert.equal(Number(r.progress.clipped), 0);
  // Görev 4 ödülü V26'da Sv20 günlük sınırında kırpılıyordu; V29'da tamamı seviyeye işlenir.
  assert.ok(r.progress.level > 20, `seviye ${r.progress.level}`);
  const need = (await owner(`select km_private.level_need(l)::bigint n from generate_series(1, $1::int - 1) l`, [r.progress.level])).rows
    .reduce((a, x) => a + Number(x.n), 0);
  const led = (await owner(`select coalesce(sum(delta), 0)::bigint s from public.km_ledger where character_id = $1 and kind = 'xp'`, [ca])).rows[0].s;
  assert.equal(need + Number(r.progress.xp), Number(led), 'defterdeki XP = eğri toplamı + kalan');
  await setClock(-86400 * 3);
  const g = await rpc(A, 'km_claim_mission', [ca, 1, idem()]);
  assert.ok(g.progress.level >= r.progress.level);
  const c = (await owner('select born_day from public.km_character where id = $1', [ca])).rows[0];
  assert.equal(c.born_day, born);
  await setClock(0);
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
  await rejects(rpc(A, 'km_create_character', [2, '<script>', 'guardian', 'm', idem()]), /check constraint/);
  await rejects(rpc(A, 'km_create_character', [4, 'Ad', 'guardian', 'm', idem()]), /check constraint/);
  await rejects(rpc(A, 'km_create_character', [2, 'Ad', 'savasci', 'm', idem()]), /check constraint/);
  await rejects(rpc(A, 'km_create_character', [1, 'İkinci', 'scout', 'm', idem()]), /KM_CONFLICT/);
  await rejects(rpc(A, 'km_claim_mission', [ca, 1, 'kısa']), /idempotency/);
  let rate = null;
  for (let i = 0; i < 70 && !rate; i++) {
    try { await rpc(A, 'km_save_profile', [ca, 999, {}, 1]); } catch (e) { rate = e; }
  }
  assert.ok(rate && /KM_RATE/.test(rate.message), 'hız sınırı devreye girmeli');
});
