'use strict';
// C06 sunucu adayı — gerçek yerel PostgreSQL 16 (Supabase emülasyonu, online/test/local-db.sh). Bulut Supabase DEĞİL.
// RED: yalnız 0001–0008 → başarısız. GREEN: c06_yoldas_ekonomi.sql uygulandıktan sonra → geçmeli.
// Sunucu saati km_private.clock ile ilerletilir; istemci saati hiçbir kararda kullanılmaz. VIP yalnız test yöneticisi (owner) yazar.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs'); const path = require('path');
const H = require('../../../online/test/helpers');
const { idem, owner, rpc, as, newUser, newChar, setClock, rejects } = H;
const QA = path.join(__dirname, '../..');

let off = 0;
const clock = async (s) => { off += s; await setClock(off); };
const level = (c, lv) => owner('update public.km_character set level = $2 where id = $1', [c, lv]);
const gold = async (c, g) => { if (g !== undefined) await owner('update public.km_wallet set gold = $2 where character_id = $1', [c, g]);
  return +(await owner('select gold from public.km_wallet where character_id = $1', [c])).rows[0].gold; };
const vip = (u, v) => owner(`insert into public.km_vip_entitlement(user_id, vip) values ($1, $2) on conflict (user_id) do update set vip = excluded.vip`, [u, v]);
const cfgSet = (patch) => owner(`update km_private.config set value = value || $1::jsonb where key = 'companion'`, [JSON.stringify(patch)]);
const item = (c, slot, rarity, star = 0, lv = 0, equipped = false) => owner(`insert into public.km_comp_item(character_id, slot, rarity, star, lv, equipped) values ($1,$2,$3,$4,$5,$6) returning id`, [c, slot, rarity, star, lv, equipped]).then((r) => r.rows[0].id);
const state = (c) => owner('select * from public.km_comp_state where character_id = $1', [c]).then((r) => r.rows[0] || null);
const items = (c) => owner('select * from public.km_comp_item where character_id = $1 order by created_at', [c]).then((r) => r.rows);
async function setup(lv = 300, g = 1e7) { const u = await newUser(); const c = await newChar(u); await level(c, lv); await gold(c, g); return { u, c }; }
const unit = (lv) => 50 + Math.floor(lv / 5);
// Adaptörlerden (istemci) değer okuma: elle kopya yok.
function clientConst(file, name) {
  const s = fs.readFileSync(file, 'utf8'); const m = s.match(new RegExp('const ' + name + '=([\\s\\S]*?\\n\\}\\);)'));
  return new Function('Object', 'return ' + m[1].slice(0, -1))({ freeze: (x) => x });
}
// Haftanın ilk gününe (pazartesi, TSİ) git
async function toWeekStart() {
  for (let k = 0; k < 8; k++) {
    const r = (await owner(`select km_private.day(km_private.now()) d, km_private.week(km_private.day(km_private.now())) w,
      km_private.week(km_private.day(km_private.now()) - 1) pw`)).rows[0];
    if (r.w !== r.pw) return r; await clock(86400);
  }
  throw new Error('hafta başı bulunamadı');
}

test.before(async () => { await setClock(0); });
test.after(async () => { await H.pool.end(); });

test('C6-S01 sözleşme: sunucu companion yapılandırması istemci KMC05B (C05b) ve KMC04 (C04) değerleriyle birebir', async () => {
  const S = (await owner(`select km_private.cfg('companion') c`)).rows[0].c;
  const B = clientConst(path.join(QA, 'C05b-Yoldas-Ekipman-Aktif/km_c05b_adapter.js'), 'KMC05B');
  const F = clientConst(path.join(QA, 'C04-XP-Farm-Iksir-Zindan/km_c04_adapter.js'), 'KMC04');
  assert.deepEqual(S.slots, B.pet.map((s) => s.id));
  assert.deepEqual(S.slot_open_level, Object.fromEntries(B.pet.map((s) => [s.id, 5 * s.open])));
  assert.deepEqual(S.mount_slots, B.mount.map((s) => s.id));
  assert.deepEqual(S.mount_open_level, Object.fromEntries(B.mount.map((s) => [s.id, 5 * s.open])));
  for (const k of [['lv_max', 'lvMax'], ['st_max', 'stMax'], ['inv_cap', 'invCap'], ['m_lv_max', 'mLvMax']]) assert.equal(S[k[0]], B[k[1]], k[0]);
  assert.deepEqual(S.dis, B.dis); assert.deepEqual(S.drop, B.drop); assert.deepEqual(S.rw, B.rw);
  for (const it of B.shop) assert.deepEqual(S.shop[it.id], { u: it.u, day: it.day, week: it.week }, it.id);
  for (const it of F.shop) assert.deepEqual(S.shop[it.id], { u: it.u, day: it.day, week: it.week || 0 }, it.id);
  assert.deepEqual(S.vip_farm_week, B.vipFarmWeek); assert.deepEqual(S.vip_farm_day, F.vipFarmDay);
  assert.deepEqual(S.unit, { base: 50, per: 5 });
});

