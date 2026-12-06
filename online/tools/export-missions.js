#!/usr/bin/env node
// N16 hazırlığı: oyun HTML'indeki hikâye görev tablosunu (KM323_STORY) sunucu içerik tohumuna çevirir.
// HTML'i değiştirmez. Dizi metni yalıtılmış vm bağlamında (global yok) değerlendirilir.
// Kullanım: node tools/export-missions.js <index.html> <content_version> [--json]
'use strict';
const fs = require('fs'), vm = require('vm'), crypto = require('crypto');
const [html, ver, flag] = process.argv.slice(2);
if (!html || !/^[a-z0-9_.-]{1,40}$/.test(ver || '')) { console.error('usage: export-missions.js <index.html> <content_version> [--json]'); process.exit(2); }
const src = fs.readFileSync(html, 'utf8');
const sha = crypto.createHash('sha256').update(fs.readFileSync(html)).digest('hex');
const start = src.indexOf('const KM323_STORY=[');
if (start < 0) throw Error('KM323_STORY bulunamadı');
// Parantez dengesiyle eşleşen kapanışı bul (dizgi içindekileri atla).
function balanced(from, open, close) {
  let i = src.indexOf(open, from), depth = 0, q = null;
  for (; i < src.length; i++) {
    const c = src[i];
    if (q) { if (c === '\\') i++; else if (c === q) q = null; continue; }
    if (c === "'" || c === '"' || c === '`') q = c;
    else if (c === open) depth++;
    else if (c === close && --depth === 0) return [src.indexOf(open, from), i + 1];
  }
  throw Error('dengesiz ' + open);
}
const ev = (code) => vm.runInNewContext('(' + code + ')', Object.create(null), { timeout: 1000 });
const [a0, a1] = balanced(start, '[', ']');
const story = ev(src.slice(a0, a1));
// Sonraki bölümler KM323_STORY.push(...) ile eklenir (oyundaki sırayla).
for (let k = src.indexOf('KM323_STORY.push('); k >= 0; k = src.indexOf('KM323_STORY.push(', k + 1)) {
  const [p0, p1] = balanced(k, '(', ')'); story.push(...ev('[' + src.slice(p0 + 1, p1 - 1) + ']'));
}
// Seviye/güç kapıları: KM3130_GATES[missionIndex] (0 tabanlı) → mission_id = index+1.
const g0 = src.indexOf('KM3130_GATES={'); if (g0 < 0) throw Error('KM3130_GATES bulunamadı');
const [b0, b1] = balanced(g0, '{', '}'); const gates = ev(src.slice(b0, b1));
for (const m of src.matchAll(/KM3130_GATES\[(\d+)\]=(\{lv:\d+,power:\d+\})/g)) gates[m[1]] = ev(m[2]);
if (!Array.isArray(story) || !story.length) throw Error('boş görev tablosu');
const rows = story.map((m, k) => {
  for (const f of ['xp', 'coin']) if (!Number.isSafeInteger(m[f]) || m[f] < 0) throw Error(`görev ${k + 1}: geçersiz ${f}`);
  return { mission_id: k + 1, prev_mission: k ? k : null, req_level: gates[k]?.lv || 1, req_power: gates[k]?.power || 0,
    xp: m.xp, gold: m.coin, material: Number.isSafeInteger(m.material) ? m.material : 0, kind: m.kind, title: m.title };
});
if (flag === '--json') { process.stdout.write(JSON.stringify({ source_sha256: sha, content_version: ver, count: rows.length, rows }, null, 1) + '\n'); process.exit(0); }
const esc = (s) => String(s).replace(/'/g, "''");
let out = `-- ÜRETİLDİ: online/tools/export-missions.js. Kaynak index.html SHA-256 ${sha}. ${rows.length} görev.\n`;
out += `-- Yalnız sunucu yetkili alanlar (xp, altın, önceki görev, seviye). Metinler istemcide kalır.\n`;
out += `-- material (ruh tozu) şemada henüz yok (N02 açık madde). Görev → material: ${rows.map((r) => r.mission_id + ':' + r.material).join(' ')}\n`;
out += `-- Güç kapısı (power) şemada henüz yok: ${rows.filter((r) => r.req_power).map((r) => r.mission_id + ':' + r.req_power).join(' ') || '-'}\nbegin;\n`;
out += `insert into public.km_content_version(id) values ('${esc(ver)}') on conflict (id) do nothing;\n`;
out += `insert into public.km_content_mission(content_version, mission_id, prev_mission, req_level, xp, gold, item_code) values\n`;
out += rows.map((r) => `  ('${esc(ver)}', ${r.mission_id}, ${r.prev_mission ?? 'null'}, ${r.req_level}, ${r.xp}, ${r.gold}, null)`).join(',\n');
out += `\non conflict (content_version, mission_id) do nothing;\ncommit;\n`;
process.stdout.write(out);
