// Migration 0002: sunucu savaş doğrulaması, haftalık sıfırlama, Peri, kayıt aktarımı, tek yazıcı oturum.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { pool, idem, owner, rpc, newUser, newChar, setClock, rejects, dungeonEvents } = require('./helpers');

test.after(async () => { await setClock(0); await pool.end(); });

// Zindan öldürme başı formülü aşağıda (V29). Sunucu tam sayı aritmetiğiyle hesaplar.
// Sunucu kuralına uygun dalga süresi: Sv/sınıf tavanından hızlı değil (hp/dps), en az 1,5 sn + 200 ms pay.
const ATK = { guardian: 18, scout: 16, weaver: 15 };
const legitWave = (lv, cls) => (w) => {
  const dps = (ATK[cls] + (lv - 1) * 3) * 3 * 4 * 1.5, hp = 55 + 19 * w + 13 * lv;
  return Math.max(1500, Math.ceil(hp * 1000 / dps)) + 200;
};
// V29 istemci formülü (tam sayı aritmetiği): floor(Lt·95·8·round(zXP·100) / (1000·K_z)), K = ölçülen tipik zafer öldürmesi.
const KREF = [63, 76, 69, 49];
const jsPerKill = (lv, tierLv, xpMul, diff) => Math.max(1, Math.floor(Math.min(lv, tierLv ?? lv) * 95 * 8 * Math.round(xpMul * 100) / (1000 * KREF[diff - 1])));

test('X05 öldürme başına XP (V29): sunucu formülü 1–500 × 4 zorlukta istemci formülüyle aynı; koşu tavanı yok', async () => {
  const rows = (await owner(`select difficulty, rules from public.km_content_run where code = 'xp_zindan' order by difficulty`)).rows;
  assert.deepEqual((await owner(`select km_private.cfg('xpdungeon')->'kref' k`)).rows[0].k, KREF);
  const diffs = [];
  for (const r of rows) {
    const q = await owner(`select l, km_private.xpd_per_kill($1::jsonb, l, $2)::int v from generate_series(1, 500) l`,
      [JSON.stringify(r.rules), r.difficulty]);
    for (const { l, v } of q.rows) {
      const js = jsPerKill(l, r.rules.tier_lv, r.rules.xp_mul, r.difficulty);
      if (js !== v) diffs.push({ d: r.difficulty, l, js, sql: v });
    }
  }
  assert.deepEqual(diffs, [], 'fark: ' + JSON.stringify(diffs.slice(0, 5)));
  // Kök neden kanıtı: tipik zaferde (K_z öldürme) koşu ≈ V25 koşu ödülü Lt·95·0,8·zXP (±%2 yuvarlama).
  for (const r of rows) {
    const lt = Math.min(150, r.rules.tier_lv ?? 150), K = KREF[r.difficulty - 1];
    const run = K * jsPerKill(lt, r.rules.tier_lv, r.rules.xp_mul, r.difficulty), v25 = lt * 95 * 0.8 * r.rules.xp_mul;
    assert.ok(Math.abs(run - v25) / v25 < 0.02, `zorluk ${r.difficulty}: ${run} vs ${v25}`);
  }
});

test('Savaş doğrulaması: gerçekçi olaylar kabul, sunucu öldürme sayısını kendisi sayar, XP = öldürme × V29 değeri', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  const r = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  assert.equal(r.kind, 'xpdungeon');
  const ev = dungeonEvents(148000, legitWave(1, 'guardian'));
  // Ara kayıtlar gerçek zamanla: 60. sn'de yalnız o ana kadarki olaylar.
  await setClock(60);
  const c1 = await rpc(A, 'km_run_checkpoint', [r.run_id, ev.filter((e) => e.t <= 60000)]);
  assert.equal(c1.rejected_reason, null);
  // Devam: sunucudaki doğrulanmış durum
  const st = await rpc(A, 'km_run_state', [r.run_id]);
  assert.equal(st.kills, c1.kills); assert.equal(st.status, 'active');
  await setClock(150);
  const f = await rpc(A, 'km_run_finish', [r.run_id, 'victory', ev.filter((e) => e.t > 60000), idem()]);
  assert.equal(f.rejected_reason, null);
  assert.equal(f.kills, ev.length);
  assert.equal(Number(f.xp_added), ev.length * jsPerKill(1, 30, 1, 1));
});

