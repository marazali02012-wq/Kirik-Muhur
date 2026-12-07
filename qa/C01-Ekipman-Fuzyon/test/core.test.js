'use strict';
// node --test qa/C01-Ekipman-Fuzyon/test/core.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const C = require('../km_c01_core.js');

// --- kontrollü fikstür (doğal oynanış değildir) ---
function world() {
  const gear = {}, inv = [], equipment = { weapon: null };
  let seq = 0, coins = 100000, saveOk = true;
  const add = (o) => { const id = 'g' + (++seq); gear[id] = Object.assign({ gen: true, ench: 0 }, o); inv.push(id); return id; };
  const ctx = {
    item: id => gear[id] || null,
    equipped: id => Object.values(equipment).includes(id),
    inBag: id => inv.filter(x => x === id).length === 1,
    engineOk: (id, slot, tier) => { const d = gear[id]; return !!d && d.slot === slot && d.tier === tier && !d.ench; },
    stones: () => 0
  };
  const io = {
    snapshot: () => ({ gear: JSON.parse(JSON.stringify(gear)), inv: inv.slice(), seq, coins }),
    restore: s => { for (const k of Object.keys(gear)) delete gear[k]; Object.assign(gear, s.gear); inv.splice(0, inv.length, ...s.inv); seq = s.seq; coins = s.coins; },
    pay: () => { if (coins < 1400) return false; coins -= 1400; return true; },
    consume: ids => { for (const id of ids) { inv.splice(inv.indexOf(id), 1); delete gear[id]; } },
    make: o => add({ slot: o.slot, tier: o.tier, rarity: o.rarity, stars: o.stars, color: o.color }),
    stamp: (uid, r) => { gear[uid].c01 = { r: r.id, recipe: r.recipe }; },
    save: () => saveOk,
    now: () => 1765000000000
  };
  return { gear, inv, equipment, ctx, io, add, setSave: v => { saveOk = v; }, coins: () => coins };
}
const red2 = (o = {}) => Object.assign({ slot: 'weapon', tier: 6, rarity: 5, stars: 2 }, o);
const guard = () => ({ busy: false, tokens: new Set() });

test('katalog: geçerli, yalnız red2_red3 aktif', () => {
  assert.deepEqual(C.validateCatalog(C.RECIPES), []);
  assert.deepEqual(C.RECIPES.filter(C.isActive).map(r => r.id), ['red2_red3']);
});
test('katalog: açık parametreli tarif aktif yapılırsa doğrulayıcı reddeder', () => {
  const pink = Object.assign({}, C.recipe('red3_pink'), { status: 'active' });
  assert.ok(C.validateCatalog([pink]).includes('red3_pink:active-with-open-parameter'));
  assert.equal(C.isActive(pink), false);
});
test('katalog: yanlış aile taşı reddedilir', () => {
  const bad = Object.assign({}, C.recipe('red3_pink'), { stone: { kind: 'canavar_runu', count: 1 } });
  assert.ok(C.validateCatalog([bad]).includes('red3_pink:stone-family'));
  assert.equal(C.stoneFits('red3_pink', 'run_tasi'), true);
  assert.equal(C.stoneFits('red3_pink', 'canavar_runu'), false);
  assert.equal(C.stoneFits('pet_red3_pink', 'run_tasi'), false);
  assert.equal(C.stoneFits('inner_red_pink', 'ic_zirh_runu'), true);
});
test('onaysız pembe/prizma/pet/iç zırh tarifleri üretime kapalı', () => {
  const w = world(); const ids = [1, 2, 3, 4, 5].map(() => w.add(red2({ stars: 3 })));
  for (const id of ['red3_pink', 'pink_prism', 'pet_red3_pink', 'inner_red_pink'])
    assert.equal(C.fuse(id, ids, w.ctx, w.io, guard()).code, 'RECIPE_PENDING', id);
  assert.equal(w.inv.length, 5);
});

