'use strict';
// C01 sunucu adayı — gerçek yerel PostgreSQL 16 (Supabase emülasyonu, online/test/local-db.sh). Bulut Supabase DEĞİL.
// RED: yalnız 0001–0008 uygulanmış veritabanında çalıştırılır → başarısız olmalı.
// GREEN: c01_yildiz_siniri.sql uygulandıktan sonra → geçmeli.
const test = require('node:test');
const assert = require('node:assert/strict');
const H = require('../../../online/test/helpers');
const { idem, owner, rpc, newUser, newChar, setClock, rejects } = H;

let off = 40 * 86400;
const clock = async (s) => { off += s; await setClock(off); };
const level = (c, lv) => owner('update public.km_character set level = $2 where id = $1', [c, lv]);
const model = (m) => owner(`update km_private.config set value = value || $1::jsonb where key = 'loot_model'`, [JSON.stringify(m)]);

test.before(async () => { await setClock(off); });
test.after(async () => {
  await model({ enabled: false, fragment_n: 5, pity_runs: null });
  await owner(`update public.km_boss_loot set gear_ppm = 700000, rarity_w = '{30,30,22,13,5}' where loot_version='loot-v1' and dungeon='b3'`);
  await H.pool.end();
});

test('S01 loot_roll: zorlanmış en yüksek zar (B1/B2/B3, Sv35–500) yıldızlıysa yalnız 2★', async () => {
  const r = await owner(`select d, lv, (km_private.loot_roll(d, 'loot-v1', lv, null, array[0,0,0.99999,0.99999,0.5,0.5,0.5,0.5]::numeric[])->'gear') g
    from unnest(array['b1','b2','b3']) d, unnest(array[35,150,300,500]) lv`);
  const bad = r.rows.filter((x) => x.g && +x.g.stars !== 2);
  assert.equal(r.rows.every((x) => x.g && x.g.rarity === 5), true);
  assert.deepEqual(bad.map((x) => [x.d, x.lv, x.g.stars]), []);
  const two = r.rows.filter((x) => +x.g.stars === 2).length;
  assert.ok(two > 0, 'kırmızı 2★ hâlâ düşebilmeli');
});

test('S02 loot_roll: 20000 rastgele zar, Sv500 B3 — 1★ ve 3★+ yok', async () => {
  const r = await owner(`select (g->>'stars')::int s, (g->>'rarity')::int rar, count(*)::int n from (
     select km_private.loot_roll('b3', 'loot-v1', 500, null, array[random(),random(),random(),random(),random(),random(),random(),random()]::numeric[])->'gear' g
     from generate_series(1, 20000)) x where g is not null group by 1, 2`);
  const max = Math.max(...r.rows.map((x) => x.s));
  assert.ok(max <= 2, 'en yüksek yıldız ' + max);
  assert.equal(r.rows.filter((x) => x.s === 1).length, 0, '1★ düşmemeli');
});

test('S02b aynı 5000 zar: özgün 0004 fonksiyonuna göre yalnız yıldız: 0★ aynı, yıldızlı → 2★ (K<4 → 0★); yuva/kademe/nadirlik/altın/malzeme aynı', async () => {
  const fs = require('fs'), path = require('path');
  const src = fs.readFileSync(path.join(__dirname, '../../../online/supabase/migrations/20261206000004_boss.sql'), 'utf8');
  const i = src.indexOf('create or replace function km_private.loot_roll'), j = src.indexOf('end $$;', i) + 'end $$;'.length;
  await owner(src.slice(i, j).replace('km_private.loot_roll(', 'km_private.loot_roll_c01_orig('));
  try {
    const r = await owner(`with u as (select g, array[0, random(), random(), random(), random(), random(), random(), random()]::numeric[] a from generate_series(1, 5000) g),
        lv as (select unnest(array[11, 16, 35, 150, 300, 500]) l)
      select l, km_private.loot_roll('b3', 'loot-v1', l, null, a) p, km_private.loot_roll_c01_orig('b3', 'loot-v1', l, null, a) o from u, lv`);
    let diff = 0, clamped = 0;
    for (const { p, o } of r.rows) {
      const exp = JSON.parse(JSON.stringify(o));
      if (exp.gear && exp.gear.stars > 0 && exp.gear.stars !== 2) { exp.gear.stars = exp.gear.tier >= 4 ? 2 : 0; clamped++; }
      if (JSON.stringify(exp) !== JSON.stringify(p)) diff++;
    }
    assert.equal(diff, 0);
    assert.ok(clamped > 0, 'özgün fonksiyon 3★+ üretmeli (RED kanıtı): ' + clamped);
  } finally { await owner('drop function if exists km_private.loot_roll_c01_orig(text, text, integer, text[], numeric[])'); }
});