test('Savaş doğrulaması: uydurma olaylar reddedilir (çok hızlı, tekrar, dalga atlama, gelecekteki zaman, olmayan düşman)', async () => {
  const cases = [
    ['too_fast', [{ w: 1, i: 0, t: 0 }]],                                     // 87 can / 324 dps ≥ 269 ms
    ['too_fast_wave', [{ w: 1, i: 0, t: 400 }, { w: 1, i: 1, t: 400 }]],    // dalga 1500 ms'den kısa temizlenemez
    ['duplicate', [{ w: 1, i: 0, t: 1600 }, { w: 1, i: 0, t: 1700 }]],
    ['wave_order', [{ w: 2, i: 0, t: 3000 }]],
    ['no_such_enemy', [{ w: 1, i: 5, t: 3000 }]],
    ['future', [{ w: 1, i: 0, t: 40000 }]],                                   // 10. sn'de 40. sn olayı
    ['time_order', [{ w: 1, i: 0, t: 3000 }, { w: 1, i: 1, t: 2000 }]],
    ['format', [{ w: '1', i: 0, t: 1 }]],
    ['format', [{ w: 1.5, i: 0, t: 1 }]],
  ];
  for (const [reason, events] of cases) {
    await setClock(0);
    const A = await newUser(); const ca = await newChar(A);
    const r = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
    await setClock(10);
    const c = await rpc(A, 'km_run_checkpoint', [r.run_id, events]);
    assert.equal(c.rejected_reason, reason, JSON.stringify(events));
  }
  await setClock(0);
});

test('Savaş doğrulaması: 99999 öldürme iddiası → yalnız doğrulanabilen kadar; olay göndermeyen 0 XP alır', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  const r = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  await setClock(150);
  // Aynı anda 99999 olay: liste sınırı (400) aşılır → hiçbiri kabul edilmez.
  const flood = Array.from({ length: 99999 }, (_, k) => ({ w: 1 + Math.floor(k / 4), i: k % 4, t: 1000 + k }));
  const f = await rpc(A, 'km_run_finish', [r.run_id, 'victory', flood, idem()]);
  assert.equal(f.rejected_reason, 'too_many'); assert.equal(f.kills, 0); assert.equal(Number(f.xp_added), 0);
  // Olay listesi yok → 0 öldürme
  await setClock(0);
  const B = await newUser(); const cb = await newChar(B);
  const r2 = await rpc(B, 'km_run_reserve', [cb, 'xp_zindan', 1, idem()]);
  await setClock(150);
  const f2 = await rpc(B, 'km_run_finish', [r2.run_id, 'victory', null, idem()]);
  assert.deepEqual([f2.kills, Number(f2.xp_added)], [0, 0]);
  await setClock(0);
});

test('Savaş doğrulaması: üst sınır seviyeye göre — Sv1 kahraman 150 sn\'de en çok N dalga temizleyebilir', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  const r = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  await setClock(150);
  // Her dalga 100 ms: min_wave_ms (1500) − tolerans (1500) = 0 → dalga başı en az hp/dps ms gerekir.
  const ev = dungeonEvents(149000, 100, 0).slice(0, 400);
  const f = await rpc(A, 'km_run_finish', [r.run_id, 'victory', ev, idem()]);
  assert.ok(f.rejected_reason === 'too_fast' || f.rejected_reason === 'too_fast_wave', f.rejected_reason);
  assert.ok(f.kills < ev.length);
  await setClock(0);
});

test('X05 kurallar: erken zafer reddi, yenilgi/çıkış 0, tekrar paket aynı makbuz, iki hak, TSİ gün geçişi', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  const r = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  await setClock(100);
  await rejects(rpc(A, 'km_run_finish', [r.run_id, 'victory', [], idem()]), /KM_EARLY/);
  await setClock(150);
  const k = idem('f');
  const ev = dungeonEvents(140000, legitWave(1, 'guardian'));
  const f = await rpc(A, 'km_run_finish', [r.run_id, 'victory', ev, k]);
  assert.equal((await rpc(A, 'km_run_finish', [r.run_id, 'victory', ev, k])).receipt, f.receipt);
  await rejects(rpc(A, 'km_run_finish', [r.run_id, 'victory', [], idem()]), /KM_ALREADY/);
  const r2 = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  await setClock(160);
  const d = await rpc(A, 'km_run_finish', [r2.run_id, 'defeat', [{ w: 1, i: 0, t: 5000 }], idem()]);
  assert.deepEqual([Number(d.xp_added), Number(d.gold_added)], [0, 0]);
  await rejects(rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]), /KM_NO_ENTRY: günlük/);
  await setClock(86400);
  assert.equal((await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()])).entries_left, 1);
  await setClock(0);
});

