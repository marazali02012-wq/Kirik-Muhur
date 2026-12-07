'use strict';
// C07 lonca sunucu adayı — gerçek yerel PostgreSQL 16 (Supabase emülasyonu). Bulut Supabase DEĞİL.
// Taban: 0001–0008 + C06 adayı. RED: C07 yok → başarısız. GREEN: c07_lonca.sql → geçmeli.
// Her test GERÇEK, ayrı hesaplarla (auth.users) yürür; sahte üye/sahte lonca yok. Sunucu saati km_private.clock ile ilerler.
const test = require('node:test');
const assert = require('node:assert/strict');
const H = require('../../../online/test/helpers');
const { idem, owner, rpc, as, newUser, newChar, setClock, rejects } = H;

let off = 0;
const clock = async (s) => { off += s; await setClock(off); };
const level = (c, lv) => owner('update public.km_character set level = $2 where id = $1', [c, lv]);
const gold = async (c, g) => { if (g !== undefined) await owner('update public.km_wallet set gold = $2 where character_id = $1', [c, g]);
  return +(await owner('select gold from public.km_wallet where character_id = $1', [c])).rows[0].gold; };
const cfgSet = (patch) => owner(`update km_private.config set value = value || $1::jsonb where key = 'guild'`, [JSON.stringify(patch)]);
const CFG0 = { members_base: 20, task: { boss: { target: 10, xp: 200, bp: 1 }, dungeon: { target: 20, xp: 200, bp: 1 }, donate: { target: 5, xp: 100, bp: 1 }, member_cp: 5, member_daily_cap: 10 } };
const guildRow = (g) => owner('select * from public.km_guild where id = $1', [g]).then((r) => r.rows[0]);
const role = (c) => owner('select role from public.km_guild_member where character_id = $1', [c]).then((r) => r.rows[0]?.role || null);
const bagItem = (c, code = 'gear.helm.t3', attrs = { rarity: 3, stars: 2, tier: 3 }, loc = 'bag') => owner(`insert into public.km_item(character_id, code, location, attrs) values ($1,$2,$3,$4) returning id`, [c, code, loc, JSON.stringify(attrs)]).then((r) => r.rows[0].id);
const cp = (c) => owner('select points from public.km_guild_contrib where character_id = $1', [c]).then((r) => +(r.rows[0]?.points || 0));
async function hero(lv = 120, g = 1e7) { const u = await newUser(); const c = await newChar(u); await level(c, lv); await gold(c, g); return { u, c }; }
let gseq = 0;
async function guild(open = true, lv = 120) { const L = await hero(lv); const r = await rpc(L.u, 'km_guild_create', [L.c, 'Mühür' + (++gseq) + 'x', 3, 'deneme', open, idem('gc')]); return { ...L, g: r.guild }; }
async function join(G, lv = 120) { const M = await hero(lv); await rpc(M.u, 'km_guild_apply', [M.c, G.g, idem('ap')]); return M; }

test.before(async () => { await setClock(0); });
test.after(async () => { await cfgSet(CFG0); await H.pool.end(); });

