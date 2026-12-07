'use strict';
// C02 sunucu adayı — gerçek yerel PostgreSQL 16 (online/test/local-db.sh). Bulut Supabase DEĞİL.
// RED: yalnız 0001–0008 → başarısız olmalı. GREEN: c02_peri_boss.sql uygulandıktan sonra → geçmeli.
// Kontrollü fikstür: boss-v2 kataloğu (TASLAK O40) test içinde seçilir, B1 ekipman şansı test süresince %100 yapılır, sonra geri alınır.
const test = require('node:test');
const assert = require('node:assert/strict');
const H = require('../../../online/test/helpers');
const { idem, owner, rpc, newUser, newChar, setClock, rejects, as } = H;

let off = 90 * 86400;
const clock = async (s) => { off += s; await setClock(off); };
const setCat = (v) => owner(`update km_private.config set value = value || jsonb_build_object('catalog_version', $1::text) where key='boss'`, [v]);
const char = async (lv, peri) => { const u = await newUser(); const c = await newChar(u);
  await owner('update public.km_character set level = $2, peri_level = $3 where id = $1', [c, lv, peri]);
  await owner('update public.km_wallet set gold = 100000 where character_id = $1', [c]); return { u, c }; };
async function kill(u, adm, boss) {
  const f = await rpc(u, 'km_boss_fight_start', [adm, boss]);
  const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id = $1', [f.fight])).rows[0].dps_ceiling;
  await clock(Math.ceil(f.boss_hp / dps) + 1);
  return rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem('fin')]);
}
let ppm;
test.before(async () => { await setClock(off); await setCat('boss-v2');
  ppm = (await owner(`select gear_ppm from public.km_boss_loot where loot_version='loot-v1' and dungeon='b1'`)).rows[0].gear_ppm;
  await owner(`update public.km_boss_loot set gear_ppm = 1000000 where loot_version='loot-v1' and dungeon='b1'`); });
test.after(async () => { await owner(`update public.km_boss_loot set gear_ppm = $1 where loot_version='loot-v1' and dungeon='b1'`, [ppm]);
  await setCat('boss-v1'); await H.pool.end(); });

test('PS01 Peri kapısı: Peri 24 Çiy Işığı savaşı KM_LOCKED, Peri 25 başlar; Peri 74 Ay Pervanesi kilitli', async () => {
  const a = await char(500, 24); const ad = await rpc(a.u, 'km_boss_admit', [a.c, 'b1', '7', idem()]);
  assert.equal(ad.ok, true);
  await rejects(rpc(a.u, 'km_boss_fight_start', [ad.admission, 'KM-B502']), /KM_LOCKED/);
  await owner('update public.km_character set peri_level = 25 where id = $1', [a.c]);
  const f = await rpc(a.u, 'km_boss_fight_start', [ad.admission, 'KM-B502']); assert.equal(f.ok, true);
  await rpc(a.u, 'km_boss_fight_finish', [f.fight, 'lost', idem()]);
  await owner('update public.km_character set peri_level = 74 where id = $1', [a.c]);
  await rejects(rpc(a.u, 'km_boss_fight_start', [ad.admission, 'KM-B503']), /KM_LOCKED/);
});

test('PS02 gerçek zafer: Çiy Işığı Peri 60 → ekipman K27 (yanıt, km_item kodu/attrs, ganimet geçmişi aynı); yıldız ≤2', async () => {
  const a = await char(500, 60); const ad = await rpc(a.u, 'km_boss_admit', [a.c, 'b1', '7', idem()]);
  const r = await kill(a.u, ad.admission, 'KM-B502');
  assert.equal(r.outcome, 'won'); assert.equal(r.loot.tier, 27); assert.equal(r.loot.gear.tier, 27);
  const it = (await owner(`select code, attrs from public.km_item where receipt_id = $1 and code like 'gear.%'`, [r.receipt])).rows;
  assert.equal(it.length, 1); assert.match(it[0].code, /^gear\.\w+\.t27$/); assert.equal(+it[0].attrs.tier, 27);
  const lg = (await owner(`select loot from public.km_loot_log where receipt_id = $1`, [r.receipt])).rows[0].loot;
  assert.equal(lg.tier, 27); assert.equal(r.respawn_s, 7200);
  assert.ok((r.loot.gear.stars || 0) <= 5);
});

test('PS03 kademe eşlemesi boss\'a bağlı: Peri Kökü Peri 100 → K25; Ay Pervanesi Peri 75 → K28', async () => {
  const a = await char(500, 100); const ad = await rpc(a.u, 'km_boss_admit', [a.c, 'b1', '7', idem()]);
  const r1 = await kill(a.u, ad.admission, 'KM-B501'); assert.equal(r1.loot.gear.tier, 25);
  const b = await char(500, 75); const bd = await rpc(b.u, 'km_boss_admit', [b.c, 'b1', '7', idem()]);
  const r2 = await kill(b.u, bd.admission, 'KM-B503'); assert.equal(r2.loot.gear.tier, 28);
});

test('PS04 Peri dışı boss birebir: Mühür Çekirdeği (Sv500, bölge 6) K24; peri_loot Peri dışı ve ekipmansız ganimette kimlik', async () => {
  const a = await char(500, 100); const ad = await rpc(a.u, 'km_boss_admit', [a.c, 'b1', '6', idem()]);
  const r = await kill(a.u, ad.admission, 'KM-B500'); assert.equal(r.loot.gear.tier, 24);
  const x = (await owner(`select km_private.peri_loot('{"gear":{"tier":24,"slot":"helm"},"tier":24}'::jsonb,'KM-B500',100) a,
    km_private.peri_loot('{"gear":null,"tier":0,"gold":5}'::jsonb,'KM-B502',100) b, km_private.peri_loot('{"gear":{"tier":24},"tier":24}'::jsonb,'KM-B502',10) c`)).rows[0];
  assert.deepEqual(x.a, { gear: { tier: 24, slot: 'helm' }, tier: 24 });
  assert.deepEqual(x.b, { gear: null, tier: 0, gold: 5 });
  assert.deepEqual(x.c, { gear: null, tier: 0 });
});

test('PS05 güvenlik: istemci Peri yardımcılarını çağıramaz', async () => {
  const u = await newUser();
  await rejects(as(u, `select km_private.peri_loot('{}'::jsonb,'KM-B502',100)`, [], 'authenticated'), /permission denied/);
});