test('X06 XP Arenası: rakibin doğrulanmış ölümü olmadan zafer yok; zafer ödülü V25 formülü', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  const r = await rpc(A, 'km_run_reserve', [ca, 'xp_arena', 1, idem()]);
  await setClock(5);
  await rejects(rpc(A, 'km_run_finish', [r.run_id, 'victory', [], idem()]), /KM_NOT_WON/);
  await rejects(rpc(A, 'km_run_finish', [r.run_id, 'victory', [{ w: 1, i: 1, t: 3000 }], idem()]), /KM_NOT_WON/);
  const f = await rpc(A, 'km_run_finish', [r.run_id, 'victory', [{ w: 1, i: 0, t: 3000 }], idem()]);
  assert.equal(Number(f.xp_added), Math.max(1, Math.floor(1 * 95 * 0.45)));
});

test('Süresi geçen koşu ödülsüz; başkasının koşusuna ara kayıt/sonuç gönderilemez', async () => {
  await setClock(0);
  const A = await newUser(), B = await newUser(); const ca = await newChar(A); await newChar(B);
  const r = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  await rejects(rpc(B, 'km_run_checkpoint', [r.run_id, []]), /KM_FORBIDDEN/);
  await rejects(rpc(B, 'km_run_state', [r.run_id]), /KM_FORBIDDEN/);
  await setClock(150 + 121);
  await rejects(rpc(A, 'km_run_finish', [r.run_id, 'victory', [], idem()]), /KM_EXPIRED/);
  await rejects(rpc(A, 'km_run_checkpoint', [r.run_id, []]), /KM_EXPIRED/);
  await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]);
  assert.equal((await owner('select status from public.km_run where id = $1', [r.run_id])).rows[0].status, 'expired');
  await setClock(0);
});

test('N06 haftalık sınır: Pazartesi TSİ 00:00 sıfırlanır, gün geçişi haftalık hakkı açmaz', async () => {
  const day = (await owner(`select km_private.day(now()) d`)).rows[0].d;
  const dow = (day + 3) % 7;                // 0 = Pazartesi
  const toMon = (7 - dow) % 7 || 7;         // bir sonraki Pazartesi'ye gün
  // Pazartesi 00:30 TSİ'den başla
  const secIntoDay = (await owner(`select floor(extract(epoch from now()) + 10800)::bigint % 86400 s`)).rows[0].s;
  const base = (toMon) * 86400 - Number(secIntoDay) + 1800;
  await setClock(base);
  const A = await newUser(); const ca = await newChar(A);
  for (let i = 0; i < 3; i++) {
    const r = await rpc(A, 'km_run_reserve', [ca, 'haftalik_test', 1, idem()]);
    assert.equal(r.weekly_left, 2 - i);
    await rpc(A, 'km_run_finish', [r.run_id, 'abandoned', null, idem()]);
  }
  await rejects(rpc(A, 'km_run_reserve', [ca, 'haftalik_test', 1, idem()]), /KM_NO_ENTRY: haftalık/);
  await setClock(base + 6 * 86400);         // Pazar: aynı hafta
  await rejects(rpc(A, 'km_run_reserve', [ca, 'haftalik_test', 1, idem()]), /KM_NO_ENTRY: haftalık/);
  await setClock(base + 7 * 86400 - 1800 - 1); // Pazar 23:59:59
  await rejects(rpc(A, 'km_run_reserve', [ca, 'haftalik_test', 1, idem()]), /KM_NO_ENTRY: haftalık/);
  await setClock(base + 7 * 86400 - 1800);  // Pazartesi 00:00:00
  assert.equal((await rpc(A, 'km_run_reserve', [ca, 'haftalik_test', 1, idem()])).weekly_left, 2);
  await setClock(0);
});