test('C7-01 güvenlik: 10 tabloda RLS, istemci yazamaz, üye olmayan depo/kayıt/üye göremez, kasa sütunu üye dışına kapalı', async () => {
  const t = await owner(`select relname, relrowsecurity from pg_class where relname like 'km\\_guild%' and relkind = 'r'`);
  assert.equal(t.rows.length, 10); assert.ok(t.rows.every((r) => r.relrowsecurity));
  const G = await guild(); const it = await bagItem(G.c); await rpc(G.u, 'km_guild_deposit', [G.c, it, idem()]);
  const X = await hero();
  await rejects(as(X.u, `insert into public.km_guild(name) values ('Hile')`), /permission denied/);
  await rejects(as(G.u, `update public.km_guild set treasury = 1e9 where id = $1`, [G.g]), /permission denied/);
  await rejects(as(G.u, `insert into public.km_guild_member(character_id, guild_id, role, joined_at) values ($1,$2,'leader',now())`, [X.c, G.g]), /permission denied/);
  await rejects(as(G.u, `delete from public.km_guild_depot`), /permission denied/);
  await rejects(as(G.u, `update public.km_guild_contrib set points = 99999`), /permission denied/);
  await rejects(as(X.u, `select treasury from public.km_guild where id = $1`, [G.g]), /permission denied/);
  assert.equal((await as(X.u, `select count(*)::int n from public.km_guild where id = $1`, [G.g])).rows[0].n, 1);   // liste görünür
  for (const tb of ['km_guild_depot', 'km_guild_ledger', 'km_guild_member']) assert.equal((await as(X.u, `select count(*)::int n from public.${tb} where guild_id = $1`, [G.g])).rows[0].n, 0, tb);
  assert.equal((await as(G.u, `select count(*)::int n from public.km_guild_depot where guild_id = $1`, [G.g])).rows[0].n, 1);
  await rejects(rpc(X.u, 'km_guild_info', [G.c]), /KM_FORBIDDEN/);
  await rejects(as(null, `select public.km_guild_apply(gen_random_uuid(), gen_random_uuid(), 'anon-key-123')`, [], 'anon'), /permission denied/);
  const ex = await owner(`select count(*)::int n from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'km_private' and has_function_privilege('authenticated', p.oid, 'EXECUTE')`);
  assert.equal(ex.rows[0].n, 0);
  assert.equal((await owner(`select count(*)::int n from pg_proc where proname ~ 'treasury_(withdraw|take)|guild_.*payout'`)).rows[0].n, 0);   // kasadan kişiye altın yolu yok
});

test('C7-02 kurma (L01): Sv50 + 5.000 altın atomik; benzersiz ad (büyük/küçük harf), geçersiz ad, tek lonca', async () => {
  const low = await hero(49); await rejects(rpc(low.u, 'km_guild_create', [low.c, 'Kurtlar', 0, '', false, idem()]), /KM_LOCKED/);
  const A = await hero(60, 6000); const r = await rpc(A.u, 'km_guild_create', [A.c, 'Kurtlar Sofrası', 2, 'ilk', false, idem()]);
  assert.equal(await gold(A.c), 1000); assert.equal(await role(A.c), 'leader'); assert.equal(r.members_cap, 20); assert.equal(r.depot_cap, 40);
  const B = await hero(60); await rejects(rpc(B.u, 'km_guild_create', [B.c, 'kurtlar sofrası', 0, '', false, idem()]), /KM_CONFLICT: bu lonca adı/);
  assert.equal(await gold(B.c), 1e7);   // ad çatışmasında ücret geri
  await rejects(rpc(B.u, 'km_guild_create', [B.c, '<script>', 0, '', false, idem()]), /KM_INPUT/);
  await rejects(rpc(A.u, 'km_guild_create', [A.c, 'İkinci Lonca', 0, '', false, idem()]), /KM_CONFLICT: zaten/);
  const poor = await hero(60, 100); await rejects(rpc(poor.u, 'km_guild_create', [poor.c, 'Yoksullar', 0, '', false, idem()]), /check constraint/);
  assert.equal((await owner(`select count(*)::int n from public.km_guild where lower(name) = 'yoksullar'`)).rows[0].n, 0);
});

