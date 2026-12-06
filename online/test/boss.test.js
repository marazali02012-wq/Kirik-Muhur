'use strict';
// Boss zindanı komutu (docs/KOMUT_BOSS_ZINDANI_06122026) — migration 0004 kabul testleri (yerel PostgreSQL).
// Sunucu saati km_private.clock ile ileri alınır (istemci saati hiçbir kararda kullanılmaz).
const test = require('node:test');
const assert = require('node:assert/strict');
const { pool, idem, owner, rpc, as, newUser, newChar, setClock, rejects } = require('./helpers');

let off = 0;
const clock = async (s) => { off += s; await setClock(off); };
const level = (c, lv, peri = 0) => owner('update public.km_character set level = $2, peri_level = $3 where id = $1', [c, lv, peri]);
const gold = async (c, g) => { if (g !== undefined) await owner('update public.km_wallet set gold = $2 where character_id = $1', [c, g]);
  return +(await owner('select gold from public.km_wallet where character_id = $1', [c])).rows[0].gold; };
const vip = (u, v) => owner(`insert into public.km_vip_entitlement(user_id, vip) values ($1, $2)
  on conflict (user_id) do update set vip = excluded.vip, updated_at = now()`, [u, v]);
const admit = (u, c, d, target, k = idem('ad')) => rpc(u, 'km_boss_admit', [c, d, String(target), k]);

// Gerçekçi zafer: savaş başlar, sunucu saati boss canı / hasar tavanı kadar ilerler, sonra sonuç.
async function kill(u, adm, boss, extraS = 1) {
  const f = await rpc(u, 'km_boss_fight_start', [adm, boss]);
  const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id = $1', [f.fight])).rows[0].dps_ceiling;
  await clock(Math.ceil(f.boss_hp / dps) + extraS);
  return { f, r: await rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem('fin')]) };
}
async function setup(lv = 60, g = 100000) {
  const u = await newUser(); const c = await newChar(u); await level(c, lv); await gold(c, g); return { u, c };
}

test.before(async () => { await setClock(0); });

test('BZ-S05 güvenlik: yeni tablolarda RLS, istemci VIP/spawn/giriş/kart yazamaz, özel fonksiyon kapalı, anon RPC yok', async () => {
  const t = await owner(`select relname, relrowsecurity from pg_class where relname in
    ('km_boss_region','km_boss_catalog','km_boss_loot','km_vip_entitlement','km_boss_admission','km_boss_spawn','km_boss_fight','km_loot_log')`);
  assert.equal(t.rows.length, 8); assert.ok(t.rows.every((r) => r.relrowsecurity));
  const { u, c } = await setup();
  await rejects(as(u, 'insert into public.km_vip_entitlement(user_id, vip) values ($1, 9)', [u]), /permission denied/);
  await rejects(as(u, 'update public.km_character set refresh_cards = 50, boss_tickets = 99 where id = $1', [c]), /permission denied/);
  await rejects(as(u, `insert into public.km_boss_spawn(character_id, dungeon, boss_id, ready_at) values ($1,'b1','KM-B050','-infinity')`, [c]), /permission denied/);
  await rejects(as(u, "update public.km_boss_loot set gear_ppm = 1000000"), /permission denied/);
  await rejects(as(u, "select km_private.loot_roll('b3','loot-v1',150,null,array[0,0,0,0.999,0,0,0,0]::numeric[])"), /permission denied/);
  await rejects(as(null, "select public.km_boss_admit(gen_random_uuid(),'b1','1','anon-key-123')", [], 'anon'), /permission denied/);
  // Başkasının karakteri / girişi / savaşı
  const B = await newUser(); await newChar(B);
  await rejects(admit(B, c, 'b1', 1), /KM_FORBIDDEN/);
  const a = await admit(u, c, 'b1', 1);
  await rejects(rpc(B, 'km_boss_fight_start', [a.admission, 'KM-B020']), /KM_FORBIDDEN/);
  const f = await rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B020']);
  await rejects(rpc(B, 'km_boss_fight_finish', [f.fight, 'won', idem()]), /KM_FORBIDDEN/);
  // VIP istemciden okunur ama yalnız kendi satırı
  await vip(B, 6);
  assert.equal((await as(u, 'select count(*)::int n from public.km_vip_entitlement')).rows[0].n, 0);
});

