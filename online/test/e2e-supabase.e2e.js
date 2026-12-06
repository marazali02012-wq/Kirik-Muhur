// Gerçek YEREL Supabase yığını (Docker: Postgres 17 + GoTrue Auth + PostgREST + Kong) üzerinde uçtan uca test.
// Bulut Supabase projesi DEĞİLDİR; ama kimlik, JWT, RLS ve REST katmanı Supabase'in kendi bileşenleridir.
// Çalıştırma: npx supabase start && npx supabase db reset && npm run test:e2e
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const { execFileSync } = require('node:child_process');
const { Client } = require('pg');
const KMOnline = require('../client/km-online.js');

const st = JSON.parse(execFileSync('npx', ['supabase', 'status', '-o', 'json'], { cwd: __dirname + '/..', encoding: 'utf8' }));
const API = st.API_URL, KEY = st.PUBLISHABLE_KEY;   // yalnız publishable anahtar; secret/service_role kullanılmaz
const db = new Client({ connectionString: st.DB_URL });
const setClock = (s) => db.query(`insert into km_private.clock(id, offset_s) values (true, $1) on conflict (id) do update set offset_s = excluded.offset_s`, [s]);

async function auth(path, body, token) {
  const r = await fetch(`${API}/auth/v1/${path}`, { method: 'POST',
    headers: { apikey: KEY, 'content-type': 'application/json', ...(token ? { authorization: `Bearer ${token}` } : {}) },
    body: JSON.stringify(body || {}) });
  return { status: r.status, body: await r.json().catch(() => null) };
}
async function signup() {
  const email = `km-${crypto.randomUUID()}@test.local`, password = 'Test-' + crypto.randomUUID();
  const r = await auth('signup', { email, password });
  assert.equal(r.status, 200, JSON.stringify(r.body));
  return { email, password, session: r.body, token: r.body.access_token };
}
const rest = (path, token, init = {}) => fetch(`${API}/rest/v1/${path}`, { ...init,
  headers: { apikey: KEY, 'content-type': 'application/json', ...(token ? { authorization: `Bearer ${token}` } : {}), ...(init.headers || {}) } });
const client = (u) => KMOnline.create({ enabled: true, url: API, publishableKey: KEY, getAccessToken: async () => u.token, retries: 0 });

test.before(() => db.connect());
test.after(async () => { await setClock(0); await db.end(); });

test('N03 kayıt, parola ile giriş, yenileme, çıkış (GoTrue)', async () => {
  const u = await signup();
  const login = await auth('token?grant_type=password', { email: u.email, password: u.password });
  assert.equal(login.status, 200); assert.ok(login.body.access_token && login.body.refresh_token);
  const wrong = await auth('token?grant_type=password', { email: u.email, password: 'yanlis-parola' });
  assert.equal(wrong.status, 400);
  const ref = await auth('token?grant_type=refresh_token', { refresh_token: login.body.refresh_token });
  assert.equal(ref.status, 200); assert.notEqual(ref.body.refresh_token, login.body.refresh_token);
  const out = await auth('logout', {}, ref.body.access_token);
  assert.equal(out.status, 204);
  const reuse = await auth('token?grant_type=refresh_token', { refresh_token: ref.body.refresh_token });
  assert.equal(reuse.status, 400, 'çıkıştan sonra yenileme belirteci geçersiz olmalı');
});

test('N05 REST üzerinden RLS: A, B\'nin satırlarını göremez; doğrudan tablo yazımı reddedilir; anon RPC çağıramaz', async () => {
  const A = await signup(), B = await signup();
  const ca = (await client(A).createCharacter(1, 'Ayla', 'scout', 'f')).character_id;
  await client(B).createCharacter(1, 'Bora', 'guardian', 'm');
  const seeB = await (await rest(`km_character?id=eq.${ca}`, B.token)).json();
  assert.deepEqual(seeB, []);
  const seeA = await (await rest(`km_character?select=id,level`, A.token)).json();
  assert.equal(seeA.length, 1); assert.equal(seeA[0].id, ca);
  const patch = await rest(`km_wallet?character_id=eq.${ca}`, A.token, { method: 'PATCH', body: JSON.stringify({ gold: 999999 }) });
  assert.ok([401, 403].includes(patch.status), 'wallet PATCH ' + patch.status);
  const ins = await rest('km_item', A.token, { method: 'POST', body: JSON.stringify({ character_id: ca, code: 'x', location: 'bag' }) });
  assert.ok([401, 403].includes(ins.status), 'item POST ' + ins.status);
  const anon = await rest('rpc/km_server_time', null, { method: 'POST', body: '{}' });
  assert.ok([401, 403].includes(anon.status), 'anon rpc ' + anon.status);
  const priv = await rest('rpc/apply_xp', A.token, { method: 'POST', body: JSON.stringify({ p_char: ca, p_add: 1, p_receipt: crypto.randomUUID() }) });
  assert.equal(priv.status, 404);  // km_private şeması REST'e açık değil
});

