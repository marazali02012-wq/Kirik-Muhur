'use strict';
// N16 hazırlığı: oyun HTML'inden görev tablosu dışa aktarımı (tools/export-missions.js).
// Küçük bir fikstür HTML kullanılır: taban dizi + iki push + kapı tablosu + sonradan atanmış kapı,
// dizgi içinde köşeli parantez ve kaçışlı tırnak. Üretilen SQL gerçekten veritabanına uygulanır ve
// km_claim_mission bu içerikle çalıştırılır.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs'), os = require('node:os'), path = require('node:path');
const { execFileSync } = require('node:child_process');
const { pool, idem, owner, rpc, newUser, newChar, rejects } = require('./helpers');

const TOOL = path.join(__dirname, '..', 'tools', 'export-missions.js');
const FIX = `<!doctype html><script>
const KM323_STORY=[
 {kind:'hunt',id:'a',title:'BİR [ilk] GÖREV',zone:'forest',count:3,coin:70,xp:95,material:2},
 {kind:'talk',id:'b',title:'Yaşlı\\'nın ]sözü',zone:'village',count:1,coin:80,xp:100,material:3},
 {kind:'inspect',id:'c',title:'İZ',zone:'village',points:[{x:1,y:2,label:'a]b'}],count:1,coin:90,xp:110}
];
const KM3130_GATES={1:{lv:3,power:0},2:{lv:4,power:120}};
</script><script>KM323_STORY.push(
 {kind:'hunt',id:'d',title:'DÖRT',zone:'x',count:2,coin:100,xp:120,material:4});
KM3130_GATES[3]={lv:5,power:0};
</script><script>KM323_STORY.push({kind:'collect',id:'e',title:'BEŞ',zone:'y',count:1,coin:110,xp:130,material:5})</script>`;

function run(args) { return execFileSync(process.execPath, [TOOL, ...args], { encoding: 'utf8' }); }

test('N16 dışa aktarım: taban + push + kapılar doğru sırayla, dizgi içindeki parantezler bozmaz', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'kmexp-')), f = path.join(dir, 'index.html');
  fs.writeFileSync(f, FIX);
  const j = JSON.parse(run([f, 'fx-test', '--json']));
  assert.equal(j.count, 5);
  assert.deepEqual(j.rows.map((r) => [r.mission_id, r.prev_mission, r.req_level, r.req_power, r.xp, r.gold, r.material]), [
    [1, null, 1, 0, 95, 70, 2], [2, 1, 3, 0, 100, 80, 3], [3, 2, 4, 120, 110, 90, 0], [4, 3, 5, 0, 120, 100, 4], [5, 4, 1, 0, 130, 110, 5]]);
  assert.equal(j.rows[1].title, "Yaşlı'nın ]sözü");
  assert.match(j.source_sha256, /^[0-9a-f]{64}$/);
  // Geçersiz sürüm adı ve bozuk ödül reddedilir.
  assert.throws(() => run([f, "x'; drop table"]), /usage/);
  fs.writeFileSync(f, FIX.replace('xp:95', 'xp:-5'));
  assert.throws(() => run([f, 'fx-bad']), /geçersiz xp/);
});

test('N16 dışa aktarım: üretilen SQL uygulanır, tekrar uygulanabilir; sunucu ödülü ve seviye kapısı tablodan', async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'kmexp-')), f = path.join(dir, 'index.html');
  fs.writeFileSync(f, FIX);
  const sql = run([f, 'fx-test']);
  await owner(sql); await owner(sql);
  const n = await owner("select count(*)::int n, sum(xp)::int xp from public.km_content_mission where content_version='fx-test'");
  assert.deepEqual(n.rows[0], { n: 5, xp: 555 });
  const A = await newUser(); const ca = await newChar(A);
  await owner('update public.km_character set content_version = $1 where id = $2', ['fx-test', ca]);
  const r1 = await rpc(A, 'km_claim_mission', [ca, 1, idem()]);
  assert.equal(r1.xp_added, 95); assert.equal(r1.gold_added, 70);
  // Görev 2 Sv3 ister; Sv1 karakterde (95 XP → Sv2) kilitli.
  await rejects(rpc(A, 'km_claim_mission', [ca, 2, idem()]), /KM_LOCKED: seviye yetersiz \(3\)/);
  await owner('update public.km_character set level = 3 where id = $1', [ca]);
  const r2 = await rpc(A, 'km_claim_mission', [ca, 2, idem()]);
  assert.equal(r2.xp_added, 100);
  await rejects(rpc(A, 'km_claim_mission', [ca, 4, idem()]), /KM_LOCKED/); // önceki görev (3) yok
});

test.after(() => pool.end());