test('S01b düşük kademe: Sv16 (K4) 1★ zarı → 2★; Sv11 (K3) → yıldızsız Kadim', async () => {
  const r = await owner(`select lv, (km_private.loot_roll('b3', 'loot-v1', lv, null, array[0,0,0.99999,0,0.5,0.5,0.5,0.5]::numeric[])->'gear') g from unnest(array[11,16]) lv order by lv`);
  assert.deepEqual(r.rows.map((x) => [x.lv, x.g.tier, x.g.rarity, x.g.stars]), [[11, 3, 5, 0], [16, 4, 5, 2]]);
});

test('S03 parça üretimi: 3★ doğrudan üretim reddedilir, 2★ çalışır, tüketim yok', async () => {
  await model({ enabled: true, fragment_n: 1, pity_runs: null });
  const u = await newUser(); const c = await newChar(u); await level(c, 400);
  await rpc(u, 'km_gear_target_set', [c, 'ring', idem()]);
  await owner(`insert into public.km_gear_fragment(character_id, star, count) values ($1, 3, 5), ($1, 2, 5)`, [c]);
  await rejects(rpc(u, 'km_gear_fragment_craft', [c, 3, idem()]), /KM_LOCKED/);
  const left3 = +(await owner('select count from public.km_gear_fragment where character_id=$1 and star=3', [c])).rows[0].count;
  assert.equal(left3, 5, 'reddedilen işlem parça tüketmemeli');
  const ok = await rpc(u, 'km_gear_fragment_craft', [c, 2, idem()]);
  assert.equal(ok.ok, true);
  const st = (await owner(`select max((attrs->>'stars')::int) s from public.km_item where character_id=$1 and code like 'gear.%'`, [c])).rows[0].s;
  assert.equal(st, 2);
});

test('S04 garanti (pity): Sv400 karakterde garanti eşyası en çok 2★', async () => {
  await model({ enabled: true, fragment_n: 5, pity_runs: 1 });
  await owner(`update public.km_boss_loot set gear_ppm = 0 where loot_version='loot-v1' and dungeon='b3'`);
  const u = await newUser(); const c = await newChar(u); await level(c, 400);
  await rpc(u, 'km_gear_target_set', [c, 'weapon', idem()]);
  const a = await rpc(u, 'km_boss_admit', [c, 'b3', 'KM-B020', idem('ad')]);
  const f = await rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B020']);
  const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id=$1', [f.fight])).rows[0].dps_ceiling;
  await clock(Math.ceil(f.boss_hp / dps) + 1);
  const fin = await rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem('fin')]);
  assert.equal(fin.ok !== false, true);
  const items = (await owner(`select attrs from public.km_item where character_id=$1 and code like 'gear.weapon.%'`, [c])).rows;
  assert.equal(items.length, 1, 'garanti bir eşya vermeli');
  assert.equal(items[0].attrs.stars, 2);
  assert.equal(items[0].attrs.source, 'pity');
});

test('S06 3★+ parçalar silinmez: üretim reddi parça sayısını değiştirmez, kayıt kalır', async () => {
  await model({ enabled: true, fragment_n: 2, pity_runs: null });
  const u = await newUser(); const c = await newChar(u); await level(c, 500);
  await rpc(u, 'km_gear_target_set', [c, 'helm', idem()]);
  await owner(`insert into public.km_gear_fragment(character_id, star, count) values ($1, 3, 7), ($1, 4, 4), ($1, 5, 2)`, [c]);
  for (const s of [3, 4, 5]) await rejects(rpc(u, 'km_gear_fragment_craft', [c, s, idem()]), /KM_LOCKED/);
  const left = (await owner('select star, count from public.km_gear_fragment where character_id=$1 order by star', [c])).rows.map((x) => [x.star, x.count]);
  assert.deepEqual(left, [[3, 7], [4, 4], [5, 2]]);
});

test('S05 eski kazanılmış 3–5★ eşyalara dokunulmaz', async () => {
  const u = await newUser(); const c = await newChar(u); await level(c, 500);
  const ins = await owner(`insert into public.km_item(character_id, code, location, attrs) values
     ($1, 'gear.legs.t24', 'bag', '{"slot":"legs","tier":24,"rarity":5,"stars":5}'),
     ($1, 'gear.ring.t12', 'bag', '{"slot":"ring","tier":12,"rarity":5,"stars":4}') returning id`, [c]);
  const r = (await owner(`select (attrs->>'stars')::int s from public.km_item where id = any($1::uuid[]) order by 1`, [ins.rows.map((x) => x.id)])).rows;
  assert.deepEqual(r.map((x) => x.s), [4, 5]);
  const cap = (await owner(`select km_private.cfg('gear_rules')->>'direct_star_cap' v`)).rows[0].v;
  assert.equal(cap, '2');
});
