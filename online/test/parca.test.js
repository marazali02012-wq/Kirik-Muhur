'use strict';
// V30 TASLAK (O39) — migration 0007: Kadim parça modeli (B) + B3 garanti sayacı. Yerel PostgreSQL emülasyonu.
const test = require('node:test');
const assert = require('node:assert/strict');
const { idem, owner, rpc, as, newUser, newChar, setClock, rejects } = require('./helpers');

let off = 10 * 86400;
const clock = async (s) => { off += s; await setClock(off); };
const level = (c, lv) => owner('update public.km_character set level = $2 where id = $1', [c, lv]);
const model = (m) => owner(`update km_private.config set value = value || $1::jsonb where key = 'loot_model'`, [JSON.stringify(m)]);
const kadim = async (c, stars, loc = 'bag', slot = 'ring', rarity = 5) => (await owner(
  `insert into public.km_item(character_id, code, location, attrs) values ($1, $2, $3, $4) returning id`,
  [c, `gear.${slot}.t6`, loc, JSON.stringify({ slot, tier: 6, rarity, stars })])).rows[0].id;
const frags = async (c, s) => +((await owner('select count from public.km_gear_fragment where character_id=$1 and star=$2', [c, s])).rows[0]?.count || 0);
async function setup(lv = 60) { const u = await newUser(); const c = await newChar(u); await level(c, lv); return { u, c }; }
async function b3win(u, c, boss = 'KM-B020') {
  const a = await rpc(u, 'km_boss_admit', [c, 'b3', boss, idem('ad')]);
  const f = await rpc(u, 'km_boss_fight_start', [a.admission, boss]);
  const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id=$1', [f.fight])).rows[0].dps_ceiling;
  await clock(Math.ceil(f.boss_hp / dps) + 1);
  return rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem('fin')]);
}

test.before(async () => { await setClock(off); await model({ enabled: false, fragment_n: 5, pity_runs: null }); });
test.after(async () => {
  await model({ enabled: false, fragment_n: 5, pity_runs: null });
  await owner(`update public.km_boss_loot set gear_ppm = 700000, rarity_w = '{30,30,22,13,5}' where loot_version='loot-v1' and dungeon='b3'`);
});

test('V30-P01 güvenlik: RLS, istemci parça/sayaç yazamaz, özel fonksiyon kapalı, model kapalıyken parçalama/üretim yok', async () => {
  const t = await owner(`select relname, relrowsecurity from pg_class where relname in ('km_gear_fragment','km_loot_pity')`);
  assert.equal(t.rows.length, 2); assert.ok(t.rows.every((r) => r.relrowsecurity));
  const { u, c } = await setup();
  await rejects(as(u, 'insert into public.km_gear_fragment(character_id, star, count) values ($1, 5, 999)', [c]), /permission denied/);
  await rejects(as(u, 'insert into public.km_loot_pity(character_id, b3_runs) values ($1, 999)', [c]), /permission denied/);
  await rejects(as(u, `select km_private.grant_kadim($1, 'ring', 5, null, 'hile')`, [c]), /permission denied/);
  await rejects(as(u, `update km_private.config set value = '{"enabled":true}' where key = 'loot_model'`), /permission denied/);
  const it = await kadim(c, 2);
  await rejects(rpc(u, 'km_gear_salvage', [c, it, idem()]), /KM_DISABLED/);
  await rejects(rpc(u, 'km_gear_fragment_craft', [c, 2, idem()]), /KM_DISABLED/);
  // hedef yuva model kapalıyken de seçilebilir; geçersiz yuva red
  assert.equal((await rpc(u, 'km_gear_target_set', [c, 'weapon', idem()])).target_slot, 'weapon');
  await rejects(rpc(u, 'km_gear_target_set', [c, 'kanat', idem()]), /KM_INPUT/);
});

