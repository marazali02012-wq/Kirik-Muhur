// Migration 0005 (V29): seviye sıralaması + açılış/haftalık sezon ödülü + RED (sahte XP, kayıt düzenleme, çift oturum, ödül çoğaltma).
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { pool, idem, owner, as, rpc, newUser, newChar, setClock, rejects } = require('./helpers');

// Yalıtım: bu dosyadan önce oluşmuş test karakterleri sıralamadan çıkarılır (yalnız bu test veritabanında).
test.before(async () => { await setClock(0); await owner('update public.km_character set rank_excluded = true'); });
test.after(async () => { await setClock(0); await pool.end(); });

// Yönetici (sahip) ile seviye kurmak: oyuncu yolu değil; sıralama kuralını izole sınar.
const setProg = (id, level, xp, peri = 0, periXp = 0) =>
  owner('update public.km_character set level = $2, xp = $3, peri_level = $4, peri_xp = $5 where id = $1', [id, level, xp, peri, periXp]);
const me = (uid, ch) => rpc(uid, 'km_rank_level_me', [ch]);

test('R01 sıralama sırası: seviye ↓, eşitlikte mevcut XP ↓, sonra seviyeye ulaşma zamanı ↑; Peri seviyesi normal seviyenin üstünde', async () => {
  const U = []; for (let i = 0; i < 5; i++) U.push(await newUser());
  const C = []; for (const u of U) C.push(await newChar(u));
  await setClock(10); await setProg(C[0], 300, 10);       // A: 300, xp 10, erken
  await setClock(20); await setProg(C[1], 300, 10);       // B: 300, xp 10, geç → A'nın arkası
  await setClock(30); await setProg(C[2], 300, 500);      // C: 300, xp 500 → A ve B'nin önü
  await setClock(40); await setProg(C[3], 301, 0);        // D: 301 → hepsinin önü
  await setClock(50); await setProg(C[4], 500, 0, 2, 0);  // E: 500 + Peri 2 → birinci
  const r = []; for (let i = 0; i < 5; i++) r.push((await me(U[i], C[i])).rank);
  assert.ok(r.every((x) => Number.isInteger(Number(x))), JSON.stringify(r));
  const [a, b, c, d, e] = r.map(Number);
  assert.ok(e < d && d < c && c < a && a < b, JSON.stringify({ a, b, c, d, e }));
  // XP değişimi seviyeye ulaşma zamanını değiştirmez; seviye artışı değiştirir.
  const t0 = (await owner('select level_reached_at t from public.km_character where id = $1', [C[0]])).rows[0].t;
  await setClock(60); await setProg(C[0], 300, 11);
  const t1 = (await owner('select level_reached_at t from public.km_character where id = $1', [C[0]])).rows[0].t;
  assert.equal(+t1, +t0);
  await setClock(0);
});

test('R02 ilk 100 + kendi sıra: en çok 100 satır, kullanıcı kimliği yok; başkasının karakteri sorulamaz', async () => {
  const A = await newUser(); const ca = await newChar(A);
  const b = await rpc(A, 'km_rank_level', [1000]);
  assert.ok(b.rows.length <= 100);
  assert.equal(b.order, 'level,peri,xp,reached_at');
  for (const row of b.rows) {
    assert.deepEqual(Object.keys(row).sort(), ['class', 'level', 'name', 'peri_level', 'rank', 'reached_at', 'xp']);
  }
  const ranks = b.rows.map((x) => x.rank); assert.deepEqual(ranks, ranks.map((_, i) => i + 1));
  assert.equal((await rpc(A, 'km_rank_level', [3])).rows.length <= 3, true);
  const m = await me(A, ca); assert.ok(m.rank >= 1 && m.rank <= m.total);
  const B = await newUser();
  await rejects(me(B, ca), /KM_FORBIDDEN/);
  await rejects(as(null, 'select public.km_rank_level(10)', [], 'anon'), /permission denied/);
});

test('R03 RED sahte XP / kayıt düzenleme: istemci seviye, XP ve ulaşma zamanını yazamaz; profil yolu reddedilir', async () => {
  const A = await newUser(); const ca = await newChar(A);
  await rejects(as(A, 'update public.km_character set level = 500 where id = $1', [ca]), /permission denied/);
  await rejects(as(A, `update public.km_character set level_reached_at = '2000-01-01' where id = $1`, [ca]), /permission denied/);
  await rejects(as(A, 'insert into public.km_ledger(character_id, receipt_id, kind, delta) values ($1, gen_random_uuid(), $2, 1)', [ca, 'xp']), /permission denied/);
  await rejects(as(A, `insert into public.km_rank_claim(season_id, character_id, receipt_id, rnk, items) values ('x', $1, gen_random_uuid(), 1, '[]')`, [ca]), /permission denied/);
  await rejects(as(A, 'select km_private.rank_close($1)', ['x']), /permission denied/);
  const s = await rpc(A, 'km_session_open', ['deviceR03A']);
  for (const k of ['xp', 'level', 'peri_level', 'bank_xp']) {
    await rejects(rpc(A, 'km_save_profile', [ca, 1, { [k]: 99999 }, s.epoch]), /KM_INPUT/);
  }
  // Sahip bile ulaşma zamanını geri alamaz (seviye artmadan değişmez).
  const before = (await owner('select level_reached_at t from public.km_character where id = $1', [ca])).rows[0].t;
  await owner(`update public.km_character set level_reached_at = '2000-01-01' where id = $1`, [ca]);
  const after = (await owner('select level_reached_at t from public.km_character where id = $1', [ca])).rows[0].t;
  assert.equal(+after, +before);
});