test('Peri: dönüşümsüz Sv500 XP kırpılır; dönüşüm Sv500 ister ve bir kez; Peri 47500+(l-1)×950, tavan 100', async () => {
  await setClock(0);
  await owner(`insert into public.km_content_mission(content_version, mission_id, req_level, xp, gold) values
    ('test-v1', 9001, 1, 10000000, 0), ('test-v1', 9002, 1, 10000000, 0), ('test-v1', 9003, 1, 1000, 0) on conflict do nothing`);
  const A = await newUser(); const ca = await newChar(A);
  await rejects(rpc(A, 'km_peri_ascend', [ca, idem()]), /Sv 500/);
  await owner('update public.km_character set level = 500, xp = 0 where id = $1', [ca]);   // test kurulumu
  const a = await rpc(A, 'km_claim_mission', [ca, 9001, idem()]);
  assert.deepEqual([a.progress.peri_level, Number(a.progress.clipped)], [0, 10000000]);
  const asc = await rpc(A, 'km_peri_ascend', [ca, idem()]);
  assert.equal(asc.peri_level, 1);
  await rejects(rpc(A, 'km_peri_ascend', [ca, idem()]), /KM_ALREADY/);
  const s = await rpc(A, 'km_claim_mission', [ca, 9003, idem()]);
  assert.deepEqual([s.progress.peri_level, Number(s.progress.peri_xp)], [1, 1000]);
  const b = await rpc(A, 'km_claim_mission', [ca, 9002, idem()]);
  let total = 0; for (let l = 1; l < 100; l++) total += 47500 + (l - 1) * 950;
  assert.equal(b.progress.peri_level, 100);
  assert.equal(Number(b.progress.clipped), 1000 + 10000000 - total);
  const row = (await owner('select level, peri_level, peri_xp from public.km_character where id = $1', [ca])).rows[0];
  assert.deepEqual([row.level, row.peri_level, Number(row.peri_xp)], [500, 100, 0]);
});

test('N07 kayıt aktarımı: dry-run değiştirmez; doğrulanamayan altın kırpılır; görevler ödülsüz sayılır; tek sefer', async () => {
  await setClock(0);
  const A = await newUser();
  const save = { saveVersion: '3.37', classId: 'scout', gender: 'f', heroName: 'Ayla<script>', level: 45, xp: 999999,
    coins: 10000000, missionIndex: 2, inv: [{ id: 'bow' }, { id: 'armor' }, { id: 'boots' }], peri165: { lv: 7 } };
  const p = await rpc(A, 'km_import_preview', [save]);
  assert.equal(p.ok, true); assert.equal(p.dry_run, true);
  assert.equal(p.target.level, 45); assert.equal(p.target.xp, 95 * 45 - 1); assert.equal(p.target.gold, 135000);
  assert.equal(p.target.name, 'Aylascript'); assert.equal(p.target.peri_level, 0);
  assert.equal((await owner('select count(*)::int n from public.km_character where user_id = $1', [A])).rows[0].n, 0);
  const c = await rpc(A, 'km_import_commit', [1, save, idem()]);
  const ch = (await owner('select * from public.km_character where id = $1', [c.character_id])).rows[0];
  assert.deepEqual([ch.level, ch.class, ch.gender], [45, 'scout', 'f']);
  assert.equal(Number((await owner('select gold from public.km_wallet where character_id = $1', [ch.id])).rows[0].gold), 135000);
  await rejects(rpc(A, 'km_claim_mission', [ch.id, 2, idem()]), /KM_ALREADY/);     // aktarılan görev tekrar ödül vermez
  const m3 = await rpc(A, 'km_claim_mission', [ch.id, 3, idem()]);                    // sonraki görev açık
  assert.ok(m3.progress.level >= 45, 'seviye düşmemeli');
  await rejects(rpc(A, 'km_import_commit', [2, save, idem()]), /KM_ALREADY/);
  assert.equal((await rpc(A, 'km_import_preview', [save])).already_imported, true);
  const B = await newUser();
  await rejects(rpc(B, 'km_import_commit', [1, { ...save, classId: 'ninja' }, idem()]), /KM_INPUT/);
  await rejects(rpc(B, 'km_import_commit', [1, { ...save, level: 12.5 }, idem()]), /KM_INPUT/);
  await rejects(rpc(B, 'km_import_commit', [1, { ...save, level: 9999 }, idem()]), /KM_INPUT/);
  await rejects(rpc(B, 'km_import_commit', [1, JSON.stringify('metin'), idem()]), /KM_INPUT/);
});