test('C7-03 üyelik (L02): başvuru, yetkisiz karar, kabul, son kapasite kontrolü, açık lonca, Sv şartı, tek lonca', async () => {
  const G = await guild(false); const A = await hero(); const ap = await rpc(A.u, 'km_guild_apply', [A.c, G.g, idem()]);
  assert.equal(ap.joined, false); await rejects(rpc(A.u, 'km_guild_apply', [A.c, G.g, idem()]), /KM_ALREADY/);
  const M = await hero(); await owner(`insert into public.km_guild_member(character_id, guild_id, role, joined_at) values ($1,$2,'member',now())`, [M.c, G.g]);
  await rejects(rpc(M.u, 'km_guild_decide', [M.c, ap.application, true, idem()]), /KM_ROLE/);
  await rpc(G.u, 'km_guild_decide', [G.c, ap.application, true, idem()]); assert.equal(await role(A.c), 'member');
  // kapasite: 3 kişilik lonca (yapılandırma test için 3), dördüncü kabul KM_FULL
  await cfgSet({ members_base: 3 });
  try {
    const Z = await hero(); const a2 = await rpc(Z.u, 'km_guild_apply', [Z.c, G.g, idem()]);
    await rejects(rpc(G.u, 'km_guild_decide', [G.c, a2.application, true, idem()]), /KM_FULL/);
    const O = await guild(true); await join(O); await join(O); const late = await hero(); await rejects(rpc(late.u, 'km_guild_apply', [late.c, O.g, idem()]), /KM_FULL/);
  } finally { await cfgSet({ members_base: 20 }); }
  await owner(`update public.km_guild set min_level = 200 where id = $1`, [G.g]); const W = await hero(150); await rejects(rpc(W.u, 'km_guild_apply', [W.c, G.g, idem()]), /KM_LOCKED/);
  const O2 = await guild(true); await rejects(rpc(A.u, 'km_guild_apply', [A.c, O2.g, idem()]), /KM_CONFLICT: zaten/);
});

test('C7-04 roller (L03): atama sınırları, çıkarma rütbesi, rol düşürülen eski oturum yetkisiz, devirde kasa korunur, lider ayrılamaz, fesih şartları', async () => {
  const G = await guild(); const D = await join(G), O = await join(G), M = await join(G);
  await rpc(G.u, 'km_guild_set_role', [G.c, D.c, 'deputy', idem()]); await rpc(G.u, 'km_guild_set_role', [G.c, O.c, 'officer', idem()]);
  await rejects(rpc(D.u, 'km_guild_set_role', [D.c, M.c, 'deputy', idem()]), /KM_ROLE/);
  await rpc(D.u, 'km_guild_set_role', [D.c, M.c, 'officer', idem()]); assert.equal(await role(M.c), 'officer');
  await rejects(rpc(O.u, 'km_guild_kick', [O.c, M.c, idem()]), /KM_ROLE/);
  await rejects(rpc(D.u, 'km_guild_kick', [D.c, G.c, idem()]), /KM_ROLE/);
  // depo yetkisi: subay onaylayabilir; rütbesi düşürülünce aynı oturumdan onay reddedilir
  await clock(2 * 86400); const it = await bagItem(G.c); await rpc(G.u, 'km_guild_deposit', [G.c, it, idem()]);
  const req = await rpc(D.u, 'km_guild_withdraw_request', [D.c, it, idem()]);
  await rpc(G.u, 'km_guild_set_role', [G.c, O.c, 'member', idem()]);
  await rejects(rpc(O.u, 'km_guild_withdraw_decide', [O.c, req.request, true, idem()]), /KM_ROLE/);
  await rpc(G.u, 'km_guild_donate', [G.c, 1, idem()]); const tr = (await guildRow(G.g)).treasury;
  await rejects(rpc(G.u, 'km_guild_leave', [G.c, idem()]), /KM_LEADER/);
  await rpc(G.u, 'km_guild_transfer', [G.c, D.c, idem()]); assert.equal(await role(D.c), 'leader'); assert.equal(await role(G.c), 'deputy');
  assert.equal((await guildRow(G.g)).treasury, tr);
  await rejects(rpc(D.u, 'km_guild_dissolve', [D.c, idem()]), /KM_CONFLICT: önce diğer üyeler/);
  await rpc(D.u, 'km_guild_kick', [D.c, M.c, idem()]); await rpc(D.u, 'km_guild_kick', [D.c, O.c, idem()]); await rpc(G.u, 'km_guild_leave', [G.c, idem()]);
  await rejects(rpc(D.u, 'km_guild_dissolve', [D.c, idem()]), /dolu depo\/kasa/);
  // ayrılan üyenin bekleyen isteği iptal edilmiş olmalı (D lider oldu, isteği hâlâ bekliyor → kendi isteğini onaylayamaz)
  await rejects(rpc(D.u, 'km_guild_withdraw_decide', [D.c, req.request, true, idem()]), /KM_ROLE: kendi isteğini/);
  const E = await guild(); await rpc(E.u, 'km_guild_dissolve', [E.c, idem()]); assert.equal((await guildRow(E.g)).status, 'dissolved'); assert.equal(await role(E.c), null);
  const again = await rpc(E.u, 'km_guild_create', [E.c, (await guildRow(E.g)).name, 0, '', true, idem()]); assert.ok(again.guild);   // feshedilen ad yeniden kullanılabilir
});

