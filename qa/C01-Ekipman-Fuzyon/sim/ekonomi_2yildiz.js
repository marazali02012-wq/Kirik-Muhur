'use strict';
// C01 ekonomi simülasyonu — 3–5★ ve 1★ doğrudan düşüş kaldırılınca 2★ arzı ve füzyonla 3★ erişimi.
// Sabitler gerçek aday HTML'den okunur (KM27_FAM, KM27_LOOT, KM27_STAR, KM27_STARMIN, KM3163_REQ); elle kopyalanmaz.
// Kullanım: node ekonomi_2yildiz.js <index.html> [çıktı.json]
// VARSAYIM (onaylı değil): günlük B1 öldürme sayısı profillere göre; B2 2 hak (VIP0), B3 2 hak; sabit seviye bandı.
const fs = require('fs'), vm = require('vm');
const [html, outPath] = process.argv.slice(2);
const src = fs.readFileSync(html, 'utf8');
function grab(re) { const m = re.exec(src); if (!m) throw Error('bulunamadı: ' + re); return m[0]; }
const code = [
  grab(/const KM27_LOOT=Object\.freeze\(\{[^;]*\}\);/),
  grab(/const KM27_STAR=Object\.freeze\(\[[^\]]*\]\),KM27_STARMIN=Object\.freeze\(\[[^\]]*\]\);/),
  grab(/const KM27_FAM=Object\.freeze\(\[\[[\s\S]*?\]\]\);/),
  grab(/const KM3163_REQ=\[[^;]*;/),
  grab(/const KM3101_RULES=[\s\S]*?;\n/)
].join('\n') + '\n;({KM27_LOOT,KM27_STAR,KM27_STARMIN,KM27_FAM,KM3163_REQ,KM3101_RULES})';
const C = vm.runInNewContext(code, {Object, Array, Math});
const tierOf = l => { let t = 1; for (let i = 2; i < C.KM3163_REQ.length; i++) if (l >= C.KM3163_REQ[i]) t = i; return t; };
const SLOTS = 10;

// deterministik RNG (mulberry32)
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function pick(w, u) { const t = w.reduce((a, b) => a + b, 0); if (t <= 0) return 0; let x = u * t; for (let i = 0; i < w.length; i++) { x -= w[i]; if (x < 0) return i + 1; } return w.length; }
// km27Loot ile aynı zar sırası
function roll(bz, lv, u) {
  const L = C.KM27_LOOT[bz], tier = tierOf(lv);
  if (u() * 100 >= L.gear) return null;
  const n = tier < 2 ? 6 : SLOTS, slot = Math.min(n - 1, Math.floor(u() * n)), rar = pick(L.rar, u());
  let stars = 0; if (rar === 5) stars = pick(C.KM27_STAR.map((x, i) => tier >= C.KM27_STARMIN[i] ? x : 0), u());
  return { slot, tier, rar, stars, gold: Math.floor(lv * L.gold) };
}
const RULES = {
  TABAN: s => s,
  // A: aday — yıldızlı her Kadim zarı 2★ (2★ yasal değilse 0★). Kadim oranı ve 2★ zarı korunur.
  A_hepsi_2: (s, tier) => s === 0 ? 0 : (tier >= C.KM27_STARMIN[1] ? 2 : 0),
  // B: yalnız özgün 2★ zarı 2★ kalır; 1/3/4/5★ zarı 0★ Kadim olur. 2★ arzı tabanla birebir.
  B_yalniz_2: (s) => s === 2 ? 2 : 0
};
const PROFILES = { hafif: { b1: 3, kule: true }, orta: { b1: 10, kule: true }, yogun: { b1: 25, kule: true } };
const LEVELS = [35, 50, 80, 100, 150];
const DAYS = [7, 30, 90];
const b3Daily = C.KM3101_RULES.individual.daily;