test('N08 iki cihaz: tek yazıcı oturum devri + eski revizyon reddi + yetkili alan reddi', async () => {
  const A = await newUser(); const ca = await newChar(A);
  const d1 = await rpc(A, 'km_session_open', ['cihaz-telefon-1']);
  assert.equal(d1.epoch, 1);
  assert.deepEqual(await rpc(A, 'km_save_profile', [ca, 1, { ses: 0.5 }, d1.epoch]), { ok: true, revision: 2 });
  const d2 = await rpc(A, 'km_session_open', ['cihaz-tablet-2']);
  assert.equal(d2.took_over_from, 'cihaz-telefon-1');
  assert.deepEqual(await rpc(A, 'km_save_profile', [ca, 2, { ses: 1 }, d1.epoch]), { ok: false, error: 'KM_SESSION', epoch: 2 });
  assert.deepEqual(await rpc(A, 'km_save_profile', [ca, 1, { ses: 1 }, d2.epoch]), { ok: false, error: 'KM_STALE', revision: 2 });
  assert.equal((await rpc(A, 'km_save_profile', [ca, 2, { ses: 1 }, d2.epoch])).ok, true);
  await rejects(rpc(A, 'km_save_profile', [ca, 3, { coins: 1e9 }, d2.epoch]), /yetkili alan/);
  await rejects(rpc(A, 'km_save_profile', [ca, 3, { a: 'x'.repeat(40000) }, d2.epoch]), /çok büyük/);
  const B = await newUser();
  await newChar(B);
  const bs = await rpc(B, 'km_session_open', ['cihaz-b-000001']);
  assert.equal(bs.epoch, 1); // B'nin oturumu A'yı etkilemez
  assert.equal((await rpc(A, 'km_save_profile', [ca, 3, { ses: 2 }, d2.epoch])).ok, true);
});

test('X07 Sınav Mührü: günde 2 altın alımı (Sv×40, Sv×80), yetersiz altın, bilet girişi yalnız ücretsiz haklar bitince, günde 2', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  await owner('update public.km_character set level = 30 where id = $1', [ca]);           // test kurulumu
  await owner('update public.km_wallet set gold = 3000 where character_id = $1', [ca]);
  const b1 = await rpc(A, 'km_seal_buy', [ca, idem()]);
  assert.deepEqual([Number(b1.price), Number(b1.gold), b1.seal_tickets, Number(b1.next_price)], [1200, 1800, 1, 2400]);
  await rejects(rpc(A, 'km_seal_buy', [ca, idem()]), /KM_GOLD/);                         // 2400 > 1800
  await owner('update public.km_wallet set gold = gold + 10000 where character_id = $1', [ca]);
  const par = await Promise.allSettled([rpc(A, 'km_seal_buy', [ca, idem()]), rpc(A, 'km_seal_buy', [ca, idem()])]);
  assert.equal(par.filter((r) => r.status === 'fulfilled').length, 1);                     // çift dokunma: yalnız 2. alım
  assert.match(par.find((r) => r.status === 'rejected').reason.message, /KM_LIMIT/);
  assert.equal(Number((await owner('select gold from public.km_wallet where character_id = $1', [ca])).rows[0].gold), 1800 + 10000 - 2400);
  // Bilet girişi: önce ücretsiz haklar
  await rejects(rpc(A, 'km_run_reserve_ticket', [ca, 'xp_zindan', 1, idem()]), /KM_FREE_LEFT/);
  for (let i = 0; i < 2; i++) { const r = await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]); await rpc(A, 'km_run_finish', [r.run_id, 'abandoned', null, idem()]); }
  const t1 = await rpc(A, 'km_run_reserve_ticket', [ca, 'xp_zindan', 1, idem()]);
  assert.deepEqual([t1.seal_tickets, t1.ticket_entries_left], [1, 1]);
  await rpc(A, 'km_run_finish', [t1.run_id, 'abandoned', null, idem()]);
  const t2 = await rpc(A, 'km_run_reserve_ticket', [ca, 'xp_zindan', 1, idem()]);
  await rpc(A, 'km_run_finish', [t2.run_id, 'abandoned', null, idem()]);
  await rejects(rpc(A, 'km_run_reserve_ticket', [ca, 'xp_zindan', 1, idem()]), /bilet girişi doldu|KM_NO_TICKET/);
  await rejects(rpc(A, 'km_run_reserve_ticket', [ca, 'xp_arena', 1, idem()]), /biletle açılmaz/);
  // Ertesi gün alım hakkı yenilenir
  await setClock(86400);
  assert.equal(Number((await rpc(A, 'km_seal_buy', [ca, idem()])).price), 1200);
  await setClock(0);
});

test('Sv500 Peri dönüşümü olmadan XP içeriği kapalı (oyundaki km3165CanXP)', async () => {
  await setClock(0);
  const A = await newUser(); const ca = await newChar(A);
  await owner('update public.km_character set level = 500 where id = $1', [ca]);
  await rejects(rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 1, idem()]), /Peri dönüşümü gerekir/);
  await rpc(A, 'km_peri_ascend', [ca, idem()]);
  assert.ok((await rpc(A, 'km_run_reserve', [ca, 'xp_zindan', 4, idem()])).run_id);
});