test('BZ-B102/B106 B1 bölgeleri: Sv50 bölge1, Sv51/150 bölge2, Sv151 bölge3; acemi ücretsiz, VIP0 altın, VIP4/5 muaf; VIP seviyeyi aşamaz', async () => {
  const { u, c } = await setup(50, 10000);
  assert.equal((await admit(u, c, 'b1', 1)).fee_gold, 0);
  const open = (await owner("select id from public.km_boss_admission where character_id=$1 and status='open'", [c])).rows[0].id;
  await rejects(admit(u, c, 'b1', 2), /KM_LOCKED: bölge seviyesi yetersiz \(51\)/);
  await vip(u, 4); await rejects(admit(u, c, 'b1', 2), /KM_LOCKED/);  // VIP seviye şartını aşmaz
  await vip(u, 0); await level(c, 51);
  await rejects(admit(u, c, 'b1', 2), /KM_CONFLICT/);                 // açık giriş (bölge 1) varken başka bölge
  await rpc(u, 'km_boss_leave', [open]);
  const a2 = await admit(u, c, 'b1', 2);
  assert.equal(a2.fee_gold, 550); assert.equal(await gold(c), 9450);
  await rpc(u, 'km_boss_leave', [a2.admission]);
  await vip(u, 4);
  assert.equal((await admit(u, c, 'b1', 2)).fee_gold, 0); assert.equal(await gold(c), 9450);
  await level(c, 150); await rejects(admit(u, c, 'b2', 3), /KM_LOCKED: bölge seviyesi yetersiz \(151\)/);
  await level(c, 151); await rejects(admit(u, c, 'b2', 3), /KM_CONTENT/); // bölge 3 erişilebilir; boss içeriği henüz yok
  await level(c, 500); await rejects(admit(u, c, 'b2', 7), /KM_LOCKED/);  // Peri bölgesi dönüşüm ister
  // Yetersiz altın: giriş açılmaz, hiçbir şey değişmez
  const { u: u2, c: c2 } = await setup(60, 499);
  await rejects(admit(u2, c2, 'b1', 2), /KM_GOLD/);
  assert.equal(await gold(c2), 499);
  assert.equal((await owner('select count(*)::int n from public.km_boss_admission where character_id=$1', [c2])).rows[0].n, 0);
});