test('C6-S02 güvenlik: RLS, istemci tablo yazamaz, özel fonksiyon kapalı, anon RPC yok, B kullanıcısı A’yı okuyamaz/değiştiremez', async () => {
  const t = await owner(`select relname, relrowsecurity from pg_class where relname in ('km_comp_item','km_comp_state','km_consumable','km_comp_ledger')`);
  assert.equal(t.rows.length, 4); assert.ok(t.rows.every((r) => r.relrowsecurity));
  const { u, c } = await setup(); const it = await item(c, 'horn', 3);
  await rejects(as(u, `insert into public.km_comp_item(character_id, slot, rarity) values ($1,'horn',3)`, [c]), /permission denied/);
  await rejects(as(u, `update public.km_comp_item set star = 3, lv = 10 where id = $1`, [it]), /permission denied/);
  await rejects(as(u, `insert into public.km_comp_state(character_id, essence, crystal) values ($1, 99999, 9999)`, [c]), /permission denied/);
  await rejects(as(u, `insert into public.km_consumable(character_id, code, qty) values ($1,'farm',99)`, [c]), /permission denied/);
  await rejects(as(u, `insert into public.km_vip_entitlement(user_id, vip) values ($1, 10)`, [u]), /permission denied/);
  await rejects(as(u, `select km_private.comp_roll_item($1, 300, gen_random_uuid(), 'x')`, [c]), /permission denied/);
  await rejects(as(null, `select public.km_comp_shop_buy(gen_random_uuid(),'box','anon-key-123')`, [], 'anon'), /permission denied/);
  const B = await newUser(); const cb = await newChar(B);
  assert.equal((await as(B, 'select count(*)::int n from public.km_comp_item')).rows[0].n, 0);
  assert.equal((await as(u, 'select count(*)::int n from public.km_comp_item')).rows[0].n, 1);
  await rejects(rpc(B, 'km_comp_shop_buy', [c, 'box', idem()]), /KM_FORBIDDEN/);
  await rejects(rpc(B, 'km_comp_equip', [c, it, idem()]), /KM_FORBIDDEN/);
  await rejects(rpc(B, 'km_comp_equip', [cb, it, idem()]), /KM_FORBIDDEN: eşya yok/);   // kendi karakterine başkasının eşyası
  await rejects(rpc(B, 'km_comp_dismantle', [cb, it, idem()]), /KM_FORBIDDEN/);
  const fn = await owner(`select p.proname, p.prosecdef, p.proconfig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
     where (n.nspname = 'public' and p.proname like 'km_comp_%') or p.proname in ('km_mount_gear_up','comp_unit','comp_state','comp_log','comp_receipt','comp_finish','comp_roll_item','comp_quota','trg_comp_boss_drop')`);
  assert.ok(fn.rows.length >= 15); assert.ok(fn.rows.every((r) => r.prosecdef && (r.proconfig || []).includes('search_path=""')), JSON.stringify(fn.rows.filter((r) => !r.prosecdef || !(r.proconfig || []).includes('search_path=""'))));
});