test('R04 aktarılan (doğrulanmamış yerel) kayıt sıralamaya girmez; hesap başına tek karakter', async () => {
  await setClock(0);
  const A = await newUser();
  const save = { saveVersion: '3.37', classId: 'scout', gender: 'f', heroName: 'Aktarim', level: 450, xp: 0, coins: 0, missionIndex: 0 };
  const c = await rpc(A, 'km_import_commit', [1, save, idem()]);
  const m = await me(A, c.character_id);
  assert.equal(m.rank, null); assert.equal(m.reason, 'KM_RANK_EXCLUDED');
  const board = await rpc(A, 'km_rank_level', [100]);
  assert.ok(!board.rows.some((r) => r.name === 'Aktarim'));
  // Aynı hesabın iki karakteri: yalnız en iyisi sıralanır (alt karakterle sıra doldurma yok).
  const B = await newUser(); const b1 = await newChar(B, 1); const b2 = await newChar(B, 2);
  await setProg(b1, 200, 0); await setProg(b2, 210, 0);
  assert.ok(Number((await me(B, b2)).rank) >= 1);
  assert.equal((await me(B, b1)).reason, 'KM_RANK_OTHER_CHARACTER');
});

test('R05 açılış yarışı: bitmeden kapanmaz, bitişteki durum dondurulur, kapatma tekrarlanabilir, ödül yalnız bir kez', async () => {
  // Önceki test karakterlerini dışla: yarışta yalnız bu testin karakterleri.
  await owner('update public.km_character set rank_excluded = true');
  const base = 400 * 86400; await setClock(base);
  const U = [], C = [];
  for (let i = 0; i < 4; i++) { U.push(await newUser()); C.push(await newChar(U[i])); }
  await owner('update public.km_character set rank_excluded = false where id = any($1)', [C]);
  const sid = 'acilis-' + Date.now();
  const now = (await owner('select km_private.now() t')).rows[0].t;
  await owner(`select km_private.rank_season_open($1, 'opening', $2::timestamptz - interval '1 hour', $2::timestamptz + interval '1 hour', 2)`, [sid, now]);
  await setClock(base + 10); await setProg(C[0], 120, 0);
  await setClock(base + 20); await setProg(C[1], 120, 0);   // aynı seviye, daha geç → 2.
  await setClock(base + 30); await setProg(C[2], 110, 0);   // 3. → top_n=2 dışında
  await rejects(owner('select km_private.rank_close($1)', [sid]), /KM_RANK/);
  const early = await rpc(U[0], 'km_rank_claim_reward', [sid, C[0], idem()]);
  assert.deepEqual([early.ok, early.error], [false, 'KM_RANK_OPEN']);
  await setClock(base + 3700);                              // sezon bitti
  await setProg(C[3], 499, 0);                              // bitişten SONRA yükselen sayılmaz
  const cl = (await owner('select km_private.rank_close($1) r', [sid])).rows[0].r;
  assert.deepEqual([cl.ranked, cl.already_closed], [2, false]);
  assert.equal((await owner('select km_private.rank_close($1) r', [sid])).rows[0].r.already_closed, true);
  const snap = (await owner('select rnk, character_id from public.km_rank_snapshot where season_id = $1 order by rnk', [sid])).rows;
  assert.deepEqual(snap.map((r) => r.character_id), [C[0], C[1]]);
  // Kapanıştan sonraki seviye değişimi dondurulmuş listeyi etkilemez.
  await setProg(C[1], 130, 0);
  assert.equal((await owner('select character_id from public.km_rank_snapshot where season_id = $1 and rnk = 1', [sid])).rows[0].character_id, C[0]);
  // Ödül: 1. özel unvan+binek+kanat+pet+sandık (TASLAK kodlar)
  const k = idem('rk');
  const r1 = await rpc(U[0], 'km_rank_claim_reward', [sid, C[0], k]);
  assert.equal(r1.ok, true); assert.equal(r1.rank, 1); assert.equal(r1.reward_status, 'TASLAK_EKONOMI_SIMULASYONU_YOK');
  assert.deepEqual(r1.items.map((x) => x.split('.')[0]), ['title', 'mount', 'wing', 'pet', 'chest']);
  const again = await rpc(U[0], 'km_rank_claim_reward', [sid, C[0], k]);           // aynı anahtar → aynı makbuz
  assert.equal(again.receipt, r1.receipt); assert.equal(again.replayed, true);
  const dup = await rpc(U[0], 'km_rank_claim_reward', [sid, C[0], idem('rk')]);     // yeni anahtar → reddedilir
  assert.deepEqual([dup.ok, dup.error], [false, 'KM_ALREADY_CLAIMED']);
  const items = (await owner(`select count(*)::int n from public.km_item where character_id = $1 and code like '%rank_open%'`, [C[0]])).rows[0].n;
  assert.equal(items, 5);
  // Listede olmayan (3.) ve bitişten sonra yükselen ödül alamaz; başkası adına talep edilemez.
  assert.equal((await rpc(U[2], 'km_rank_claim_reward', [sid, C[2], idem()])).error, 'KM_RANK_NOT_ELIGIBLE');
  assert.equal((await rpc(U[3], 'km_rank_claim_reward', [sid, C[3], idem()])).error, 'KM_RANK_NOT_ELIGIBLE');
  await rejects(rpc(U[2], 'km_rank_claim_reward', [sid, C[1], idem()]), /KM_FORBIDDEN/);
  await setClock(0);
});

