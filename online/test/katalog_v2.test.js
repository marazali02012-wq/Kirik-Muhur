'use strict';
// V30 TASLAK (O40) — migration 0008: boss-v2 kataloğu (Sv151–500 + Peri). Canlı katalog boss-v1 kalır.
const test = require('node:test');
const assert = require('node:assert/strict');
const { idem, owner, rpc, newUser, newChar, rejects } = require('./helpers');
const cfg = async () => (await owner(`select value from km_private.config where key='boss'`)).rows[0].value;
const setCat = (v) => owner(`update km_private.config set value = value || jsonb_build_object('catalog_version', $1::text) where key='boss'`, [v]);

test.after(async () => { await setCat('boss-v1'); });

test('V30-K01 canlı katalog değişmedi; boss-v2 tüm bölgeleri kapsar, seviye bölge sınırında, yeniden doğma azalmaz, her ailede evrim özü', async () => {
  assert.equal((await cfg()).catalog_version, 'boss-v1');
  assert.equal((await owner(`select count(*)::int n from public.km_boss_catalog where catalog_version='boss-v1'`)).rows[0].n, 8);
  const r = (await owner(`select c.*, r.min_level, r.max_level from public.km_boss_catalog c join public.km_boss_region r using (region_id)
    where catalog_version='boss-v2' order by level, boss_id`)).rows;
  assert.equal(r.length, 30);
  for (const reg of [1, 2, 3, 4, 5, 6, 7]) assert.ok(r.filter((x) => x.region_id === reg).length >= 3, 'bölge ' + reg);
  for (const x of r) {
    assert.ok(x.level >= x.min_level && x.level <= x.max_level, x.boss_id);
    if (x.level > 150) assert.ok(x.b2_extras.some((e) => ['pet_evo', 'mount_evo', 'wing_essence'].includes(e)), x.boss_id);
  }
  for (let i = 1; i < r.length; i++) assert.ok(r[i].respawn_s >= r[i - 1].respawn_s, r[i].boss_id);
  assert.equal(new Set(r.map((x) => x.name)).size, r.length);                 // ad tekrarı yok
});

test('V30-K02 boss-v2 seçilirse: Sv300 B3 KM-B300 girer, R16 ganimeti 4★ üretebilir; Sv299 giremez; Peri bossu B3 dışı', async () => {
  await setCat('boss-v2');
  const u = await newUser(); const c = await newChar(u);
  await owner('update public.km_character set level = 299 where id = $1', [c]);
  await rejects(rpc(u, 'km_boss_admit', [c, 'b3', 'KM-B300', idem()]), /KM_LOCKED/);
  await rejects(rpc(u, 'km_boss_admit', [c, 'b3', 'KM-B501', idem()]), /KM_CONTENT|KM_INPUT|KM_LOCKED|bulunamad|yok/);
  await owner('update public.km_character set level = 300 where id = $1', [c]);
  const a = await rpc(u, 'km_boss_admit', [c, 'b3', 'KM-B300', idem()]); assert.equal(a.ok, true);
  const loot = (await owner(`select km_private.loot_roll('b3','loot-v1',300,null,array[0,0,0.999,0.999,0,0,0,0]::numeric[]) l`)).rows[0].l;
  assert.deepEqual([loot.tier, loot.gear.rarity, loot.gear.stars], [16, 5, 4]);
  const l5 = (await owner(`select km_private.loot_roll('b3','loot-v1',500,null,array[0,0,0.999,0.9999,0,0,0,0]::numeric[]) l`)).rows[0].l;
  assert.deepEqual([l5.tier, l5.gear.stars], [24, 5]);
  await setCat('boss-v1');
});