test('C6-S03 dükkân: kutu günde 1/haftada 5, kristal günde 3; fiyat u·birim(Sv) sunucu altınından; yetersiz altında kısmi sonuç yok', async () => {
  await clock(86400); await toWeekStart();
  const { u, c } = await setup(300, 1e7); const g0 = await gold(c);
  const b1 = await rpc(u, 'km_comp_shop_buy', [c, 'box', idem()]);
  assert.equal(b1.ok, true); assert.equal(b1.gold_spent, 6 * unit(300)); assert.ok(['horn', 'fang', 'eye', 'claw', 'armor'].includes(b1.gear.slot)); assert.ok(b1.gear.rarity >= 0 && b1.gear.rarity <= 3);
  await rejects(rpc(u, 'km_comp_shop_buy', [c, 'box', idem()]), /KM_QUOTA: günlük/);
  for (let i = 0; i < 3; i++) assert.equal((await rpc(u, 'km_comp_shop_buy', [c, 'cry', idem()])).crystal, i + 1);
  await rejects(rpc(u, 'km_comp_shop_buy', [c, 'cry', idem()]), /KM_QUOTA: günlük/);
  assert.equal(await gold(c), g0 - 6 * unit(300) - 3 * 2 * unit(300));
  for (let d = 1; d < 5; d++) { await clock(86400); await rpc(u, 'km_comp_shop_buy', [c, 'box', idem()]); }
  await clock(86400); await rejects(rpc(u, 'km_comp_shop_buy', [c, 'box', idem()]), /KM_QUOTA: haftalık/);
  assert.equal((await items(c)).length, 5);
  // yetersiz altın: kota, eşya ve defter değişmez
  await clock(2 * 86400); const poor = await setup(300, 10); const n0 = (await owner('select count(*)::int n from public.km_daily_usage where character_id=$1', [poor.c])).rows[0].n;
  await rejects(rpc(poor.u, 'km_comp_shop_buy', [poor.c, 'box', idem()]), /km_wallet_gold_check|check constraint/);
  assert.equal((await items(poor.c)).length, 0); assert.equal(await gold(poor.c), 10);
  assert.equal((await owner('select count(*)::int n from public.km_daily_usage where character_id=$1', [poor.c])).rows[0].n, n0);
  await rejects(rpc(u, 'km_comp_shop_buy', [c, 'gem', idem()]), /KM_INPUT/);
  const low = await setup(4); await rejects(rpc(low.u, 'km_comp_shop_buy', [low.c, 'box', idem()]), /KM_LOCKED/);
});

test('C6-S04 VIP haftalık Çiftlik Kartı: VIP yalnız sunucudan; haftada VIP0 2, VIP4 3, VIP7 4, VIP10 5 (VIP15 → 10 tablosu)', async () => {
  await clock(7 * 86400); await toWeekStart(); const res = {};
  for (const v of [0, 4, 7, 10, 15]) {
    const { u, c } = await setup(300); if (v) await vip(u, v); res[v] = { n: 0, days: [] };
    const start = off;
    for (let d = 0; d < 7; d++) { await setClock(start + d * 86400); let m = 0; for (let j = 0; j < 3; j++) { try { await rpc(u, 'km_comp_shop_buy', [c, 'farm', idem()]); m++; } catch (e) { assert.match(e.message, /KM_QUOTA/); } } res[v].n += m; res[v].days.push(m); }
    await setClock(start); off = start;
    const q = (await owner(`select qty from public.km_consumable where character_id = $1 and code = 'farm'`, [c])).rows[0].qty; assert.equal(q, res[v].n);
  }
  assert.deepEqual([0, 4, 7, 10, 15].map((v) => res[v].n), [2, 3, 4, 5, 5], JSON.stringify(res));
  assert.deepEqual(res[10].days.slice(0, 3), [2, 2, 1]);   // VIP4+ günde 2 (C04 günlük eki), haftalık 5 ile sınırlı
  await clock(7 * 86400);
});

test('C6-S05 idempotency: aynı anahtar aynı makbuz (çift ücret yok), başka argümanla aynı anahtar çatışma', async () => {
  const { u, c } = await setup(); const g0 = await gold(c); const k = idem('buy');
  const a = await rpc(u, 'km_comp_shop_buy', [c, 'cry', k]); const b = await rpc(u, 'km_comp_shop_buy', [c, 'cry', k]);
  assert.equal(b.replayed, true); assert.equal(b.receipt, a.receipt); assert.equal(await gold(c), g0 - a.gold_spent);
  assert.equal((await state(c)).crystal, 1);
  await rejects(rpc(u, 'km_comp_shop_buy', [c, 'box', k]), /KM_IDEM_CONFLICT/);
  await rejects(rpc(u, 'km_comp_shop_buy', [c, 'cry', 'kısa']), /KM_INPUT: geçersiz idempotency/);
});