function sim(rule, prof, lv, days, seed) {
  const u = rng(seed), bosses = C.KM27_FAM.filter(f => f[2] <= lv);
  const top = bosses[bosses.length - 1];
  const out = { s1: 0, s2: 0, s3d: 0, s4d: 0, s5d: 0, kadim0: 0, gear: 0, gold: 0, fused3: 0, fuseGold: 0 };
  const groups = new Map(); let first3 = null;
  const add2 = (k, d) => { const n = (groups.get(k) || 0) + 1; groups.set(k, n); if (n === 5 && first3 === null && +k.split(':')[1] >= 5) first3 = d + 1; };
  for (let d = 0; d < days; d++) {
    // Kule günlük ödülü (km3163DailyGear): yuva = gün % 10, kademe = Sv kademesi (oyuncu kendi seviyesindeki katları geçmiş varsayımı),
    // taban yıldız = yasal en yüksek − 1; kural uygulanır.
    if (prof.kule) { const t = tierOf(lv), mx = C.KM27_STARMIN.filter(m => t >= m).length, s0 = Math.max(0, mx - 1);
      const s = s0 ? RULES[rule](s0, t) : 0; if (s === 2) { out.s2k = (out.s2k || 0) + 1; add2((d % SLOTS) + ':' + t, d); } else if (s >= 3) out['s' + s + 'k'] = (out['s' + s + 'k'] || 0) + 1; }
    const runs = [...Array(prof.b1).fill('1'), ...Array(2).fill('2'), ...Array(b3Daily).fill('3')];
    for (const bz of runs) {
      const r = roll(bz, top[2], u); if (!r) continue;
      out.gear++; out.gold += r.gold;
      if (r.rar !== 5) continue;
      const s = RULES[rule](r.stars, r.tier);
      if (s === 0) out.kadim0++; else if (s === 1) out.s1++; else if (s === 2) { out.s2++; add2(r.slot + ':' + r.tier, d); }
      else if (s === 3) out.s3d++; else if (s === 4) out.s4d++; else out.s5d++;
    }
  }
  // Füzyon: aynı yuva+kademe 5 adet 2★ → 1 3★ (K5+ şartı); maliyet mevcut formül 40·K·7 altın.
  for (const [k, n] of groups) { const t = +k.split(':')[1]; if (t < 5) continue; const f = Math.floor(n / 5); out.fused3 += f; out.fuseGold += f * 40 * t * 7; }
  out.toplam3 = out.s3d + out.fused3 + (out.s3k || 0); out.ilk3gun = first3 === null ? days + 1 : first3;
  return out;
}
const N = 200, res = [];
for (const [pn, prof] of Object.entries(PROFILES)) for (const lv of LEVELS) for (const days of DAYS) for (const rule of Object.keys(RULES)) {
  const acc = {};
  for (let i = 0; i < N; i++) { const o = sim(rule, prof, lv, days, 1000 + i); for (const [k, v] of Object.entries(o)) acc[k] = (acc[k] || 0) + v; }
  for (const k of Object.keys(acc)) acc[k] = +(acc[k] / N).toFixed(2);
  res.push({ profil: pn, b1_gunluk: prof.b1, sv: lv, kademe: tierOf(lv), gun: days, kural: rule, ...acc });
}
const rows = res.filter(r => r.gun === 90 && [35, 150].includes(r.sv));
console.log('90 gün | profil sv K kural | boss2★ kule2★ 1★ boss3★ kule3★ füzyon3★ TOPLAM3★ | ilk füzyon günü(ort; >90=yok) | füzyon altını / boss altını');
for (const r of rows) console.log([r.profil, r.sv, 'K' + r.kademe, r.kural.padEnd(10), '|', r.s2, r.s2k || 0, r.s1, r.s3d, r.s3k || 0, r.fused3, r.toplam3, '|', r.ilk3gun, '|', r.fuseGold, '/', r.gold].join(' '));
if (outPath) fs.writeFileSync(outPath, JSON.stringify({ not: 'Monte Carlo, ' + N + ' tohum; varsayımlar dosya başında', b3Daily, sonuc: res }, null, 1));