test('V30-P02 parçalama: yalnız kendi, kuşanılmamış, Kadim ≥1★ eşya; makbuz tekrarı çift parça vermez', async () => {
  await model({ enabled: true, fragment_n: 3, pity_runs: null });
  const { u, c } = await setup(); const B = await setup();
  const it = await kadim(c, 2); const k = idem('sv');
  const r1 = await rpc(u, 'km_gear_salvage', [c, it, k]); const r2 = await rpc(u, 'km_gear_salvage', [c, it, k]);
  assert.equal(r1.fragments, 1); assert.equal(r2.replayed, true); assert.equal(await frags(c, 2), 1);
  assert.equal((await owner('select count(*)::int n from public.km_item where id=$1', [it])).rows[0].n, 0);
  await rejects(rpc(u, 'km_gear_salvage', [c, it, idem()]), /KM_FORBIDDEN/);                    // silinmiş eşya tekrar parçalanamaz
  await rejects(rpc(u, 'km_gear_salvage', [c, await kadim(c, 3, 'equip'), idem()]), /KM_CONFLICT/);
  await rejects(rpc(u, 'km_gear_salvage', [c, await kadim(c, 0), idem()]), /KM_INPUT/);         // Kadim 0★
  await rejects(rpc(u, 'km_gear_salvage', [c, await kadim(c, 2, 'bag', 'ring', 4), idem()]), /KM_INPUT/);   // Efsanevi
  await rejects(rpc(u, 'km_gear_salvage', [c, await kadim(B.c, 2), idem()]), /KM_FORBIDDEN/);  // başkasının eşyası
  await rejects(rpc(B.u, 'km_gear_salvage', [c, await kadim(c, 2), idem()]), /KM_FORBIDDEN/);  // başkasının karakteri
  const led = await owner(`select kind, delta from public.km_ledger where receipt_id=$1 order by id`, [r1.receipt]);
  assert.deepEqual(led.rows.map((x) => [x.kind, +x.delta]), [['item', -1], ['fragment', 1]]);
});

test('V30-P03 üretim: N parça → hedef yuvaya Kadim; yasal olmayan yıldız tam geri alınır; yetersiz parça ve hedefsiz red', async () => {
  await model({ enabled: true, fragment_n: 3, pity_runs: null });
  const { u, c } = await setup(60);                                     // Sv60 → R6 → en çok 3★
  await rejects(rpc(u, 'km_gear_fragment_craft', [c, 3, idem()]), /KM_INPUT: önce hedef/);
  await rpc(u, 'km_gear_target_set', [c, 'helm', idem()]);
  await owner(`insert into public.km_gear_fragment values ($1, 3, 3), ($1, 4, 9)`, [c]);
  await rejects(rpc(u, 'km_gear_fragment_craft', [c, 4, idem()]), /KM_LOCKED/);               // R6'da 4★ yok
  assert.equal(await frags(c, 4), 9);                                                           // parça harcanmadı
  assert.equal((await owner(`select count(*)::int n from public.km_receipt where character_id=$1 and op='gear_craft'`, [c])).rows[0].n, 0);
  const k = idem('cr'); const r = await rpc(u, 'km_gear_fragment_craft', [c, 3, k]);
  assert.deepEqual([r.gear.slot, r.gear.tier, r.gear.rarity, r.gear.stars, r.gear.source], ['helm', 6, 5, 3, 'fragment']);
  assert.equal((await rpc(u, 'km_gear_fragment_craft', [c, 3, k])).replayed, true);
  assert.equal(await frags(c, 3), 0);
  await rejects(rpc(u, 'km_gear_fragment_craft', [c, 3, idem()]), /KM_FUNDS/);
  const it = await owner(`select attrs from public.km_item where character_id=$1 and attrs->>'source'='fragment'`, [c]);
  assert.equal(it.rows.length, 1);
  await level(c, 400); await rpc(u, 'km_gear_fragment_craft', [c, 4, idem()]);               // R20 → 4★ yasal
  assert.equal(await frags(c, 4), 6);
});