test('BZ-B104/B105/B108 B1: Sv50 600 sn ve Sv100 1800 sn yeniden doğma; tek girişte çok boss; 100+ öldürme sınırı yok; yeniden bağlanma ücretsiz', async () => {
  const { u, c } = await setup(150, 100000);
  const a = await admit(u, c, 'b1', 2);
  assert.equal(a.fee_gold, 550);
  // Yeniden bağlanma: aynı bölge, yeni anahtar → aynı giriş, ücret yok
  const re = await admit(u, c, 'b1', 2);
  assert.equal(re.admission, a.admission); assert.equal(re.reconnected, true); assert.equal(await gold(c), 99450);
  const k1 = await kill(u, a.admission, 'KM-B100');
  assert.equal(k1.r.respawn_s, 1800);
  await rejects(rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B100']), /KM_NOT_READY/);
  const t0 = (await owner(`select extract(epoch from ready_at - killed_at)::int s from public.km_boss_spawn where character_id=$1 and boss_id='KM-B100'`, [c])).rows[0].s;
  assert.equal(t0, 1800);
  // Aynı girişte başka bosslar
  await kill(u, a.admission, 'KM-B065'); await kill(u, a.admission, 'KM-B150');
  // Bölge 1'de Sv50 bossu: 599 sn'de hazır değil, 600'de hazır
  await rpc(u, 'km_boss_leave', [a.admission]);
  const a1 = await admit(u, c, 'b1', 1);
  await kill(u, a1.admission, 'KM-B050', 0);
  const f50 = (await owner(`select extract(epoch from ready_at - killed_at)::int s from public.km_boss_spawn where character_id=$1 and boss_id='KM-B050' and dungeon='b1'`, [c])).rows[0].s;
  assert.equal(f50, 600);
  await clock(599); await rejects(rpc(u, 'km_boss_fight_start', [a1.admission, 'KM-B050']), /KM_NOT_READY/);
  await clock(1); await kill(u, a1.admission, 'KM-B050');
  // 100+ öldürme: hak/kota yok (her ölümden sonra sunucu saati yeniden doğma kadar ilerler)
  let n = 0;
  for (let i = 0; i < 105; i++) { await clock(181); await kill(u, a1.admission, 'KM-B020', 0); n++; }
  assert.equal(n, 105);
  const gen = (await owner(`select generation from public.km_boss_spawn where character_id=$1 and dungeon='b1' and boss_id='KM-B020'`, [c])).rows[0].generation;
  assert.equal(gen, 105);
  assert.equal(await gold(c) >= 99450, true);                         // giriş ücreti bir kez alındı
  const fees = (await owner(`select count(*)::int n from public.km_ledger where character_id=$1 and note like 'boss_fee:%'`, [c])).rows[0].n;
  assert.equal(fees, 1);
  // Bilinçli çıkış + yeni giriş = yeni ücret
  await rpc(u, 'km_boss_leave', [a1.admission]);
  const a3 = await admit(u, c, 'b1', 2); assert.equal(a3.fee_gold, 550);
  // Farklı zindan ayrı sayaç: B1'de ölü Sv100 bossu B2'de hazır
  await rpc(u, 'km_boss_leave', [a3.admission]);
  const b2 = await admit(u, c, 'b2', 2);
  await kill(u, b2.admission, 'KM-B100');
});

test('BZ-B203/B204 B2: VIP0–3 2, VIP4–5 3, VIP6–7 4 hak; tüm bölgelerde ortak havuz; 3. izinsiz giriş red; VIP düşüşü negatif hak üretmez', async () => {
  const cases = [[0, 2], [3, 2], [4, 3], [5, 3], [6, 4], [7, 4], [9, 4]];
  for (const [v, want] of cases) {
    const { u, c } = await setup(60); await vip(u, v);
    let ok = 0;
    for (let i = 0; i < 6; i++) {
      try { const a = await admit(u, c, 'b2', i % 2 ? 2 : 1); ok++; await rpc(u, 'km_boss_leave', [a.admission]); }
      catch (e) { assert.match(e.message, /KM_NO_ENTRY/); }
    }
    assert.equal(ok, want, `VIP${v}`);
  }
  // Yeniden bağlanma ikinci hak tüketmez; B1/B3 etkilenmez
  const { u, c } = await setup(60);
  const a = await admit(u, c, 'b2', 1); const re = await admit(u, c, 'b2', 1);
  assert.equal(re.admission, a.admission);
  assert.equal((await owner(`select used from public.km_daily_usage where character_id=$1 and content_code='boss_b2'`, [c])).rows[0].used, 1);
  // Bir girişte birden çok boss
  await kill(u, a.admission, 'KM-B020'); await kill(u, a.admission, 'KM-B035'); await kill(u, a.admission, 'KM-B050');
  await rpc(u, 'km_boss_leave', [a.admission]);
  await admit(u, c, 'b2', 2).then((x) => rpc(u, 'km_boss_leave', [x.admission]));
  await rejects(admit(u, c, 'b2', 1), /KM_NO_ENTRY: .*\(2\/2\)/);
  const b3 = await admit(u, c, 'b3', 'KM-B020'); assert.equal(b3.ok, true);  // B3 hakkı ayrı
  // VIP yükselince yalnız sonraki yeni girişte hak artar; düşünce hak negatif olmaz
  await vip(u, 4); const x = await admit(u, c, 'b2', 1); assert.equal(x.rights_left, 0); await rpc(u, 'km_boss_leave', [x.admission]);
  await vip(u, 0); await rejects(admit(u, c, 'b2', 1), /KM_NO_ENTRY: .*\(3\/2\)/);
  // Gece yarısı TSİ: hak yenilenir
  const now = Date.now() / 1000 + off; const nextDay = (Math.floor((now + 10800) / 86400) + 1) * 86400 - 10800;
  await clock(Math.ceil(nextDay - now) + 2);
  const y = await admit(u, c, 'b2', 1); assert.equal(y.rights_left, 1);
});

test('BZ-B202/B205 B2 ve B1 aynı seviyede aynı yeniden doğma, ayrı ganimet; B2 gelişim malzemesi gerçek envantere yazılır', async () => {
  const s = await owner(`select b.boss_id, b.respawn_s from public.km_boss_catalog b where catalog_version='boss-v1' order by level`);
  assert.deepEqual(s.rows.map((r) => r.respawn_s), [180, 300, 600, 900, 1200, 1800, 2700, 3600]);
  const loot = await owner(`select dungeon, gear_ppm, extra_ppm from public.km_boss_loot where loot_version='loot-v1' order by dungeon`);
  assert.deepEqual(loot.rows.map((r) => [r.dungeon, r.gear_ppm, r.extra_ppm]), [['b1', 300000, 0], ['b2', 400000, 350000], ['b3', 700000, 0]]);
  // Gerçek B2 zaferlerinde ek malzeme ve ekipman envantere düşer (yeterli deneme)
  const { u, c } = await setup(150); await vip(u, 7);
  let extras = 0, gear = 0;
  for (let r = 0; r < 4; r++) {
    const a = await admit(u, c, 'b2', 2);
    for (const b of ['KM-B065', 'KM-B080', 'KM-B100', 'KM-B125', 'KM-B150']) {
      const k = await kill(u, a.admission, b); extras += k.r.loot.extras.length; if (k.r.loot.gear) gear++;
    }
    await rpc(u, 'km_boss_leave', [a.admission]); await clock(3601);
  }
  const inv = (await owner(`select code, location, attrs from public.km_item where character_id=$1`, [c])).rows;
  assert.equal(inv.filter((i) => i.code.startsWith('mat.')).length, extras);
  assert.equal(inv.filter((i) => i.code.startsWith('gear.')).length, gear);
  assert.ok(extras > 0 && gear > 0, `extras ${extras} gear ${gear}`);
  for (const i of inv.filter((x) => x.code.startsWith('gear.'))) {
    assert.ok(i.attrs.tier >= 1 && i.attrs.req <= 150 && i.attrs.source === 'b2');
  }
  const mat = await owner('select material from public.km_wallet where character_id=$1', [c]);
  assert.ok(+mat.rows[0].material > 0);
});

test('BZ-B301/B302/B303/B306 B3: 2 hak (VIP7 dahil 3. red), 2 bilet + 1 hak, giriş başına tek savaş, yenilgide ödül yok, tek ödül, ilk zafer kartı', async () => {
  const { u, c } = await setup(150); await vip(u, 7);
  const a = await admit(u, c, 'b3', 'KM-B100');
  assert.equal(a.tickets, 2); assert.equal(a.rights_left, 1);
  // Yenilgi: ödül yok, giriş kapanır
  const f = await rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B100']);
  const lost = await rpc(u, 'km_boss_fight_finish', [f.fight, 'lost', idem()]);
  assert.equal(lost.loot, null);
  await rejects(rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B100']), /KM_EXPIRED|KM_ALREADY/);
  // 2. hak: zafer, tek ödül, tekrar paket aynı makbuz
  const b = await admit(u, c, 'b3', 'KM-B150');
  const f2 = await rpc(u, 'km_boss_fight_start', [b.admission, 'KM-B150']);
  const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id=$1', [f2.fight])).rows[0].dps_ceiling;
  await clock(Math.ceil(f2.boss_hp / dps) + 1);
  const k = idem('b3w'); const w1 = await rpc(u, 'km_boss_fight_finish', [f2.fight, 'won', k]);
  const w2 = await rpc(u, 'km_boss_fight_finish', [f2.fight, 'won', k]);
  assert.equal(w2.replayed, true); assert.deepEqual(w2.loot, w1.loot); assert.equal(w2.receipt, w1.receipt);
  await rejects(rpc(u, 'km_boss_fight_finish', [f2.fight, 'won', idem()]), /KM_ALREADY/);
  assert.equal(w1.refresh_card, true);
  assert.equal((await owner('select count(*)::int n from public.km_loot_log where character_id=$1', [c])).rows[0].n, 1);
  await rejects(rpc(u, 'km_boss_fight_start', [b.admission, 'KM-B150']), /KM_EXPIRED|KM_ALREADY/);
  // 3. giriş: VIP7 de olsa red
  await rejects(admit(u, c, 'b3', 'KM-B020'), /KM_NO_ENTRY/);
  // Seviye: Sv60 karakter Sv100 kişisel bossa giremez
  const { u: u2, c: c2 } = await setup(60);
  await rejects(admit(u2, c2, 'b3', 'KM-B100'), /KM_LOCKED/);
  // Bilet: eski biletler silinmez, günlük 4'e tamamlanır; bilet yoksa giriş yok, hak harcanmaz
  await owner('update public.km_character set boss_tickets = 7, boss_ticket_day = 0 where id=$1', [c2]);
  assert.equal((await admit(u2, c2, 'b3', 'KM-B020')).tickets, 4);   // 7 → en çok 6 (oyun cüzdan doğrulaması) − 2
  const { u: u3, c: c3 } = await setup(60);
  await owner('update public.km_character set boss_tickets = 1, boss_ticket_day = 999999 where id=$1', [c3]);
  await rejects(admit(u3, c3, 'b3', 'KM-B020'), /KM_NO_TICKET/);
  assert.equal((await owner(`select count(*)::int n from public.km_daily_usage where character_id=$1 and content_code='boss_b3' and used>0`, [c3])).rows[0].n, 0);
  // İki oyuncu aynı kişisel boss adıyla ayrı instans
  const { u: p, c: pc } = await setup(60); const { u: q, c: qc } = await setup(60);
  const pa = await admit(p, pc, 'b3', 'KM-B035'); const qa = await admit(q, qc, 'b3', 'KM-B035');
  assert.notEqual(pa.admission, qa.admission);
  await kill(p, pa.admission, 'KM-B035'); await kill(q, qa.admission, 'KM-B035');
});

test('BZ-S06 savaş doğrulaması RED: anında zafer, süre aşımı, aynı spawn generation iki kez, kart yalnız ölü spawn ve atomik', async () => {
  const { u, c } = await setup(60);
  const a = await admit(u, c, 'b1', 1);
  const f = await rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B050']);
  await rejects(rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem()]), /KM_TOO_FAST/);
  await clock(301 + 2);
  await rejects(rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem()]), /KM_EXPIRED/);
  // Süresi geçen savaş spawn'ı öldürmez
  const k = await kill(u, a.admission, 'KM-B050');
  assert.equal(k.r.outcome, 'won');
  await rejects(rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B050']), /KM_NOT_READY/);
  // Kart: yok → red; var → tek spawn hazır, kart −1; hazır spawn'a kart yok; B3'e kart yok
  await rejects(rpc(u, 'km_boss_card_use', [c, 'b1', 'KM-B050', idem()]), /KM_NO_TICKET/);
  await owner('update public.km_character set refresh_cards = 1 where id=$1', [c]);
  const cu = await rpc(u, 'km_boss_card_use', [c, 'b1', 'KM-B050', idem()]);
  assert.equal(cu.cards, 0);
  await rejects(rpc(u, 'km_boss_card_use', [c, 'b1', 'KM-B050', idem()]), /zaten hazır/);
  await rejects(rpc(u, 'km_boss_card_use', [c, 'b3', 'KM-B050', idem()]), /yalnız B1\/B2/);
  await kill(u, a.admission, 'KM-B050');
  // Eşzamanlı iki "öldürme" aynı spawn için: biri başlar, diğeri devam eden savaş nedeniyle reddedilir
  await clock(601);
  const both = await Promise.allSettled([rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B050']), rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B050'])]);
  assert.equal(both.filter((x) => x.status === 'fulfilled').length, 1);
  // Hareketsizlik: açık B1 girişi süre sonunda kendiliğinden kapanır, savaş açıkken kapanmaz
  const fid = both.find((x) => x.status === 'fulfilled').value.fight;
  await rpc(u, 'km_boss_fight_finish', [fid, 'lost', idem()]);
  await clock(1801);
  await rejects(rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B020']), /KM_EXPIRED/);
});