test('C7-05 ortak depo (L06–L10): yatırma kimlik/öznitelik korur; bağlı/kuşanılı reddi; 24 saat; yetkili onayı (kendi değil); kota; ayrılan üye; dolu çanta; denetim kaydı', async () => {
  const G = await guild(); const O = await join(G); await rpc(G.u, 'km_guild_set_role', [G.c, O.c, 'officer', idem()]);
  const M = await join(G);
  const it = await bagItem(M.c, 'gear.helm.t5', { rarity: 4, stars: 2, tier: 5, atk: 33 });
  await rejects(rpc(M.u, 'km_guild_deposit', [M.c, await bagItem(M.c, 'gear.helm.t1', { bound: true }), idem()]), /KM_BOUND/);
  await rejects(rpc(M.u, 'km_guild_deposit', [M.c, await bagItem(M.c, 'quest.letter', {}), idem()]), /KM_BOUND/);
  await rejects(rpc(M.u, 'km_guild_deposit', [M.c, await bagItem(M.c, 'gear.weapon.t3', {}, 'equip'), idem()]), /KM_BOUND/);
  await rejects(rpc(O.u, 'km_guild_deposit', [O.c, it, idem()]), /KM_FORBIDDEN/);   // başkasının eşyası
  await rpc(M.u, 'km_guild_deposit', [M.c, it, idem()]);
  const dep = (await owner('select * from public.km_guild_depot where id = $1', [it])).rows[0]; assert.equal(dep.code, 'gear.helm.t5'); assert.deepEqual(dep.attrs, { rarity: 4, stars: 2, tier: 5, atk: 33 });
  assert.equal((await owner('select count(*)::int n from public.km_item where id = $1', [it])).rows[0].n, 0);
  await rejects(rpc(M.u, 'km_guild_withdraw_request', [M.c, it, idem()]), /KM_WAIT/);
  await clock(86400 + 60);
  const r1 = await rpc(M.u, 'km_guild_withdraw_request', [M.c, it, idem()]);
  await rejects(rpc(M.u, 'km_guild_withdraw_decide', [M.c, r1.request, true, idem()]), /KM_ROLE/);       // üye onaylayamaz
  await rejects(rpc(O.u, 'km_guild_withdraw_request', [O.c, it, idem()]), /KM_CONFLICT: bu eşya için bekleyen/);
  const ok = await rpc(O.u, 'km_guild_withdraw_decide', [O.c, r1.request, true, idem()]); assert.equal(ok.to, M.c);
  const back = (await owner('select * from public.km_item where id = $1', [it])).rows[0]; assert.equal(back.character_id, M.c); assert.deepEqual(back.attrs, dep.attrs); assert.equal(back.location, 'bag');
  // kendi isteğini onaylayamama (subay)
  const it2 = await bagItem(G.c); await rpc(G.u, 'km_guild_deposit', [G.c, it2, idem()]);
  const r2 = await rpc(O.u, 'km_guild_withdraw_request', [O.c, it2, idem()]); await rejects(rpc(O.u, 'km_guild_withdraw_decide', [O.c, r2.request, true, idem()]), /KM_ROLE: kendi/);
  await rpc(G.u, 'km_guild_withdraw_decide', [G.c, r2.request, false, idem()]); await rpc(O.u, 'km_guild_withdraw_request', [O.c, it2, idem()]).then((r) => rpc(O.u, 'km_guild_withdraw_cancel', [O.c, r.request, idem()]));
  // günlük istek kotası 3 (O: 2 kullandı)
  await rpc(O.u, 'km_guild_withdraw_request', [O.c, it2, idem()]).then((r) => rpc(O.u, 'km_guild_withdraw_cancel', [O.c, r.request, idem()]));
  await rejects(rpc(O.u, 'km_guild_withdraw_request', [O.c, it2, idem()]), /KM_QUOTA/);
  // dolu çanta: eşya depoda kalır
  const r3 = await rpc(M.u, 'km_guild_withdraw_request', [M.c, it2, idem()]);
  await owner(`insert into public.km_item(character_id, code, location) select $1, 'mat.x', 'bag' from generate_series(1, 60)`, [M.c]);
  await rejects(rpc(G.u, 'km_guild_withdraw_decide', [G.c, r3.request, true, idem()]), /KM_FULL/);
  assert.equal((await owner('select count(*)::int n from public.km_guild_depot where id = $1', [it2])).rows[0].n, 1);
  // ayrılan üye: isteği iptal, onay reddedilir
  await rpc(M.u, 'km_guild_leave', [M.c, idem()]);
  assert.equal((await owner('select status from public.km_guild_withdraw where id = $1', [r3.request])).rows[0].status, 'cancelled');
  await rejects(rpc(G.u, 'km_guild_withdraw_decide', [G.c, r3.request, true, idem()]), /KM_INPUT: bekleyen istek yok/);
  // depo kapasitesi
  await owner(`insert into public.km_guild_depot(id, guild_id, code) select gen_random_uuid(), $1, 'mat.x' from generate_series(1, 39)`, [G.g]);
  await rejects(rpc(G.u, 'km_guild_deposit', [G.c, await bagItem(G.c), idem()]), /KM_FULL: lonca deposu/);
  // denetim kaydı
  const L = (await as(O.u, `select kind, actor, item_id, before, after from public.km_guild_ledger where guild_id = $1 and kind in ('deposit','withdraw') order by id`, [G.g])).rows;
  assert.deepEqual(L.slice(0, 2).map((x) => [x.kind, x.item_id, +x.before, +x.after]), [['deposit', it, 0, 1], ['withdraw', it, 1, 0]]);
});