test('R06 RED çift oturum / ödül çoğaltma: iki cihaz aynı anda farklı anahtarla talep eder → tek ödül', async () => {
  await owner('update public.km_character set rank_excluded = true');
  const base = 500 * 86400; await setClock(base);
  const A = await newUser(); const ca = await newChar(A);
  await setProg(ca, 150, 0);
  const sid = 'cift-' + Date.now();
  const now = (await owner('select km_private.now() t')).rows[0].t;
  await owner(`select km_private.rank_season_open($1, 'opening', $2::timestamptz - interval '1 hour', $2::timestamptz + interval '1 minute', 10)`, [sid, now]);
  await setClock(base + 120);
  await owner('select km_private.rank_close($1)', [sid]);
  const res = await Promise.all(Array.from({ length: 6 }, () => rpc(A, 'km_rank_claim_reward', [sid, ca, idem('dev')])));
  assert.equal(res.filter((r) => r.ok).length, 1, JSON.stringify(res.map((r) => r.error || 'ok')));
  assert.ok(res.filter((r) => !r.ok).every((r) => r.error === 'KM_ALREADY_CLAIMED'));
  const n = (await owner(`select count(*)::int n from public.km_item where character_id = $1 and code like '%rank_open%'`, [ca])).rows[0].n;
  assert.equal(n, 5);
  assert.equal((await owner('select count(*)::int n from public.km_rank_claim where season_id = $1', [sid])).rows[0].n, 1);
  await setClock(0);
});

test('R07 haftalık sıralama: pencerede doğrulanmış yollarla kazanılan XP; sahip/kayıt düzenlemesi haftalık puan üretmez', async () => {
  await owner('update public.km_character set rank_excluded = true');
  const base = 600 * 86400; await setClock(base);
  const A = await newUser(); const ca = await newChar(A);
  const B = await newUser(); const cb = await newChar(B);
  const F = await newUser(); const cf = await newChar(F);
  await owner('update public.km_character set rank_excluded = false where id = any($1)', [[ca, cb, cf]]);
  const sid = 'hafta-' + Date.now();
  const now = (await owner('select km_private.now() t')).rows[0].t;
  await owner(`select km_private.rank_season_open($1, 'weekly', $2::timestamptz, $2::timestamptz + interval '7 days', 100)`, [sid, now]);
  await setClock(base + 60);
  const a = await rpc(A, 'km_claim_mission', [ca, 1, idem()]);
  const b1 = await rpc(B, 'km_claim_mission', [cb, 1, idem()]);
  const b2 = await rpc(B, 'km_claim_mission', [cb, 2, idem()]);
  await setProg(cf, 400, 0);                               // defter dışı seviye değişimi → haftalık puan yok
  await setClock(base + 8 * 86400);
  await rpc(A, 'km_claim_mission', [ca, 2, idem()]);       // pencere dışı
  await owner('select km_private.rank_close($1)', [sid]);
  const snap = (await owner('select rnk, character_id, score from public.km_rank_snapshot where season_id = $1 order by rnk', [sid])).rows;
  assert.deepEqual(snap.map((r) => r.character_id), [cb, ca]);
  assert.ok(Number(snap[0].score) > Number(snap[1].score));
  assert.ok(a.ok && b1.ok && b2.ok);
  const w = await rpc(B, 'km_rank_claim_reward', [sid, cb, idem()]);
  assert.equal(w.ok, true); assert.equal(w.kind, 'weekly');
  // Haftalık ilk üç kalıcı binek/kanat/pet vermez (enflasyon); unvan + sandık.
  assert.deepEqual(w.items.map((x) => x.split('.')[0]), ['title', 'chest']);
  assert.equal((await rpc(F, 'km_rank_claim_reward', [sid, cf, idem()])).error, 'KM_RANK_NOT_ELIGIBLE');
  await setClock(0);
});