test('BZ-S07 atomiklik: ganimet yazımında hata → altın/malzeme/eşya/spawn/makbuz değişmez; sonra normal zafer', async () => {
  const { u, c } = await setup(60);
  const a = await admit(u, c, 'b1', 1);
  const g0 = await gold(c);
  await owner(`create or replace function km_private.qa_fail() returns trigger language plpgsql as $$ begin raise exception 'QA_FAIL'; end $$`);
  await owner('create trigger qa_fail before insert on public.km_loot_log for each row execute function km_private.qa_fail()');
  try {
    const f = await rpc(u, 'km_boss_fight_start', [a.admission, 'KM-B035']);
    const dps = +(await owner('select dps_ceiling from public.km_boss_fight where id=$1', [f.fight])).rows[0].dps_ceiling;
    await clock(Math.ceil(f.boss_hp / dps) + 1);
    await rejects(rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem()]), /QA_FAIL/);
    assert.equal(await gold(c), g0);
    const s = (await owner(`select generation from public.km_boss_spawn where character_id=$1 and boss_id='KM-B035'`, [c])).rows[0];
    assert.equal(s.generation, 0);
    assert.equal((await owner(`select count(*)::int n from public.km_item where character_id=$1`, [c])).rows[0].n, 0);
    assert.equal((await owner(`select status from public.km_boss_fight where id=$1`, [f.fight])).rows[0].status, 'active');
  } finally {
    await owner('drop trigger qa_fail on public.km_loot_log'); await owner('drop function km_private.qa_fail()');
  }
  const ok = await owner(`select id from public.km_boss_fight where character_id=$1 and status='active'`, [c]);
  const r = await rpc(u, 'km_boss_fight_finish', [ok.rows[0].id, 'won', idem()]);
  assert.equal(r.outcome, 'won');
});