test('K09 kurcalanmış JWT (sub değiştirilmiş) reddedilir', async () => {
  const A = await signup(), B = await signup();
  const [h, p, s] = A.token.split('.');
  const payload = JSON.parse(Buffer.from(p, 'base64url').toString());
  payload.sub = JSON.parse(Buffer.from(B.token.split('.')[1], 'base64url').toString()).sub;
  const forged = [h, Buffer.from(JSON.stringify(payload)).toString('base64url'), s].join('.');
  const r = await rest('rpc/km_server_time', forged, { method: 'POST', body: '{}' });
  assert.equal(r.status, 401);
});

test('N09/N13 gerçek HTTP: görev ödülü, B A\'nın karakterine dokunamaz, aynı hesap iki cihaz eşzamanlı → tek ödül', async () => {
  const A = await signup(), B = await signup();
  const a1 = client(A), a2 = client(A), b = client(B);
  const ca = (await a1.createCharacter(1, 'Doruk', 'guardian', 'm')).character_id;
  await assert.rejects(b.claimMission(ca, 1), (e) => e.code === 'KM_FORBIDDEN');
  const res = await Promise.allSettled([a1.claimMission(ca, 1), a2.claimMission(ca, 1)]);
  assert.equal(res.filter((r) => r.status === 'fulfilled').length, 1);
  const w = await (await rest(`km_wallet?character_id=eq.${ca}&select=gold`, A.token)).json();
  assert.equal(Number(w[0].gold), 100);
  // Tek yazıcı oturum
  await a1.sessionOpen('telefon-000001');
  const rev = Number((await (await rest(`km_character?id=eq.${ca}&select=revision`, A.token)).json())[0].revision);
  assert.equal((await a1.saveProfile(ca, rev, { ses: 1 })).ok, true);
  await a2.sessionOpen('tablet-0000002');
  assert.equal((await a1.saveProfile(ca, rev + 1, { ses: 0 })).error, 'KM_SESSION');
  assert.equal((await a2.saveProfile(ca, rev + 1, { ses: 0 })).ok, true);
});

test('X05 gerçek HTTP: olay tabanlı XP Zindanı, ara kayıt, uydurma olay reddi, tek ödül', async () => {
  await setClock(0);
  const A = await signup(); const c = client(A);
  const ca = (await c.createCharacter(1, 'Eren', 'weaver', 'm')).character_id;
  const run = await c.runReserve(ca, 'xp_zindan', 1);
  const tr = c.runTracker(run.run_id);
  tr.push({ w: 1, i: 0, t: 1800 }); tr.push({ w: 1, i: 1, t: 1800 });
  await setClock(3);
  assert.equal((await tr.flush()).accepted, 2);
  tr.push({ w: 3, i: 0, t: 2500 });   // dalga atlama: reddedilir
  await setClock(4);
  const r = await tr.flush();
  assert.equal(r.rejected_reason, 'wave_order'); assert.equal(tr.rejected, 'wave_order');
  await setClock(150);
  const f = await tr.finish('victory');
  assert.equal(f.kills, 2); assert.equal(Number(f.xp_added), 2 * 8);
  await assert.rejects(c.runFinish(run.run_id, 'victory', []), (e) => e.code === 'KM_ALREADY');
  await setClock(0);
});

test('N07 gerçek HTTP: kayıt aktarımı önizleme + tek seferlik aktarım', async () => {
  const A = await signup(); const c = client(A);
  const save = { saveVersion: '3.37', classId: 'weaver', gender: 'm', heroName: 'Toprak', level: 30, xp: 100, coins: 50, missionIndex: 1 };
  const p = await c.importPreview(save);
  assert.equal(p.dry_run, true); assert.equal(p.target.level, 30);
  const r = await c.importCommit(1, save);
  assert.equal(r.ok, true);
  await assert.rejects(c.importCommit(2, save), (e) => e.code === 'KM_ALREADY');
});

test('X07 gerçek HTTP: Sınav Mührü alımı altın yetmezse reddedilir, bakiye değişmez', async () => {
  const A = await signup(); const c = client(A);
  const ca = (await c.createCharacter(1, 'Sena', 'scout', 'f')).character_id;
  await assert.rejects(c.sealBuy(ca), (e) => e.code === 'KM_GOLD');
  await c.claimMission(ca, 1);                         // 100 altın; Sv3 → fiyat 120
  await assert.rejects(c.sealBuy(ca), (e) => e.code === 'KM_GOLD');
  const w = await (await rest(`km_wallet?character_id=eq.${ca}&select=gold`, A.token)).json();
  assert.equal(Number(w[0].gold), 100);
});