test('C7-06 yarış: iki yetkili aynı isteği eşzamanlı onaylar → tek taşıma; iki üye aynı eşyayı eşzamanlı ister → tek istek; eşya sayısı korunur', async () => {
  await clock(86400); const G = await guild(); const A = await join(G), B = await join(G); await rpc(G.u, 'km_guild_set_role', [G.c, A.c, 'officer', idem()]);
  const C = await join(G); const it = await bagItem(G.c); await rpc(G.u, 'km_guild_deposit', [G.c, it, idem()]); await clock(86400 + 60);
  const total = async () => +(await owner(`select (select count(*) from public.km_item where id = $1) + (select count(*) from public.km_guild_depot where id = $1) n`, [it])).rows[0].n;
  const rq = await Promise.allSettled([B, C].map((X) => rpc(X.u, 'km_guild_withdraw_request', [X.c, it, idem()])));
  assert.equal(rq.filter((r) => r.status === 'fulfilled').length, 1); const req = rq.find((r) => r.status === 'fulfilled').value.request;
  const ap = await Promise.allSettled([G, A].map((X) => rpc(X.u, 'km_guild_withdraw_decide', [X.c, req, true, idem()])));
  assert.equal(ap.filter((r) => r.status === 'fulfilled').length, 1, JSON.stringify(ap.map((r) => r.reason?.message?.slice(0, 50))));
  assert.equal(await total(), 1);
});