test('BZ-S09 gece yarısı: 23:59 giriş, 00:00 sonrası zafer → tek ödül, eski giriş kendi gününe bağlı; yeni günde yeni hak', async () => {
  const { u, c } = await setup(60);
  const now = Date.now() / 1000 + off; const nextDay = (Math.floor((now + 10800) / 86400) + 1) * 86400 - 10800;
  await clock(Math.floor(nextDay - now) - 30);
  const a1 = await admit(u, c, 'b3', 'KM-B020'); const a2day = (await owner('select day from public.km_boss_admission where id=$1', [a1.admission])).rows[0].day;
  await rpc(u, 'km_boss_leave', [a1.admission]);
  const a2 = await admit(u, c, 'b3', 'KM-B020');
  await rejects(admit(u, c, 'b3', 'KM-B035'), /KM_CONFLICT|KM_NO_ENTRY/);
  const f = await rpc(u, 'km_boss_fight_start', [a2.admission, 'KM-B020']);
  await clock(60);                                                   // gün döndü
  const w = await rpc(u, 'km_boss_fight_finish', [f.fight, 'won', idem()]);
  assert.equal(w.outcome, 'won');
  const a3 = await admit(u, c, 'b3', 'KM-B020');
  const d3 = (await owner('select day from public.km_boss_admission where id=$1', [a3.admission])).rows[0].day;
  assert.equal(d3, a2day + 1); assert.equal(a3.rights_left, 1);
  assert.equal((await owner('select count(*)::int n from public.km_loot_log where character_id=$1', [c])).rows[0].n, 1);
});