test('renk ekseni: eski kayıtlar türetilir, yazılmaz', () => {
  const legacy = { slot: 'helm', tier: 12, rarity: 5, stars: 2 };
  const snap = JSON.stringify(legacy);
  assert.equal(C.colorOf(legacy), 'kirmizi');
  assert.equal(C.qualityLabel(legacy), 'Kırmızı 2★');
  assert.equal(JSON.stringify(legacy), snap, 'okuma kaydı değiştirmemeli');
  assert.equal(C.colorOf({ rarity: 5, stars: 3 }), 'kirmizi');
  assert.equal(C.colorOf({ rarity: 5, stars: 4 }), 'pembe');
  assert.equal(C.colorOf({ rarity: 5, stars: 5 }), 'prizma');
  assert.equal(C.colorOf({ rarity: 5, stars: 0 }), 'turuncu');
  assert.equal(C.colorOf({ rarity: 3 }), 'mavi');
  // Açık renk alanı yıldızdan bağımsız eksen: pembe 3★ ifade edilebilir.
  assert.equal(C.qualityLabel({ rarity: 5, stars: 3, color: 'pembe' }), 'Pembe 3★');
  assert.equal(C.colorOf({ rarity: 5, stars: 3, color: 'bozuk' }), 'kirmizi', 'geçersiz renk türetmeye düşer');
});
test('eski 4★/5★ eşya silinmez/düşürülmez (salt okuma)', () => {
  const d = { rarity: 5, stars: 5, tier: 22 };
  assert.equal(C.starsOf(d), 5);
  
  assert.equal(d.stars, 5, 'kaynak nesne değişmez');
});

test('doğrudan ödül: yalnız 2★; 1★ ve 3–5★ → 2★ (K4+), K<4 → 0★ Kadim', () => {
  for (const s of [1, 3, 4, 5]) {
    const r = C.clampDirect({ rarity: 5, stars: s, tier: 10 }, 'boss:b3');
    assert.equal(r.stars, 2); assert.equal(r.c01Clamped.from, s); assert.equal(r.rarity, 5);
  }
  const low = C.clampDirect({ rarity: 5, stars: 1, tier: 3 }, 'boss:b1');
  assert.equal(low.stars, 0, 'K3 kademesinde 2★ yasal değil; 1★ verilmez'); assert.equal(low.rarity, 5);
  for (const s of [0, 2]) { const o = { rarity: 5, stars: s, tier: 8 }; assert.equal(C.clampDirect(o, 'x'), o); }
  const src = { rarity: 5, stars: 4, tier: 12 }; C.clampDirect(src, 'x'); assert.equal(src.stars, 4, 'kaynak nesne değişmez');
});
test('GREEN: 5 kırmızı 2★ → 1 kırmızı 3★, tek makbuz, ödeme', () => {
  const w = world(); const ids = [1, 2, 3, 4, 5].map(() => w.add(red2()));
  const r = C.fuse('red2_red3', ids, w.ctx, w.io, guard(), 't1');
  assert.equal(r.ok, true, JSON.stringify(r));
  assert.equal(w.inv.length, 1);
  const out = w.gear[r.uid];
  assert.equal(out.stars, 3); assert.equal(out.color, 'kirmizi'); assert.equal(out.tier, 6); assert.equal(out.slot, 'weapon');
  assert.equal(out.c01.r, r.receipt.id);
  assert.deepEqual(r.receipt.inputs, ids);
  assert.equal(w.coins(), 100000 - 1400);
  for (const id of ids) assert.equal(w.gear[id], undefined);
});

const cases = [
  ['4 girdi', w => [1, 2, 3, 4].map(() => w.add(red2())), 'COUNT'],
  ['6 girdi', w => [1, 2, 3, 4, 5, 6].map(() => w.add(red2())), 'COUNT'],
  ['aynı eşya iki kez', w => { const a = [1, 2, 3, 4].map(() => w.add(red2())); return [...a, a[0]]; }, 'DUPLICATE'],
  ['yanlış yıldız (1★)', w => [...[1, 2, 3, 4].map(() => w.add(red2())), w.add(red2({ stars: 1 }))], 'STARS'],
  ['yanlış yıldız (3★)', w => [...[1, 2, 3, 4].map(() => w.add(red2())), w.add(red2({ stars: 3 }))], 'STARS'],
  ['yanlış renk (açık pembe 2★)', w => [...[1, 2, 3, 4].map(() => w.add(red2())), w.add(red2({ color: 'pembe' }))], 'COLOR'],
  ['yanlış nadirlik', w => [...[1, 2, 3, 4].map(() => w.add(red2())), w.add(red2({ rarity: 4, stars: 0 }))], 'RARITY'],
  ['yanlış yuva', w => [...[1, 2, 3, 4].map(() => w.add(red2())), w.add(red2({ slot: 'helm' }))], 'SLOT'],
  ['yanlış kademe', w => [...[1, 2, 3, 4].map(() => w.add(red2())), w.add(red2({ tier: 7 }))], 'TIER'],
  ['kademe < 5', w => [1, 2, 3, 4, 5].map(() => w.add(red2({ tier: 4 }))), 'TIER_MIN'],
  ['güçlendirilmiş eşya (motor kuralı)', w => [...[1, 2, 3, 4].map(() => w.add(red2())), w.add(red2({ ench: 3 }))], 'ENGINE'],
  ['kuşanılmış eşya', w => { const a = [1, 2, 3, 4, 5].map(() => w.add(red2())); w.equipment.weapon = a[2]; return a; }, 'EQUIPPED'],
  ['çantada olmayan', w => { const a = [1, 2, 3, 4, 5].map(() => w.add(red2())); w.inv.splice(w.inv.indexOf(a[1]), 1); return a; }, 'NOT_IN_BAG'],
  ['var olmayan kimlik', w => [...[1, 2, 3, 4].map(() => w.add(red2())), 'g999'], 'MISSING']
];
for (const [name, build, code] of cases) {
  test('RED: ' + name + ' → ' + code + ', hiçbir şey tüketilmez', () => {
    const w = world(); const ids = build(w); const before = JSON.stringify([w.gear, w.inv]);
    const r = C.fuse('red2_red3', ids, w.ctx, w.io, guard());
    assert.equal(r.ok, false); assert.equal(r.code, code);
    assert.equal(JSON.stringify([w.gear, w.inv]), before);
    assert.equal(w.coins(), 100000);
  });
}