test('C7-07 bağış ve kasa (L09/L11): günde 1; altın = u·birim(Sv) kasaya; kişisel katkı + lonca XP; seviye atlama; kasa kişiye dönmez; katkı ayrılınca korunur; tekrar paket tek bağış', async () => {
  await clock(86400); const G = await guild(); const M = await join(G); const g0 = await gold(M.c), k = idem('don');
  const r = await rpc(M.u, 'km_guild_donate', [M.c, 2, k]); const r2 = await rpc(M.u, 'km_guild_donate', [M.c, 2, k]);
  assert.equal(r2.replayed, true); assert.equal(r.gold, 30 * (50 + 24)); assert.equal(await gold(M.c), g0 - r.gold);
  assert.equal(+(await guildRow(G.g)).treasury, r.gold); assert.equal(await cp(M.c), 100 + 5);   // bağış 100 + günlük bağış görevi üye katkısı 5
  await rejects(rpc(M.u, 'km_guild_donate', [M.c, 0, idem()]), /KM_QUOTA/);
  await rejects(rpc(M.u, 'km_guild_donate', [M.c, 7, idem()]), /KM_INPUT/);
  await owner(`update public.km_guild set xp = 960 where id = $1`, [G.g]); await rpc(G.u, 'km_guild_donate', [G.c, 1, idem()]);   // 960 + 40 = 1000 → Sv2
  const g = await guildRow(G.g); assert.equal(+g.level, 2); assert.equal(+g.xp, 0);
  assert.equal((await rpc(G.u, 'km_guild_info', [G.c])).members_cap, 22);
  await rpc(M.u, 'km_guild_leave', [M.c, idem()]); assert.equal(await cp(M.c), 105);
  const X = await hero(); await rejects(rpc(X.u, 'km_guild_donate', [X.c, 0, idem()]), /KM_GUILD/);
});

test('C7-08 görevler (L12): yalnız sunucu olayından — gerçek boss zaferi (km_loot_log) ve bağış; üye katkısı; hedef tamamlanınca bir kez XP + boss puanı', async () => {
  await clock(86400);
  await cfgSet({ task: { boss: { target: 1, xp: 200, bp: 1 }, dungeon: { target: 20, xp: 200, bp: 1 }, donate: { target: 2, xp: 100, bp: 1 }, member_cp: 5, member_daily_cap: 10 } });
  try {
    const G = await guild(true, 60); const M = await join(G, 60);
    const a = await rpc(M.u, 'km_boss_admit', [M.c, 'b1', '1', idem('ad')]); const f = await rpc(M.u, 'km_boss_fight_start', [a.admission, 'KM-B020']);
    const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id = $1', [f.fight])).rows[0].dps_ceiling; await clock(Math.ceil(f.boss_hp / dps) + 1);
    await rpc(M.u, 'km_boss_fight_finish', [f.fight, 'won', idem('fin')]);
    const d = (await owner(`select km_private.day(km_private.now()) d`)).rows[0].d;
    const T = (await owner(`select task, progress, done from public.km_guild_task where guild_id = $1 and day = $2`, [G.g, d])).rows;
    assert.deepEqual(T.map((x) => [x.task, x.progress, x.done]), [['boss', 1, true]]);
    const g1 = await guildRow(G.g); assert.equal(g1.boss_points, 1); assert.equal(+g1.xp, 200); assert.equal(await cp(M.c), 5);
    await rpc(M.u, 'km_guild_donate', [M.c, 0, idem()]); await rpc(G.u, 'km_guild_donate', [G.c, 0, idem()]);
    const g2 = await guildRow(G.g); assert.equal(g2.boss_points, 2); assert.equal(+g2.xp, 200 + 10 + 10 + 100);
    // loncası olmayanın boss zaferi lonca görevine yazılmaz (hata da vermez)
    const X = await hero(60); const a2 = await rpc(X.u, 'km_boss_admit', [X.c, 'b1', '1', idem('ad')]); const f2 = await rpc(X.u, 'km_boss_fight_start', [a2.admission, 'KM-B020']);
    await clock(Math.ceil(f2.boss_hp / dps) + 1); assert.equal((await rpc(X.u, 'km_boss_fight_finish', [f2.fight, 'won', idem('fin')])).outcome, 'won');
  } finally { await cfgSet(CFG0); }
});

