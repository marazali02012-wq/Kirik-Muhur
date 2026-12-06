'use strict';
// BZ-S08: iki cihaz / ağ kopması / oturum devri — aynı hesabın iki istemcisi aynı anda (ayrı bağlantılar) boss RPC'lerini çağırır.
// Beklenen: ücret bir kez, ödül bir kez, B3 girişi başına tek savaş; kopan istemci aynı anahtarla yeniden denediğinde aynı sonuç.
const test = require('node:test');
const assert = require('node:assert/strict');
const { idem, owner, rpc, newUser, newChar, setClock } = require('./helpers');

let off = 100000;
const clock = async (s) => { off += s; await setClock(off); };
const both = (a, b) => Promise.allSettled([a, b]);
const ok = (rs) => rs.filter((r) => r.status === 'fulfilled').map((r) => r.value);
const bad = (rs) => rs.filter((r) => r.status === 'rejected').map((r) => r.reason.message);
async function setup(lv = 150, g = 100000) {
  const u = await newUser(); const c = await newChar(u);
  await owner('update public.km_character set level = $2 where id = $1', [c, lv]);
  await owner('update public.km_wallet set gold = $2 where character_id = $1', [c, g]);
  return { u, c };
}
const gold = async (c) => +(await owner('select gold from public.km_wallet where character_id = $1', [c])).rows[0].gold;
const loots = async (c) => (await owner('select count(*)::int n from public.km_loot_log where character_id = $1', [c])).rows[0].n;

test.before(async () => { await setClock(off); });

test('BZ-S08a iki cihaz aynı anda B1 bölge 2 girişi (farklı anahtar): ücret bir kez, tek açık giriş', async () => {
  const { u, c } = await setup();
  const rs = await both(rpc(u, 'km_boss_admit', [c, 'b1', '2', idem('A')]), rpc(u, 'km_boss_admit', [c, 'b1', '2', idem('B')]));
  const v = ok(rs);
  assert.ok(v.length >= 1, JSON.stringify(bad(rs)));
  assert.equal(new Set(v.map((x) => x.admission)).size, 1);           // ikisi de başarılıysa aynı giriş (yeniden bağlanma)
  assert.equal(await gold(c), 100000 - 550);
  const open = (await owner("select count(*)::int n from public.km_boss_admission where character_id=$1 and status='open'", [c])).rows[0].n;
  assert.equal(open, 1);
});

test('BZ-S08b aynı savaşın iki cihazdan eşzamanlı bitirilmesi: tek ödül, tek generation artışı', async () => {
  const { u, c } = await setup();
  const a = await rpc(u, 'km_boss_admit', [c, 'b1', '2', idem('A')]);
  const f = await rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B065']);
  const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id = $1', [f.fight])).rows[0].dps_ceiling;
  await clock(Math.ceil(f.boss_hp / dps) + 1);
  const g0 = await gold(c);
  const rs = await both(rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem('A')]), rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem('B')]));
  const won = ok(rs).filter((x) => x.ok !== false && x.loot);
  assert.equal(won.length, 1, JSON.stringify({ ok: ok(rs), bad: bad(rs) }));
  assert.equal(await loots(c), 1);
  assert.equal(await gold(c), g0 + 65);                               // Sv65 × 1.0 garanti altın bir kez
  const gen = (await owner("select generation from public.km_boss_spawn where character_id=$1 and dungeon='b1' and boss_id='KM-B065'", [c])).rows[0].generation;
  assert.equal(gen, 1);
});

test('BZ-S08c iki cihaz aynı boss için eşzamanlı savaş başlatır: en çok biri ödül alır', async () => {
  const { u, c } = await setup();
  const a = await rpc(u, 'km_boss_admit', [c, 'b1', '2', idem('A')]);
  const rs = await both(rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B080']), rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B080']));
  const fights = ok(rs);
  assert.ok(fights.length >= 1);
  const dps = Math.min(...await Promise.all(fights.map(async (f) => +(await owner('select dps_ceiling from public.km_boss_fight where id = $1', [f.fight])).rows[0].dps_ceiling)));
  await clock(Math.ceil(Math.max(...fights.map((f) => f.boss_hp)) / dps) + 1);
  const fin = await Promise.allSettled(fights.map((f) => rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem('F')])));
  assert.equal(ok(fin).filter((x) => x.ok !== false && x.loot).length, 1, JSON.stringify({ ok: ok(fin), bad: bad(fin) }));
  assert.equal(await loots(c), 1);
});

test('BZ-S08d B3: ağ kopması sonrası aynı anahtarla iki cihazdan tekrar: tek giriş, tek hak/2 bilet; girişte tek savaş', async () => {
  const { u, c } = await setup(60);
  const k = idem('B3');
  const rs = await both(rpc(u, 'km_boss_admit', [c, 'b3', 'KM-B050', k]), rpc(u, 'km_boss_admit', [c, 'b3', 'KM-B050', k]));
  const v = ok(rs);
  assert.ok(v.length >= 1, JSON.stringify(bad(rs)));
  assert.equal(new Set(v.map((x) => x.admission)).size, 1);
  const ch = (await owner('select boss_tickets from public.km_character where id=$1', [c])).rows[0];
  assert.equal(ch.boss_tickets, 2);                                    // 4 − 2, bir kez
  const used = (await owner("select count(*)::int n from public.km_boss_admission where character_id=$1 and dungeon='b3'", [c])).rows[0].n;
  assert.equal(used, 1);
  const fs = await both(rpc(u, 'km_boss_fight_start', [v[0].admission, 'KM-B050']), rpc(u, 'km_boss_fight_start', [v[0].admission, 'KM-B050']));
  const fights = ok(fs);
  const n = (await owner('select count(*)::int n from public.km_boss_fight where admission_id = $1', [v[0].admission])).rows[0].n;
  assert.equal(n, 1, JSON.stringify({ fights, bad: bad(fs) }));
});

test('BZ-S08e oturum devri: yeni cihaz epoch alır, eski cihaz profil yazamaz; boss durumu karakterde kalır (devralan aynı girişe ücretsiz bağlanır)', async () => {
  const { u, c } = await setup();
  const s1 = await rpc(u, 'km_session_open', ['deviceAAAA']);
  const a = await rpc(u, 'km_boss_admit', [c, 'b1', '2', idem('A')]);
  const s2 = await rpc(u, 'km_session_open', ['deviceBBBB']);
  assert.equal(s2.epoch, s1.epoch + 1); assert.equal(s2.took_over_from, 'deviceAAAA');
  const rev = (await owner('select revision from public.km_character where id=$1', [c])).rows[0].revision;
  const old = await rpc(u, 'km_save_profile', [c, rev, { ui: 1 }, s1.epoch]);
  assert.equal(old.ok, false); assert.equal(old.error, 'KM_SESSION');
  const g0 = await gold(c);
  const re = await rpc(u, 'km_boss_admit', [c, 'b1', '2', idem('B')]);
  assert.equal(re.admission, a.admission); assert.equal(re.reconnected, true); assert.equal(await gold(c), g0);
});