test('RED: kayıt yazılamazsa tam geri alma', () => {
  const w = world(); const ids = [1, 2, 3, 4, 5].map(() => w.add(red2())); w.setSave(false);
  const before = JSON.stringify([w.gear, w.inv]);
  const r = C.fuse('red2_red3', ids, w.ctx, w.io, guard(), 'tx');
  assert.equal(r.code, 'SAVE');
  assert.equal(JSON.stringify([w.gear, w.inv]), before); assert.equal(w.coins(), 100000);
});
test('RED: yetersiz altın → tüketim yok', () => {
  const w = world(); const ids = [1, 2, 3, 4, 5].map(() => w.add(red2())); w.io.pay = () => false;
  const before = JSON.stringify([w.gear, w.inv]);
  assert.equal(C.fuse('red2_red3', ids, w.ctx, w.io, guard()).code, 'FUNDS');
  assert.equal(JSON.stringify([w.gear, w.inv]), before);
});
test('çift tıklama: aynı jeton ikinci kez → REPLAY, tek çıktı', () => {
  const w = world(); const g = guard();
  const ids = [1, 2, 3, 4, 5].map(() => w.add(red2()));
  const more = [1, 2, 3, 4, 5].map(() => w.add(red2()));
  assert.equal(C.fuse('red2_red3', ids, w.ctx, w.io, g, 'tok').ok, true);
  const again = C.fuse('red2_red3', more, w.ctx, w.io, g, 'tok');
  assert.equal(again.code, 'REPLAY');
  assert.equal(w.inv.length, 6, 'ikinci 5 eşya korunur');
  assert.equal(Object.values(w.gear).filter(d => d.stars === 3).length, 1);
});
test('çift tıklama: işlem sürerken ikinci çağrı → BUSY', () => {
  const w = world(); const g = guard(); g.busy = true;
  const ids = [1, 2, 3, 4, 5].map(() => w.add(red2()));
  assert.equal(C.fuse('red2_red3', ids, w.ctx, w.io, g, 'x').code, 'BUSY');
  assert.equal(w.inv.length, 5);
});
test('aynı girdiler ikinci kez (yeniden yükleme sonrası tekrar gönderme) → MISSING', () => {
  const w = world(); const ids = [1, 2, 3, 4, 5].map(() => w.add(red2()));
  assert.equal(C.fuse('red2_red3', ids, w.ctx, w.io, guard(), 'a').ok, true);
  assert.equal(C.fuse('red2_red3', ids, w.ctx, w.io, guard(), 'b').code, 'MISSING');
});
test('dolu çanta: füzyon net 4 yer açar, çıktı kaybolmaz', () => {
  const w = world(); const ids = [1, 2, 3, 4, 5].map(() => w.add(red2()));
  for (let i = 0; i < 37; i++) w.add({ slot: 'ring', tier: 1, rarity: 1, stars: 0 });
  assert.equal(w.inv.length, 42);
  const r = C.fuse('red2_red3', ids, w.ctx, w.io, guard());
  assert.equal(r.ok, true); assert.equal(w.inv.length, 38); assert.ok(w.inv.includes(r.uid));
});