test('C7-09 lonca bossu (L14): savaş yetkisi + 3 puan + kasa; tek aktif; hasar sunucu tavanıyla kırpılır; zafer → depoya ortak ganimet; eşik üstüne eşit ödül bir kez; haftalık 2', async () => {
  await clock(7 * 86400); const G = await guild(true, 150); const A = await join(G, 150), B = await join(G, 150), M = await join(G, 150);
  await owner(`update public.km_guild set boss_points = 9, treasury = 200000, level = 1 where id = $1`, [G.g]);
  await rejects(rpc(M.u, 'km_guild_boss_summon', [M.c, 1, idem()]), /KM_ROLE/);
  await rejects(rpc(G.u, 'km_guild_boss_summon', [G.c, 2, idem()]), /KM_INPUT: zorluk/);   // lonca Sv1 → en çok zorluk 1
  await owner(`update km_private.config set value = jsonb_set(value, '{boss,hp_per_member_tier}', '4000') where key = 'guild'`);
  try {
    const s = await rpc(G.u, 'km_guild_boss_summon', [G.c, 1, idem()]);
    assert.deepEqual([s.hp, s.members, s.cost], [4000 * 5, 5, 30 * 5 * (50 + 30)]);   // 4 üye → en az 5 sayılır; bedel 30u × 5 × birim(Sv150)
    await rejects(rpc(G.u, 'km_guild_boss_summon', [G.c, 1, idem()]), /KM_CONFLICT: aktif/);
    const gg = await guildRow(G.g); assert.deepEqual([gg.boss_points, +gg.treasury], [6, 200000 - s.cost]);
    const X = await hero(150); await rejects(rpc(X.u, 'km_guild_boss_hit', [X.c, s.boss, 100, idem()]), /KM_GUILD/);
    const ceil = +(await owner(`select km_private.dps_ceiling('guardian', 150, 0) v`)).rows[0].v;
    await clock(2); const h1 = await rpc(A.u, 'km_guild_boss_hit', [A.c, s.boss, 1e12, idem()]);
    assert.ok(h1.damage >= Math.floor(ceil * 2) && h1.damage <= ceil * 2.5, h1.damage + ' / ' + ceil);   // istemci iddiası (1e12) sunucu tavanına kırpıldı; gerçek duvar saati ms farkı payı
    const h0 = await rpc(A.u, 'km_guild_boss_hit', [A.c, s.boss, 1e12, idem()]); assert.ok(h0.damage < ceil * 0.5, String(h0.damage));   // hemen ikinci vuruş: geçen süre ~0 → tavan ~0
    await clock(1); const tiny = await rpc(M.u, 'km_guild_boss_hit', [M.c, s.boss, 50, idem()]); assert.equal(tiny.damage, 50);   // eşik altı
    let won = null; for (let i = 0; i < 40 && !won; i++) { await clock(30); const r = await rpc(B.u, 'km_guild_boss_hit', [B.c, s.boss, 1e12, idem()]); if (r.won) won = r; }
    assert.ok(won); assert.deepEqual(won.depot_loot, ['mat.upgrade_stone', 'mat.upgrade_stone', 'mat.wing_essence']);
    assert.equal((await owner(`select count(*)::int n from public.km_guild_depot where guild_id = $1 and attrs->>'source' = 'guild_boss'`, [G.g])).rows[0].n, 3);
    await rejects(rpc(B.u, 'km_guild_boss_hit', [B.c, s.boss, 10, idem()]), /KM_CLOSED/);
    const ga = await gold(A.c), gb = await gold(B.c);
    const ca = await rpc(A.u, 'km_guild_boss_claim', [A.c, s.boss, idem()]), cb = await rpc(B.u, 'km_guild_boss_claim', [B.c, s.boss, idem()]);
    assert.equal(ca.gold, cb.gold); assert.equal(ca.gold, 20 * (50 + 30)); assert.equal(ca.contrib - 0 >= 50, true); assert.equal(await gold(A.c), ga + ca.gold); assert.equal(await gold(B.c), gb + cb.gold);
    await rejects(rpc(A.u, 'km_guild_boss_claim', [A.c, s.boss, idem()]), /KM_ALREADY/);
    // RED TEAM lonca değiştirme: başka loncanın aynı haftaki iki zaferine katkı (sabit kurulum) → 1 ek ödül, sonra sınır
    const H2 = await guild(true, 150); const wk = (await owner(`select week from public.km_guild_boss where id = $1`, [s.boss])).rows[0].week;
    const other = [];
    for (let i = 0; i < 2; i++) other.push((await owner(`insert into public.km_guild_boss(guild_id, hp, hp_left, started_at, ends_at, week, status, killed_at) values ($1, 1000, 0, now(), now(), $2, 'won', now()) returning id`, [H2.g, wk])).rows[0].id);
    for (const ob of other) await owner(`insert into public.km_guild_boss_hit(boss_id, character_id, damage, last_hit_at) values ($1, $2, 900, now())`, [ob, A.c]);
    await rpc(A.u, 'km_guild_boss_claim', [A.c, other[0], idem()]);
    await rejects(rpc(A.u, 'km_guild_boss_claim', [A.c, other[1], idem()]), /KM_QUOTA: bu hafta lonca bossu ödülü/);
    await rejects(rpc(M.u, 'km_guild_boss_claim', [M.c, s.boss, idem()]), /KM_LOCKED: katkı eşiği/);
    // ikinci boss: süre dolarsa ödül yok; haftalık 2 sınırı
    const s2 = await rpc(G.u, 'km_guild_boss_summon', [G.c, 1, idem()]); await clock(1801);
    await rejects(rpc(A.u, 'km_guild_boss_hit', [A.c, s2.boss, 10, idem()]), /KM_CLOSED/);
    await rejects(rpc(A.u, 'km_guild_boss_claim', [A.c, s2.boss, idem()]), /KM_LOCKED: boss yenilmedi/);
    await rejects(rpc(G.u, 'km_guild_boss_summon', [G.c, 1, idem()]), /KM_QUOTA: haftalık/);
  } finally { await owner(`update km_private.config set value = jsonb_set(value, '{boss,hp_per_member_tier}', '200000') where key = 'guild'`); }
});

