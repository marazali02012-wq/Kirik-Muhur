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
  accountId: uid, getAccessToken: async () => 'e30.'+Buffer.from(JSON.stringify({sub:uid})).toString('base64url')+'.mock', fetch: bridge(uid, faults), retries: 0 }, extra));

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
  const ch = (await ok.createCharacter(1, 'Ayla', 'scout', 'f')).character_id;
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
  const ch = (await mk(uid).createCharacter(1, 'Doruk', 'guardian', 'm')).character_id;
  const c = mk(uid, { dropRequest: 1 });
  await assert.rejects(c.claimMission(ch, 1), /KM_UNKNOWN/);
  const [r] = await c.resolvePending();
  assert.equal(r.result.ok, true);
  const n = (await pool.query(`select count(*)::int n from public.km_receipt where character_id = $1 and op = 'claim_mission'`, [ch])).rows[0].n;
  assert.equal(n, 1);
});

test('otomatik yeniden deneme aynı idempotency anahtarını kullanır', async () => {
  const uid = await user();
  const ch = (await mk(uid).createCharacter(1, 'Eren', 'weaver', 'm')).character_id;
  const c = mk(uid, { dropResponse: 1 }, { retries: 2 });
  const r = await c.claimMission(ch, 1);
  assert.equal(r.replayed, true); // 2. deneme sunucudaki ilk makbuzu aldı
  assert.equal(c.status, 'online');
});

test('kesin sunucu reddi yeniden denenmez ve bekleyen kuyruğa kalmaz', async () => {
  const uid = await user();
  const ch = (await mk(uid).createCharacter(1, 'Sena', 'scout', 'f')).character_id;
  const f = bridge(uid);
  const c = KMOnline.create({ enabled: true, url: 'u', publishableKey: 'k', accountId: uid, getAccessToken: async () => 'e30.'+Buffer.from(JSON.stringify({sub:uid})).toString('base64url')+'.mock', fetch: f, retries: 3 });
  await assert.rejects(c.claimMission(ch, 2), (e) => e.code === 'KM_LOCKED');
  assert.equal(f.calls.length, 1); assert.equal(c.pendingCount(), 0);
});

test('N13 aynı hesap iki cihaz: aynı görevi eşzamanlı teslim → tek ödül, diğeri KM_ALREADY', async () => {
  const uid = await user();
  const ch = (await mk(uid).createCharacter(1, 'Toprak', 'guardian', 'm')).character_id;
  const d1 = mk(uid), d2 = mk(uid);
  const res = await Promise.allSettled([d1.claimMission(ch, 1), d2.claimMission(ch, 1)]);
  assert.equal(res.filter((r) => r.status === 'fulfilled').length, 1);
  assert.equal(res.find((r) => r.status === 'rejected').reason.code, 'KM_ALREADY');
  // Tek yazıcı: cihaz 2 oturumu devralınca cihaz 1'in profil yazımı reddedilir.
  await d1.sessionOpen('cihaz-telefon-01');
  const rev = Number((await pool.query('select revision from public.km_character where id = $1', [ch])).rows[0].revision);
  assert.equal((await d1.saveProfile(ch, rev, { tema: 'koyu' })).ok, true);
  await d2.sessionOpen('cihaz-tablet-002');
  assert.equal((await d1.saveProfile(ch, rev + 1, { tema: 'acik' })).error, 'KM_SESSION');
  assert.equal((await d2.saveProfile(ch, rev, { tema: 'acik' })).error, 'KM_STALE');
  assert.equal((await d2.saveProfile(ch, rev + 1, { tema: 'acik' })).ok, true);
});

test('Koşu izleyici: ara kayıt yanıtı kaybolsa da olay iki kez sayılmaz; devam sunucu durumundan', async () => {
  await pool.query(`insert into km_private.clock(id, offset_s) values (true, 0) on conflict (id) do update set offset_s = 0`);
  const uid = await user();
  const ch = (await mk(uid).createCharacter(1, 'Kaan', 'guardian', 'm')).character_id;
  const faults = { dropResponse: 0 };
  const c = mk(uid, faults);
  const run = await c.runReserve(ch, 'xp_zindan', 1);
  const tr = c.runTracker(run.run_id);
  const setClock = (s) => pool.query(`update km_private.clock set offset_s = $1`, [s]);
  tr.push({ w: 1, i: 0, t: 1700 }); tr.push({ w: 1, i: 1, t: 1700 });
  await setClock(5);
  faults.dropResponse = 1;
  await assert.rejects(tr.flush());                // sunucu kabul etti ama yanıt kayboldu
  tr.push({ w: 2, i: 0, t: 4000 }); tr.push({ w: 2, i: 1, t: 4000 }); tr.push({ w: 2, i: 2, t: 4000 });
  const r = await tr.flush();                       // önce durumu sorar, yalnız yeni 3 olayı gönderir
  assert.equal(r.rejected_reason, null); assert.equal(r.kills, 5); assert.equal(tr.acked, 5);
  // Uygulama kapandı → yeni izleyici sunucu durumundan devam eder
  const st = await c.runState(run.run_id);
  assert.deepEqual([st.kills, st.wave, st.status], [5, 3, 'active']);
  await setClock(150);
  const f = await c.runFinish(run.run_id, 'victory', []);
  assert.equal(f.kills, 5); assert.equal(Number(f.xp_added), 5 * 1); // V29: Sv1 Normal öldürme başı floor(1·95·8·100/(1000·63)) = 1
  await setClock(0);
});