test('C6-S06 eşya kuralları: tak/çıkar/yuva kilidi, geliştirme maliyeti, yıldız ve nadirlik füzyonu, ayrıştırma (takılı korunur)', async () => {
  const { u, c } = await setup(300); await owner(`insert into public.km_comp_state(character_id, essence) values ($1, 50)`, [c]);
  const h = await item(c, 'horn', 2, 0, 4); const g0 = await gold(c);
  assert.equal((await rpc(u, 'km_comp_equip', [c, h, idem()])).slot, 'horn');
  await rejects(rpc(u, 'km_comp_equip', [c, h, idem()]), /KM_ALREADY/);
  const e = await rpc(u, 'km_comp_enhance', [c, h, idem()]); assert.equal(e.lv, 5); assert.equal(e.gold_spent, 5 * unit(300)); assert.equal(e.essence_spent, 2);
  assert.equal(await gold(c), g0 - 5 * unit(300)); assert.equal((await state(c)).essence, 48);
  const mx = await item(c, 'fang', 1, 0, 10); await rejects(rpc(u, 'km_comp_enhance', [c, mx, idem()]), /KM_MAX/);
  // yıldız füzyonu
  const a1 = await item(c, 'claw', 1, 0, 3), a2 = await item(c, 'claw', 1, 0, 7), a3 = await item(c, 'claw', 1, 0, 1);
  const f = await rpc(u, 'km_comp_fuse', [c, a1, idem()]); assert.deepEqual([f.rarity, f.star, f.lv], [1, 1, 7]);
  assert.equal((await items(c)).filter((x) => x.slot === 'claw').length, 1);
  // nadirlik füzyonu (3★ üçlü)
  const r1 = await item(c, 'fang', 2, 3, 2), r2 = await item(c, 'fang', 2, 3, 5); await item(c, 'fang', 2, 3, 0);
  const f2 = await rpc(u, 'km_comp_fuse', [c, r1, idem()]); assert.deepEqual([f2.rarity, f2.star, f2.lv], [3, 0, 5]); assert.ok(!(await items(c)).some((x) => x.id === r2));
  // takılı eşya füzyonda tüketilmez
  const t1 = await item(c, 'horn', 2, 0, 0), t2 = await item(c, 'horn', 2, 0, 0);   // h (Mavi 0★, takılı) + t1 + t2
  await rejects(rpc(u, 'km_comp_fuse', [c, t1, idem()]), /KM_NEED/);
  // ayrıştırma
  await rejects(rpc(u, 'km_comp_dismantle', [c, h, idem()]), /KM_EQUIPPED/);
  const d = await rpc(u, 'km_comp_dismantle', [c, f2.item, idem()]); assert.equal(d.essence, 5 * 1 + 2);
  // yuva kilidi (Zırh karakter Sv150) ve çıkarma
  const lowc = await setup(120); const ar = await item(lowc.c, 'armor', 0); await rejects(rpc(lowc.u, 'km_comp_equip', [lowc.c, ar, idem()]), /KM_LOCKED/);
  await rpc(u, 'km_comp_unequip', [c, 'horn', idem()]); assert.ok(!(await items(c)).some((x) => x.equipped));
  await rejects(rpc(u, 'km_comp_unequip', [c, 'horn', idem()]), /KM_INPUT/);
  // defter: her işlem makbuzlu
  const L = (await owner(`select count(*)::int n, count(distinct receipt_id)::int r from public.km_comp_ledger where character_id = $1`, [c])).rows[0]; assert.deepEqual([L.n, L.r], [5, 4]);   // geliştirme(öz) + 2×füzyon(eşya) + ayrıştırma(eşya, öz); tak/çıkar kaynak hareketi değil
});

test('C6-S07 binek ekipmanı: Ay Kristali + altın, yuva kilidi, maliyet basamağı, en üst seviye', async () => {
  const { u, c } = await setup(60); await owner(`insert into public.km_comp_state(character_id, crystal, saddle) values ($1, 4, 5)`, [c]); const g0 = await gold(c);
  const r = await rpc(u, 'km_mount_gear_up', [c, 'saddle', idem()]); assert.deepEqual([r.lv, r.crystal_spent, r.gold_spent], [6, 2, 3 * unit(60)]);
  assert.equal(await gold(c), g0 - 3 * unit(60)); assert.equal((await state(c)).crystal, 2);
  await rejects(rpc(u, 'km_mount_gear_up', [c, 'shoe', idem()]), /KM_LOCKED/);
  await rejects(rpc(u, 'km_mount_gear_up', [c, 'rocket', idem()]), /KM_INPUT/);
  await owner(`update public.km_comp_state set crystal = 0 where character_id = $1`, [c]); await rejects(rpc(u, 'km_mount_gear_up', [c, 'saddle', idem()]), /KM_FUNDS/);
  await owner(`update public.km_comp_state set crystal = 50, bridle = 20 where character_id = $1`, [c]); await rejects(rpc(u, 'km_mount_gear_up', [c, 'bridle', idem()]), /KM_MAX/);
});