test('C7-10 mağaza (L15): kişisel katkı puanıyla; yetersiz puanda kısmi sonuç yok (kota harcanmaz); kota; yalnız üye; ürünler gerçek envantere', async () => {
  await clock(86400); const G = await guild(); const M = await join(G);
  await rejects(rpc(M.u, 'km_guild_shop_buy', [M.c, 'stone', idem()]), /km_guild_contrib_points_check|check constraint/);
  assert.equal((await owner(`select count(*)::int n from public.km_daily_usage where character_id = $1 and content_code like 'gshop:%' and used > 0`, [M.c])).rows[0].n, 0);
  await owner(`update public.km_guild_contrib set points = 500 where character_id = $1`, [M.c]);
  const s = await rpc(M.u, 'km_guild_shop_buy', [M.c, 'stone', idem()]); assert.equal(s.contrib, 460); assert.equal(s.location, 'bag');
  await rejects(rpc(M.u, 'km_guild_shop_buy', [M.c, 'stone', idem()]), /KM_QUOTA/);
  assert.equal((await rpc(M.u, 'km_guild_shop_buy', [M.c, 'p15', idem()])).qty, 1);
  assert.equal((await rpc(M.u, 'km_guild_shop_buy', [M.c, 'cry', idem()])).crystal, 1);
  assert.equal((await rpc(M.u, 'km_guild_shop_buy', [M.c, 'ess', idem()])).essence, 5);
  assert.equal(await cp(M.c), 500 - 40 - 30 - 20 - 15);
  await rpc(M.u, 'km_guild_leave', [M.c, idem()]); await rejects(rpc(M.u, 'km_guild_shop_buy', [M.c, 'cry', idem()]), /KM_GUILD/);
  await rejects(rpc(G.u, 'km_guild_shop_buy', [G.c, 'gem', idem()]), /KM_INPUT/);
});
