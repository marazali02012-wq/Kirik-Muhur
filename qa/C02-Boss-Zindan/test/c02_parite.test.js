// C02 FACT CHECK: istemci boss verisi ile sunucu göçleri birebir mi? (Node test runner, tarayıcısız)
// Kullanım: C02_HTML=/yol/c02.html [C02_TABAN=/yol/c01.html] node --test test/c02_parite.test.js
// Sunucu kaynakları salt okunur: online/supabase/migrations/20261206000004_boss.sql ve 20261206000008_boss_v2_katalog.sql
const test = require('node:test'); const assert = require('node:assert/strict');
const fs = require('fs'); const path = require('path'); const vm = require('vm');
const ROOT = path.resolve(__dirname, '../../..'); const MIG = path.join(ROOT, 'online/supabase/migrations');
const HTML = process.env.C02_HTML; if (!HTML) throw Error('C02_HTML gerekli');

function grab(src, re, what) { const m = re.exec(src); if (!m) throw Error('bulunamadı: ' + what); return m[1]; }
function client(file) {
  const s = fs.readFileSync(file, 'utf8');
  const ctx = {}; vm.createContext(ctx);
  const ev = (x) => JSON.parse(JSON.stringify(vm.runInContext('(' + x + ')', ctx))); // ayrı realm → düz JSON
  return {
    fam: ev(grab(s, /const KM27_FAM=Object\.freeze\((\[\[.*?\]\])\);/s, 'KM27_FAM')),
    b2x: ev(grab(s, /const KM29_B2X=Object\.freeze\((\{.*?\})\);/s, 'KM29_B2X')),
    reg: ev(grab(s, /const KM27_REG=Object\.freeze\((\[\[.*?\]\])\.map/s, 'KM27_REG')),
    km27: grab(s, /const KM27=Object\.freeze\((\{[^;]*?\})\);/s, 'KM27'),
    defs: grab(s, /(const KM27_DEFS=[^;]*;)/, 'KM27_DEFS'), raw: s
  };
}
function serverCatalog() {
  const rows = []; const re = /\('(boss-v[12])',\s*'(KM-B\d{3})',\s*'(\w+)',\s*'([^']+)',\s*(\d+),\s*(\d+),\s*(\d+),\s*'\{([^}]*)\}'(?:,\s*(true|false))?\)/g;
  for (const f of ['20261206000004_boss.sql', '20261206000008_boss_v2_katalog.sql']) {
    const s = fs.readFileSync(path.join(MIG, f), 'utf8'); let m;
    while ((m = re.exec(s))) rows.push({ ver: m[1], id: m[2], name: m[4], lv: +m[5], resp: +m[6], reg: +m[7], ex: m[8].split(','), b3: m[9] !== 'false' });
  }
  return rows;
}
const C = client(HTML), S = serverCatalog();
const v1 = S.filter(r => r.ver === 'boss-v1'), v2 = S.filter(r => r.ver === 'boss-v2');

test('P01 sunucu kataloğu okundu: v1 8 aile, v2 ek 22 aile (19 + 3 Peri)', () => {
  assert.equal(v1.length, 8); assert.equal(v2.length, 22);
});
test('P02 istemci KM27_FAM = sunucu v1 ∪ v2 (kimlik, ad, Sv, yeniden doğma, bölge birebir, sıra dahil)', () => {
  const srv = [...v1, ...v2].map(r => [r.id, r.name, r.lv, r.resp, r.reg]);
  assert.deepEqual(C.fam.map(f => f.slice(0, 5)), srv);
});
test('P03 B2 gelişim havuzu (KM29_B2X) = sunucu b2_extras, her aile için', () => {
  for (const r of [...v1, ...v2]) assert.deepEqual(C.b2x[r.id], r.ex, r.id);
  assert.equal(Object.keys(C.b2x).length, 30);
});
test('P04 Kişisel Boss (B3): Peri aileleri hariç (sunucu in_b3=false) — KM27_DEFS süzgeci', () => {
  const peri = v2.filter(r => !r.b3).map(r => r.id); assert.deepEqual(peri, ['KM-B501', 'KM-B502', 'KM-B503']);
  assert.ok(C.defs.includes("KM27_FAM.filter(f=>z!=='3'||f[4]!==7)"), C.defs);
  assert.ok(peri.every(id => C.fam.find(f => f[0] === id)[4] === 7));
});
test('P05 bölge tablosu ve ücret/VIP eşikleri sunucuyla aynı', () => {
  const s = fs.readFileSync(path.join(MIG, '20261206000004_boss.sql'), 'utf8');
  const re = /\((\d), '([^']+)',\s+(\d+),\s+(\d+), (true|false),\s+(\d+), (\d+)\)/g; const R = []; let m;
  while ((m = re.exec(s))) R.push({ n: +m[1], name: m[2], min: +m[3], max: +m[4], peri: m[5] === 'true', fee: +m[6], free: +m[7] });
  assert.equal(R.length, 7);
  assert.deepEqual(C.reg.map(r => r.slice(0, 4)), R.map(r => [r.n, r.name, r.min, r.max]));
  const k = JSON.parse(JSON.stringify(vm.runInNewContext('(' + C.km27.replace(/Object\.freeze\(/g, '(') + ')')));
  assert.deepEqual(k.fee, R.map(r => r.fee)); assert.deepEqual(k.free, R.map(r => r.free));
  const cfg = /"b2_rights_by_vip":(\[[^\]]+\])/.exec(s)[1]; assert.deepEqual(k.b2, JSON.parse(cfg));
  assert.equal(k.idle, +/"inactivity_s":(\d+)/.exec(s)[1]);
});
test('P06 her aile kendi bölge aralığında; 1–7 her bölgede en az bir boss', () => {
  const reg = Object.fromEntries(C.reg.map(r => [r[0], r]));
  for (const f of C.fam) { const r = reg[f[4]]; assert.ok(f[2] >= Math.min(r[2], f[2] <= 50 ? 1 : r[2]) && f[2] <= r[3], f[0] + ' Sv' + f[2] + ' bölge ' + f[4]); }
  for (let n = 1; n <= 7; n++) assert.ok(C.fam.some(f => f[4] === n), 'bölge ' + n);
});
test('P07 kesin süreler: Sv50 600 sn, Sv100 1800 sn; süreler seviyeyle azalmaz', () => {
  assert.equal(C.fam.find(f => f[2] === 50)[3], 600); assert.equal(C.fam.find(f => f[2] === 100)[3], 1800);
  for (let i = 1; i < C.fam.length; i++) assert.ok(C.fam[i][3] >= C.fam[i - 1][3], C.fam[i][0]);
});
test('P08 adlar özgün: başka boss adıyla çakışma yok, tekrar yok', () => {
  const names = C.fam.map(f => f[1]); assert.equal(new Set(names).size, names.length);
  assert.equal(new Set(C.fam.map(f => f[0])).size, C.fam.length);
});
if (process.env.C02_TABAN) test('P09 RED: taban (C01) istemci bölge 3–7 boss içermez — parite kırılır', () => {
  const T = client(process.env.C02_TABAN);
  assert.equal(T.fam.length, 8); assert.ok(!T.fam.some(f => f[4] >= 3));
  assert.throws(() => assert.deepEqual(T.fam.map(f => f.slice(0, 5)), [...v1, ...v2].map(r => [r.id, r.name, r.lv, r.resp, r.reg])));
});