test('C6-S08 boss zaferi: gerçek km_boss_fight_finish → km_loot_log tetikleyicisi; ödül aynı makbuzla defterde; şans 0 → yok; çanta dolu → öz', async () => {
  const admit = (u, c, d, target) => rpc(u, 'km_boss_admit', [c, d, String(target), idem('ad')]);
  async function kill(u, adm, boss) {
    const f = await rpc(u, 'km_boss_fight_start', [adm, boss]);
    const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id = $1', [f.fight])).rows[0].dps_ceiling;
    await clock(Math.ceil(f.boss_hp / dps) + 1); return rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem('fin')]);
  }
  await clock(86400);
  try {
    await cfgSet({ drop: { gear: 1, cry: 1 } });
    const { u, c } = await setup(50, 100000); const a = await admit(u, c, 'b1', 1); const w = await kill(u, a.admission, 'KM-B020');
    assert.equal(w.outcome, 'won');
    const L = (await owner(`select kind, delta, receipt_id from public.km_comp_ledger where character_id = $1 order by id`, [c])).rows;
    assert.deepEqual(L.map((x) => x.kind), ['item', 'crystal', 'boss_drop']); assert.ok(L.every((x) => x.receipt_id === w.receipt));
    assert.equal((await items(c)).length, 1); assert.equal((await state(c)).crystal, 1);
    // aynı savaş ikinci kez bitirilemez → ikinci ödül yok
    await rejects(rpc(u, 'km_boss_fight_finish', [(await owner(`select id from public.km_boss_fight where character_id = $1`, [c])).rows[0].id, 'won', idem('fin')]), /KM_/);
    assert.equal((await items(c)).length, 1);
    // çanta dolu → Yaban Özü
    await owner(`insert into public.km_comp_item(character_id, slot, rarity) select $1, 'horn', 0 from generate_series(1, 39)`, [c]);
    await cfgSet({ rw: [{ sv: 1, w: [0, 0, 0, 100] }] }); await clock(3600);
    const B2 = await setup(50, 100000); await owner(`insert into public.km_comp_item(character_id, slot, rarity) select $1, 'horn', 0 from generate_series(1, 40)`, [B2.c]);
    const a2 = await admit(B2.u, B2.c, 'b1', 1); await kill(B2.u, a2.admission, 'KM-B020');
    assert.equal((await items(B2.c)).length, 40); assert.equal((await state(B2.c)).essence, 5);
    // şans 0 → hiçbir şey
    await cfgSet({ drop: { gear: 0, cry: 0 } }); const Z = await setup(50, 100000); const a3 = await admit(Z.u, Z.c, 'b1', 1); await kill(Z.u, a3.admission, 'KM-B020');
    assert.equal((await owner(`select count(*)::int n from public.km_comp_ledger where character_id = $1`, [Z.c])).rows[0].n, 0);
  } finally { await cfgSet({ drop: { gear: 0.25, cry: 0.4 }, rw: [{ sv: 1, w: [60, 30, 10, 0] }, { sv: 100, w: [30, 40, 25, 5] }, { sv: 300, w: [10, 35, 40, 15] }] }); }
});

test('C6-S09 yarış: aynı karaktere eşzamanlı 6 kutu isteği (farklı anahtar) → tam 1 başarı, tek ücret; eşzamanlı aynı anahtar → tek makbuz', async () => {
  await clock(86400); const { u, c } = await setup(300); const g0 = await gold(c);
  const rs = await Promise.allSettled(Array.from({ length: 6 }, () => rpc(u, 'km_comp_shop_buy', [c, 'box', idem()])));
  assert.equal(rs.filter((r) => r.status === 'fulfilled').length, 1, JSON.stringify(rs.map((r) => r.reason?.message?.slice(0, 40))));
  assert.equal(await gold(c), g0 - 6 * unit(300)); assert.equal((await items(c)).length, 1);
  const k = idem('same'); const rs2 = await Promise.allSettled(Array.from({ length: 4 }, () => rpc(u, 'km_comp_shop_buy', [c, 'cry', k])));
  const ok = rs2.filter((r) => r.status === 'fulfilled').map((r) => r.value.receipt);
  assert.ok(ok.length >= 1 && new Set(ok).size === 1); assert.equal((await state(c)).crystal, 1);
});