test('BZ-E01/E02 ganimet: 100 000 tohumlu çekiliş, oranlar tabloya uygun, yasak yıldız yok, B3 > B2 > B1, aynı çekiliş aynı sonuç', async () => {
  // Deterministik çekiliş: u_k = md5(tohum|k) → [0,1). Sunucu fonksiyonunun kendisi kullanılır.
  const q = (d, lv, extras) => owner(`
    with s as (select i, array(select ('x' || substr(md5($1 || ':' || i || ':' || k), 1, 8))::bit(32)::bigint / 4294967296.0
                               from generate_series(1, 8) k)::numeric[] u from generate_series(1, 100000) i),
    r as (select km_private.loot_roll($1, 'loot-v1', $2, $3::text[], u) x from s)
    select count(*) filter (where x->'gear' <> 'null') ::int gear,
           count(*) filter (where (x->'gear'->>'rarity')::int = 5)::int r5,
           count(*) filter (where (x->'gear'->>'stars')::int > 0 and (x->'gear'->>'rarity')::int <> 5)::int bad_star,
           max((x->'gear'->>'stars')::int) max_star,
           count(*) filter (where (x->'gear'->>'stars')::int = 1)::int s1,
           count(*) filter (where (x->'gear'->>'stars')::int = 5)::int s5,
           sum(jsonb_array_length(x->'extras'))::int extras,
           count(distinct x->'gear'->>'slot')::int slots,
           max((x->'gear'->>'tier')::int) tier
      from r`, [d, lv, extras]);
  const b1 = (await q('b1', 150, null)).rows[0], b2 = (await q('b2', 150, '{gem,pet_evo}')).rows[0], b3 = (await q('b3', 150, null)).rows[0];
  const near = (x, p, n = 100000) => Math.abs(x / n - p) < 4 * Math.sqrt(p * (1 - p) / n);
  assert.ok(near(b1.gear, 0.30) && near(b2.gear, 0.40) && near(b3.gear, 0.70), JSON.stringify([b1.gear, b2.gear, b3.gear]));
  assert.ok(b3.gear > b2.gear && b2.gear > b1.gear);
  for (const r of [b1, b2, b3]) { assert.equal(r.bad_star, 0); assert.equal(r.slots, 10); assert.equal(r.tier, 10); }
  assert.ok(near(b1.r5, 0.30 * 0.03));
  // Sv150 → kademe 10 (oyundaki KM3163_REQ[10] = 150): 1–3★ yasal; 4★ (kademe ≥12) ve 5★ (≥20) yasak
  assert.equal(b3.max_star, 3); assert.equal(b3.s5, 0);
  assert.ok(near(b2.extras, 0.35, 200000), String(b2.extras));   // 2 ek malzeme × 100 000 çekiliş, her biri %35
  // Sv20 → kademe 4: yalnız 1★ ve 2★ yasal, yalnız ilk 6 yuva değil (kademe ≥2) → 10 yuva
  const low = (await q('b3', 20, null)).rows[0];
  assert.equal(low.tier, 4); assert.ok(low.max_star <= 2);
  const t1 = (await q('b1', 3, null)).rows[0];          // kademe 1 → 6 yuva, yıldız yok
  assert.equal(t1.slots, 6); assert.equal(t1.max_star, 0);
  // Tekrar oynatma: aynı u aynı sonuç
  const u = '{0.1,0.5,0.99,0.2,0.1,0.1,0.1,0.1}';
  const x1 = await owner(`select km_private.loot_roll('b3','loot-v1',150,null,$1::numeric[]) x`, [u]);
  const x2 = await owner(`select km_private.loot_roll('b3','loot-v1',150,null,$1::numeric[]) x`, [u]);
  assert.deepEqual(x1.rows[0].x, x2.rows[0].x);
  assert.equal(x1.rows[0].x.gear.rarity, 5);
});

test.after(async () => { await setClock(0); await pool.end(); });
