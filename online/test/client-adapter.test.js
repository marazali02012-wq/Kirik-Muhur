// İstemci adaptörü ↔ gerçek yerel veritabanı. fetch, PostgREST'i taklit eden bir köprüdür (YEREL EMÜLASYON):
// isteği kullanıcının kimliğiyle `authenticated` rolünde gerçek RPC'ye çevirir. Ağ kopmaları bu köprüde enjekte edilir.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const { Pool } = require('pg');
const KMOnline = require('../client/km-online.js');

const pool = new Pool({ host: process.env.PGHOST || '/tmp', port: +(process.env.PGPORT || 54329),
  database: process.env.PGDATABASE || 'km_test', user: 'postgres', max: 8 });
test.after(() => pool.end());

function bridge(uid, faults = {}) {
  const calls = [];
  const f = async (url, init) => {
    const fn = url.split('/rpc/')[1];
    const args = JSON.parse(init.body);
    calls.push(fn);
    if (faults.dropRequest && faults.dropRequest-- > 0) throw new TypeError('ağ hatası (istek sunucuya ulaşmadı)');
    if (!/^Bearer /.test(init.headers.authorization) || !init.headers.apikey) return { ok: false, status: 401, json: async () => ({ message: 'no auth' }) };
    const keys = Object.keys(args);
    const c = await pool.connect();
    let body, ok = true;
    try {
      await c.query('begin'); await c.query('set local role authenticated');
      await c.query(`select set_config('request.jwt.claims', $1, true)`, [JSON.stringify({ sub: uid })]);
      const sql = `select public.${fn}(${keys.map((k, i) => `${k} => $${i + 1}`).join(',')}) r`;
      body = (await c.query(sql, keys.map((k) => (typeof args[k] === 'object' && args[k] !== null ? JSON.stringify(args[k]) : args[k])))).rows[0].r;
      await c.query('commit');
    } catch (e) { await c.query('rollback'); ok = false; body = { message: e.message }; } finally { c.release(); }
    if (faults.dropResponse && faults.dropResponse-- > 0) throw new TypeError('ağ hatası (yanıt kayboldu, sunucu işledi)');
    return { ok, status: ok ? 200 : 400, json: async () => body };
  };
  f.calls = calls;
  return f;
}
async function user() {
  const id = crypto.randomUUID();
  await pool.query('insert into auth.users(id) values ($1)', [id]);
  return id;
}
const mk = (uid, faults, extra) => KMOnline.create(Object.assign({ enabled: true, url: 'http://yerel', publishableKey: 'sb_publishable_TEST',
  getAccessToken: async () => 'test-token', fetch: bridge(uid, faults), retries: 0 }, extra));

test('kapalı bayrak: hiçbir ağ çağrısı yapılmaz (yerel oyun varsayılanı)', async () => {
  const f = bridge(crypto.randomUUID());
  const c = KMOnline.create({ fetch: f, getAccessToken: async () => 't' });
  await assert.rejects(c.claimMission('x', 1), /KM_OFFLINE/);
  assert.equal(f.calls.length, 0);
  assert.equal(c.rewardsFrozen(), true);
  assert.equal(c.pendingCount(), 0); // kapalıyken bekleyen işlem birikmez
});

test('N11 yanıt kayboldu (sunucu işledi): ödül dondurulur, makbuzla aynı sonuç, altın bir kez', async () => {
  const uid = await user();
  const ok = mk(uid);
  const ch = (await ok.createCharacter(1, 'Ayla', 'okcu', 'kadin')).character_id;
  const faults = { dropResponse: 1 };
  const c = mk(uid, faults);
  await assert.rejects(c.claimMission(ch, 1), /KM_UNKNOWN/);
  assert.equal(c.status, 'unknown'); assert.equal(c.rewardsFrozen(), true); assert.equal(c.pendingCount(), 1);
  const [r] = await c.resolvePending();
  assert.equal(r.result.mission, 1); assert.equal(c.status, 'online'); assert.equal(c.pendingCount(), 0);
  const g = (await pool.query('select gold from public.km_wallet where character_id = $1', [ch])).rows[0].gold;
  assert.equal(Number(g), 100);
});

test('N11 istek ulaşmadı: makbuz yok → aynı anahtarla yeniden gönderilir, tek ödül', async () => {
  const uid = await user();
  const ch = (await mk(uid).createCharacter(1, 'Doruk', 'savasci', 'erkek')).character_id;
  const c = mk(uid, { dropRequest: 1 });
  await assert.rejects(c.claimMission(ch, 1), /KM_UNKNOWN/);
  const [r] = await c.resolvePending();
  assert.equal(r.result.ok, true);
  const n = (await pool.query(`select count(*)::int n from public.km_receipt where character_id = $1 and op = 'claim_mission'`, [ch])).rows[0].n;
  assert.equal(n, 1);
});

test('otomatik yeniden deneme aynı idempotency anahtarını kullanır', async () => {
  const uid = await user();
  const ch = (await mk(uid).createCharacter(1, 'Eren', 'buyucu', 'erkek')).character_id;
  const c = mk(uid, { dropResponse: 1 }, { retries: 2 });
  const r = await c.claimMission(ch, 1);
  assert.equal(r.replayed, true); // 2. deneme sunucudaki ilk makbuzu aldı
  assert.equal(c.status, 'online');
});

test('kesin sunucu reddi yeniden denenmez ve bekleyen kuyruğa kalmaz', async () => {
  const uid = await user();
  const ch = (await mk(uid).createCharacter(1, 'Sena', 'okcu', 'kadin')).character_id;
  const f = bridge(uid);
  const c = KMOnline.create({ enabled: true, url: 'u', publishableKey: 'k', getAccessToken: async () => 't', fetch: f, retries: 3 });
  await assert.rejects(c.claimMission(ch, 2), (e) => e.code === 'KM_LOCKED');
  assert.equal(f.calls.length, 1); assert.equal(c.pendingCount(), 0);
});

test('N13 aynı hesap iki cihaz: aynı görevi eşzamanlı teslim → tek ödül, diğeri KM_ALREADY', async () => {
  const uid = await user();
  const ch = (await mk(uid).createCharacter(1, 'Toprak', 'savasci', 'erkek')).character_id;
  const d1 = mk(uid), d2 = mk(uid);
  const res = await Promise.allSettled([d1.claimMission(ch, 1), d2.claimMission(ch, 1)]);
  assert.equal(res.filter((r) => r.status === 'fulfilled').length, 1);
  assert.equal(res.find((r) => r.status === 'rejected').reason.code, 'KM_ALREADY');
  // Cihaz 2 profili eski revizyonla yazamaz.
  const rev = Number((await pool.query('select revision from public.km_character where id = $1', [ch])).rows[0].revision);
  assert.equal((await d1.saveProfile(ch, rev, { tema: 'koyu' })).ok, true);
  assert.equal((await d2.saveProfile(ch, rev, { tema: 'acik' })).error, 'KM_STALE');
});