test('V30-P04 garanti: B3 zaferinde Kadim yoksa sayaç; eşikte hedef yuvaya Kadim (yasal en yüksek − 1); Kadim düşerse sıfır; kapalıysa işlemez', async () => {
  await owner(`update public.km_boss_loot set gear_ppm = 0 where loot_version='loot-v1' and dungeon='b3'`);
  const { u, c } = await setup(60);
  await model({ enabled: false, fragment_n: 3, pity_runs: 2 });
  await rpc(u, 'km_gear_target_set', [c, 'boots', idem()]);
  await b3win(u, c);
  assert.equal(+(await owner('select b3_runs from public.km_loot_pity where character_id=$1', [c])).rows[0].b3_runs, 0);   // kapalı
  await model({ enabled: true, fragment_n: 3, pity_runs: 2 });
  await b3win(u, c);
  assert.equal(+(await owner('select b3_runs from public.km_loot_pity where character_id=$1', [c])).rows[0].b3_runs, 1);
  await clock(86400);                                                   // ertesi gün: haklar yenilenir
  const w = await b3win(u, c);
  const p = (await owner('select b3_runs, granted from public.km_loot_pity where character_id=$1', [c])).rows[0];
  assert.deepEqual([+p.b3_runs, +p.granted], [0, 1]);
  const g = (await owner(`select attrs from public.km_item where receipt_id=$1 and attrs->>'source'='pity'`, [w.receipt])).rows;
  assert.equal(g.length, 1); assert.deepEqual([g[0].attrs.slot, g[0].attrs.rarity, g[0].attrs.stars, g[0].attrs.tier], ['boots', 5, 2, 6]);
  assert.equal((await owner(`select count(*)::int n from public.km_ledger where receipt_id=$1 and kind='pity'`, [w.receipt])).rows[0].n, 1);
  // Kadim düşen zafer sayacı sıfırlar, garanti vermez
  await owner(`update public.km_boss_loot set gear_ppm = 1000000, rarity_w = '{0,0,0,0,1}' where loot_version='loot-v1' and dungeon='b3'`);
  await b3win(u, c);
  const q = (await owner('select b3_runs, granted from public.km_loot_pity where character_id=$1', [c])).rows[0];
  assert.deepEqual([+q.b3_runs, +q.granted], [0, 1]);
});

test('V30-P05 RED: B1/B2 zaferleri sayacı değiştirmez; istemci başka karakterin hedefini değiştiremez; VIP ek garanti vermez', async () => {
  await model({ enabled: true, fragment_n: 3, pity_runs: 2 });
  await owner(`update public.km_boss_loot set gear_ppm = 0 where loot_version='loot-v1' and dungeon in ('b1','b3')`);
  const { u, c } = await setup(60); const B = await setup(60);
  await rejects(rpc(B.u, 'km_gear_target_set', [c, 'ring', idem()]), /KM_FORBIDDEN/);
  await rpc(u, 'km_gear_target_set', [c, 'ring', idem()]);
  const a = await rpc(u, 'km_boss_admit', [c, 'b1', '1', idem('ad')]);
  const f = await rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B020']);
  const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id=$1', [f.fight])).rows[0].dps_ceiling;
  await clock(Math.ceil(f.boss_hp / dps) + 1); await rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem()]);
  await rpc(u, 'km_boss_leave', [a.admission]);
  assert.equal(+(await owner('select b3_runs from public.km_loot_pity where character_id=$1', [c])).rows[0].b3_runs, 0);
  await owner(`update public.km_boss_loot set gear_ppm = 300000 where loot_version='loot-v1' and dungeon='b1'`);
  await owner(`insert into public.km_vip_entitlement(user_id, vip) values ($1, 7)`, [u]);
  await b3win(u, c); await clock(86400); await b3win(u, c);
  assert.equal(+(await owner('select granted from public.km_loot_pity where character_id=$1', [c])).rows[0].granted, 1);   // VIP7 = VIP0 eşiği
});
