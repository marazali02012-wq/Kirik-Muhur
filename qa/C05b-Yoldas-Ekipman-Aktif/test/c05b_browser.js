// C05b gerçek Chromium testi. Kullanım: node c05b_browser.js <html> <seed.json> <cikti> <genislik> [base]
// "base" modu: C05 tabanında (C05b yamasız) aynı beklentileri ölçer → RED kanıtı.
// Etkiler oyunun gerçek yollarından ölçülür: baseStats() (km337CompStats), km334PetDmg, tick() pet saldırısı + km335PetExtra,
// deal() (km215Damage), km3107Grant (boss ödülü), kmC04Buy (VIP kotası), save() katı kayıt. Seviye/VIP/eşya durumları
// fikstürdür ve öyle işaretlidir (VIP çevrim dışı yerelde her zaman 0; test km27Vip'i fikstür olarak değiştirir).
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [html, seed, out, wArg, mode] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const W = +wArg || 360, H = { 320: 568, 360: 800, 393: 852, 412: 915 }[W] || 800, BASE = mode === 'base';
(async () => {
  const br = await chromium.launch(); const fx = JSON.parse(fs.readFileSync(seed, 'utf8'));
  const c = await br.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, hasTouch: true });
  await c.addInitScript(([k, v]) => { if (!localStorage.getItem('__qaSeeded')) { localStorage.setItem(k, v); localStorage.setItem('__qaSeeded', '1'); } }, [fx.key, typeof fx.save === 'string' ? fx.save : JSON.stringify(fx.save)]);
  const t = await c.newPage(); const errs = []; t.on('pageerror', e => errs.push(String(e))); t.on('console', m => { if (m.type() === 'error') errs.push('console:' + m.text()); });
  const boot = async () => { await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted", null, { timeout: 120000 }); await t.click('#km3114Start'); await t.waitForFunction("state.mode==='game'", null, { timeout: 60000 }); await t.waitForTimeout(800); };
  await t.goto('file://' + path.resolve(html)); await boot();
  const R = [], ok = (id, pass, d) => { R.push({ id, pass: !!pass, d }); console.log((pass ? 'GEÇTİ ' : 'KALDI ') + id, String(JSON.stringify(d)).slice(0, 460)); };
  const ev = async (fn, arg) => { try { return await t.evaluate(fn, arg); } catch (e) { return { err: String(e).slice(0, 240) }; } };
  ok('J01 C05b modülü yüklü; açılışta hata yok; kayda yalnız cmp505 alanı eklenir', await ev("!!window.kmC05b&&!!document.getElementById('km-c05b')&&(()=>{state.cmp505=kmC05b.san(null);const k=Object.keys(JSON.parse(save(false,null,true)));return k.includes('cmp505')&&!k.some(x=>/c05b|pet505|mount505/i.test(x));})()") === true && errs.length === 0, { errs: errs.slice(0, 3) });
  // fikstür: ileri seviye kahraman, pet ve binek açık, Sv 50 yoldaşlar
  await ev(() => { state.level = 300; state.petOpen = true; state.pet = true; state.mountOpen = true; state.mount = true; state.petLv = 50; state.mountLv = 50; state.coins = 5e7; state.materials = 1e6; state.cmp505 = null; baseStats(); save(false, null, true); });
  const fixInv = (items, extra = {}) => ev(([items, extra]) => { state.cmp505 = kmC05b.san({ seq: 100, inv: items, ess: 500, cry: 300, ...extra }); save(false, null, true); baseStats(); return kmC05b.x(); }, [items, extra]);

  // ---- J02 RED TEAM: süzgeç ----
  const j2 = await ev(() => { const bad = { seq: -4, inv: [{ u: 1, s: 'horn', r: 9, st: 7, lv: 99 }, { u: 1, s: 'fang', r: 1 }, { u: 2, s: 'sword', r: 1 }, { u: 3, s: 'eye', r: 2, st: 1, lv: 3, hack: 1 }, null, 'x', ...Array.from({ length: 60 }, (_, i) => ({ u: 10 + i, s: 'claw', r: 0 }))],
      eq: { horn: 3, eye: 3, fang: 999 }, mt: { saddle: 99, shoe: -1, rocket: 5 }, ess: 1e12, cry: 'x', buy: { day: 5, wk: 1, d: { box: 500 }, w: { cry: 3 } }, evil: 1 };
    const x = kmC05b.san(bad); return { n: x.inv.length, first: x.inv[0], u3: x.inv.find(i => i.u === 3), eq: x.eq, mt: x.mt, ess: x.ess, cry: x.cry, buy: x.buy, keys: Object.keys(x).sort().join(','), seq: x.seq, arr: kmC05b.san([1, 2]).inv.length, str: kmC05b.san('x').inv.length }; });
  ok('J02 RED TEAM süzgeç: tekrar eden kimlik/bilinmeyen yuva/çöp atılır, değerler sınırlanır, takılı kimlik yanlış yuvaya bağlanamaz, çanta en çok 40, bilinmeyen alan yok',
    j2?.n === 40 && j2.first?.r === 0 && j2.first?.st === 0 && j2.first?.lv === 0 && j2.u3 && !('hack' in j2.u3) && JSON.stringify(j2.eq) === '{"eye":3}' && j2.mt.saddle === 0 && j2.mt.shoe === 0 && !('rocket' in j2.mt) && j2.ess === 0 && j2.cry === 0 && j2.buy.d.box === 0 && j2.keys === 'buy,cry,eq,ess,inv,last,mt,seq,v' && j2.seq === 47 && j2.arr === 0 && j2.str === 0, j2);

  // ---- J03 pet ekipmanı: gerçek baseStats ve km334PetDmg ----
  await fixInv([{ u: 1, s: 'horn', r: 3, st: 3, lv: 10 }, { u: 2, s: 'fang', r: 2, st: 1, lv: 4 }, { u: 3, s: 'eye', r: 3, st: 2, lv: 6 }, { u: 4, s: 'armor', r: 1, st: 0, lv: 2 }]);
  const j3 = await ev(() => { const c = classes[state.classId], p = state.player; baseStats(); const a0 = { a: p.attack, h: p.maxHp, d: p.def, pd: km334PetDmg() };
    const rs = [1, 2, 3, 4].map(u => kmC05b.equip(u)); const a1 = { a: p.attack, h: p.maxHp, d: p.def, pd: km334PetDmg() }; const s = kmC05b.sum();
    const lb = { atk: c.attack + (state.level - 1) * 3, hp: c.hp + (state.level - 1) * 19 }; const v = u => kmC05b.val(kmC05b.x().inv.find(i => i.u === u));
    state.petLv = 25; baseStats(); const lock = { s: kmC05b.sum(), a: p.attack, h: p.maxHp }; state.petLv = 50; baseStats();
    return { rs: rs.map(r => r.ok), a0, a1, s, exp: { pd: Math.round(kmC05.base.petDmg() * kmC05.KMC05.pet.filter(x => x.st <= 5 && x.dmg).reduce((m, x) => m * (1 + x.dmg), 1)), pdmg: Math.round((v(1) + v(2)) * 1e4) / 1e4, atk: Math.round(lb.atk * v(3)), hp: Math.round(lb.hp * v(4)) }, lock, v1: v(1) }; });
  ok('J03 pet ekipmanı: Boynuz+Diş tilki hasarını, Göz saldırıyı, Zırh canı gerçek baseStats/km334PetDmg ile artırır; Mor 3★ +10 = %2,5·1,5·1,45; Zırh yuvası tilki Sv30 altında kilitli',
    j3?.rs?.every(Boolean) && Math.abs(j3.v1 - .025 * 1.5 * 1.45) < 1e-9 && j3.s.pdmg === j3.exp.pdmg && j3.a1.pd === Math.round(j3.a0.pd * (1 + j3.s.pdmg)) && j3.a1.a - j3.a0.a === j3.exp.atk && j3.a1.h - j3.a0.h === j3.exp.hp && j3.a1.d === j3.a0.d && j3.lock.s.hp === 0 && j3.lock.h === j3.a0.h, j3);

  // ---- J04 geliştirme ----
  const j4 = await ev(() => { const g0 = state.coins, e0 = kmC05b.x().ess, it = kmC05b.x().inv.find(i => i.u === 2), c = kmC05b.enhCost(it); const r = kmC05b.enhance(2); const it2 = kmC05b.x().inv.find(i => i.u === 2);
    const mx = kmC05b.enhance(1); const st = state.cmp505; state.cmp505 = { ...kmC05b.x(), ess: 0 }; const noE = kmC05b.enhance(2); state.cmp505 = st; return { r, c, dg: g0 - state.coins, de: e0 - kmC05b.x().ess, lv: it2.lv, mx: mx.why, noE: noE.why, unit: kmC03Unit(kmC03Sv(state)) }; });
  ok('J04 geliştirme: +4→+5 altın (1+sv)·birim ve 1+⌊sv/4⌋ öz düşer; +10 reddedilir; öz yoksa reddedilir', j4?.r?.ok && j4.c.gold === 5 * j4.unit && j4.c.ess === 2 && j4.dg === j4.c.gold && j4.de === 2 && j4.lv === 5 && j4.mx === 'max' && j4.noE === 'ess', j4);

  // ---- J05 füzyon ----
  await fixInv([{ u: 1, s: 'claw', r: 1, st: 0, lv: 3 }, { u: 2, s: 'claw', r: 1, st: 0, lv: 7 }, { u: 3, s: 'claw', r: 1, st: 0, lv: 1 }, { u: 4, s: 'claw', r: 1, st: 1, lv: 0 },
    { u: 5, s: 'fang', r: 2, st: 3, lv: 2 }, { u: 6, s: 'fang', r: 2, st: 3, lv: 5 }, { u: 7, s: 'fang', r: 2, st: 3, lv: 0 }, { u: 8, s: 'horn', r: 0, st: 0, lv: 0 }, { u: 9, s: 'horn', r: 0, st: 0, lv: 0 }, { u: 10, s: 'horn', r: 0, st: 0, lv: 0 }], { eq: { horn: 10 } });
  const j5 = await ev(() => { const a = kmC05b.fuse(1), x1 = kmC05b.x(); const b = kmC05b.fuse(5), x2 = kmC05b.x(); const need = kmC05b.fuse(4); const eqd = kmC05b.fuse(8);
    return { a, it1: x1.inv.find(i => i.u === 1), n1: x1.inv.length, gone: [2, 3].every(u => !x1.inv.some(i => i.u === u)), b, it5: x2.inv.find(i => i.u === 5), n2: x2.inv.length, need: need.why, eqd: eqd.why, eq: x2.eq.horn }; });
  ok('J05 füzyon: üç Yeşil 0★ Pençe → 1★ (en yüksek +7 korunur, ikisi tükenir); üç Mavi 3★ Diş → Mor 0★; eksik üçlü reddedilir; takılı eşya tüketilmez',
    j5?.a?.ok && j5.it1?.st === 1 && j5.it1.lv === 7 && j5.n1 === 8 && j5.gone && j5.b?.ok && j5.it5?.r === 3 && j5.it5.st === 0 && j5.it5.lv === 5 && j5.n2 === 6 && j5.need === 'need' && j5.eqd === 'need' && j5.eq === 10, j5);

  // ---- J06 ayrıştırma ----
  const j6 = await ev(() => { const e0 = kmC05b.x().ess, it = kmC05b.x().inv.find(i => i.u === 5), v = kmC05b.disVal(it); const r = kmC05b.dismantle(5); const q = kmC05b.dismantle(10); return { r, v, de: kmC05b.x().ess - e0, has: kmC05b.x().inv.some(i => i.u === 5), q: q.why }; });
  ok('J06 ayrıştırma: Mor 0★ +5 → 5·1+2 = 7 Yaban Özü; takılı eşya reddedilir', j6?.r?.ok && j6.v === 7 && j6.de === 7 && !j6.has && j6.q === 'equipped', j6);

  // ---- J07 binek ekipmanı ve Ay Kristali ----
  await fixInv([], { cry: 10 });
  const j7 = await ev(() => { const c = classes[state.classId], p = state.player; state.mountLv = 15; baseStats(); const a0 = { a: p.attack, h: p.maxHp, d: p.def }; const g0 = state.coins;
    const s1 = kmC05b.mUp('saddle'), s2 = kmC05b.mUp('bridle'), lock = kmC05b.mUp('shoe'); const x = kmC05b.x(); baseStats(); const a1 = { a: p.attack, h: p.maxHp, d: p.def };
    const lb = { hp: c.hp + (state.level - 1) * 19, def: c.def + (state.level - 1) }; state.cmp505 = { ...x, mt: { ...x.mt, saddle: 5 }, cry: 1 }; const noC = kmC05b.mUp('saddle'); state.cmp505 = x; state.mountLv = 50; baseStats();
    return { s1: s1.ok, s2: s2.ok, lock: lock.why, mt: x.mt, cry: x.cry, dg: g0 - state.coins, unit: kmC03Unit(kmC03Sv(state)), dh: a1.h - a0.h, dd: a1.d - a0.d, da: a1.a - a0.a, eh: Math.round(lb.hp * .002), ed: Math.round(lb.def * .003), noC: noC.why, cost5: kmC05b.mCost(5) }; });
  ok('J07 binek: Eyer/Dizgin +1 (1 kristal + 1 birim altın), Nal Geyik Sv20 altında kilitli; can %0,2 ve savunma %0,3 baseStats ile; Sv5→6 2 kristal ister',
    j7?.s1 && j7.s2 && j7.lock === 'locked' && j7.mt.saddle === 1 && j7.mt.bridle === 1 && j7.cry === 8 && j7.dg === 2 * j7.unit && j7.dh === j7.eh && j7.dd === j7.ed && j7.da === 0 && j7.noC === 'cry' && j7.cost5.cry === 2, j7);

  // ---- J08 dükkân kotası (gerçek kmC05bBuy, deterministik zar) ----
  const j8 = await ev(() => { state.cmp505 = kmC05b.san({ seq: 1 }); const seq = [0.1, 0.99, 0.5, 0.2]; let i = 0; const rnd = () => seq[i++ % seq.length];
    const b1 = kmC05b.buy('box', Date.now(), rnd), b2 = kmC05b.buy('box', Date.now(), rnd); const c = []; for (let k = 0; k < 4; k++)c.push(kmC05b.buy('cry').ok); const x = kmC05b.x(); const pr = kmC05b.price(kmC05b.KMC05B.shop[0]);
    return { b1: b1.ok, gear: b1.gear, b2: b2.why, c, cry: x.cry, inv: x.inv.length, pr, unit: kmC03Unit(kmC03Sv(state)) }; });
  ok('J08 dükkân: Yaban Hediye Kutusu günde 1 (2. reddedilir), Ay Kristali günde 3; kutu Sv300 tablosundan nadirlik verir; fiyat 6 birim',
    j8?.b1 && j8.gear?.s === 'horn' && j8.gear.r === 3 && j8.b2 === 'quota' && JSON.stringify(j8.c) === '[true,true,true,false]' && j8.cry === 3 && j8.inv === 1 && j8.pr === 6 * j8.unit, j8);

  // ---- J09 boss zaferi ödülü (gerçek km3107Grant) ----
  const j9 = await ev(() => { state.cmp505 = kmC05b.san({ seq: 3 }); const def = KM27_DEFS[0]; const z = [0.1, 0.4, 0.95, 0.1]; let i = 0; const rnd = () => z[i++ % z.length];
    const r = km3107Grant({ def, snapshot: state, status: 'won', reward: null }, rnd); const x = kmC05b.x();
    const nb = km3107Grant({ def: { id: 'qa-res', kind: 'resvault' }, snapshot: state, status: 'won', reward: null }, () => 0); const x2 = kmC05b.x();
    state.cmp505 = kmC05b.san({ seq: 100, inv: Array.from({ length: 40 }, (_, k) => ({ u: k + 1, s: 'horn', r: 0 })) }); const f = km3107Grant({ def, snapshot: state, status: 'won', reward: null }, () => 0.01); const x3 = kmC05b.x();
    return { r: r?.cmp505, n: x.inv.length, cry: x.cry, nb: nb?.cmp505 || null, n2: x2.inv.length, f: f?.cmp505, n3: x3.inv.length, ess: x3.ess }; });
  ok('J09 boss zaferi: %25 pet eşyası + %40 Ay Kristali snapshot kaydına yazılır; boss olmayan koşu vermez; çanta doluysa eşya Yaban Özü olur',
    j9?.r?.gear && j9.r.cry === 1 && j9.n === 1 && j9.cry === 1 && j9.nb === null && j9.n2 === 1 && j9.f?.ess === 1 && j9.n3 === 40 && j9.ess === 1, j9);

  // ---- J10 aktif beceriler (gerçek tick / km335PetExtra / deal) ----
  const j10 = await ev(() => { state.paused = false; state.petLv = 50; state.mountLv = 50; const p = state.player; const z = Object.keys(KM326_SPAWNS).find(z => enemiesFor(z).filter(e => !e.boss && !KM326_CREATURES[e.type]?.story).length >= 4);
    const mk = () => { state.enemies = enemiesFor(z).filter(e => !e.boss && !KM326_CREATURES[e.type]?.story).slice(0, 4); state.enemies.forEach((e, k) => { e.x = p.x + 40 + k * 20; e.y = p.y; e.hp = e.maxHp = 1e9; e.dead = false; e.boss = false; }); };
    const run = (n) => { for (let k = 0; k < n; k++) { state.paused = false; if (state.mode !== 'game') return false; tick(0.02); } state.paused = false; return true; }; run(900); // bekleme süreleri dolsun (18 sn oyun saati)
    mk(); state.petTimer = 0; const n = km334PetDmg(); tick(0.016); const lost1 = state.enemies.map(e => 1e9 - e.hp);
    state.enemies.forEach(e => e.hp = 1e9); state.petTimer = 0; tick(0.016); const lost2 = state.enemies.map(e => 1e9 - e.hp); const left = kmC05b.actLeft('pet');
    // Geyik Hücumu: binekteyken ilk deal
    state.enemies = []; run(900); km336FightT = 0; state.mount = true; baseStats();
    const e = { id: 'qa-t', type: 'boss', boss: false, x: p.x + 30, y: p.y, hp: 1e9, maxHp: 1e9, def: 40, atk: 1, dead: false }; state.enemies = [e]; const rnd = Math.random; Math.random = () => 0.99; let m;
    try { const rideAtk = p.attack; const h0 = e.hp; const riding = km336Riding(); deal(e, 1); const d1 = h0 - e.hp; const exp1 = km215Damage(rideAtk, 1.5, e.def, 1, p.km215Combat, () => 0.99)?.damage; const h1 = e.hp; deal(e, 1); const d2 = h1 - e.hp; const exp2 = km215Damage(p.attack, 1, e.def, 1, p.km215Combat, () => 0.99)?.damage; m = { riding, d1, exp1, d2, exp2 }; } finally { Math.random = rnd; }
    // Gök Pençesi: kanat Sv20+, boss vuruşu
    const keep = state.look134; state.look134 = { wings: { feather: 25 }, wing: 'feather', costumes: {} }; state.enemies = []; run(1100); km336FightT = 5; baseStats(); const b = { ...e, id: 'qa-b', boss: true, hp: 1e9 }; state.enemies = [b]; Math.random = () => 0.99; let w;
    try { const h0 = b.hp; deal(b, 1); const d1 = h0 - b.hp; const ex1 = km215Damage(p.attack, 1.4, b.def, kmC05.bossMul(), p.km215Combat, () => 0.99)?.damage; const h1 = b.hp; deal(b, 1); const d2 = h1 - b.hp; const ex2 = km215Damage(p.attack, 1, b.def, kmC05.bossMul(), p.km215Combat, () => 0.99)?.damage; w = { d1, ex1, d2, ex2, on: kmC05b.actOn('wing') }; } finally { Math.random = rnd; state.look134 = keep; state.enemies = []; baseStats(); }
    return { n, lost1, lost2, left, spl: Math.max(1, Math.round(n * .6)), half: Math.max(1, Math.round(n * .5)), m, w }; });
  ok('J10 aktif: Tilki Fırtınası ana hedef dışındaki 3 düşmana %60 sıçrar (mevcut Sv3 %50 yan vuruşu ayrıca) ve 12 sn bekler; Geyik Hücumu binekten ilk vuruş ×1,5 (sonraki normal); Gök Pençesi boss vuruşu ×1,4 (sonraki normal)',
    Array.isArray(j10?.lost1) && Array.isArray(j10.lost2) && j10.lost1[0] === j10.n && j10.lost1[1] === j10.spl + j10.half && j10.lost1.slice(2).every(v => v === j10.spl) && j10.lost2?.[0] === j10.n && j10.lost2[1] === j10.half && j10.lost2.slice(2).every(v => v === 0) && j10.left > 11 && j10.m?.riding && j10.m.d1 === j10.m.exp1 && j10.m.d2 === j10.m.exp2 && j10.m.d1 > j10.m.d2 && j10.w?.on && j10.w.d1 === j10.w.ex1 && j10.w.d2 === j10.w.ex2 && j10.w.d1 > j10.w.d2, j10);

  // ---- J11 VIP haftalık Çiftlik Kartı (gerçek kmC04Buy; VIP fikstür) ----
  const j11 = await ev(() => { const keepV = km27Vip; const res = {}; const day0 = km3101Day(Date.now()); let t0 = Date.now(); let k = 1; while (km3131Week(km3101Day(t0 + k * 864e5)) === km3131Week(day0))k++; t0 += k * 864e5 + 3600e3; // sonraki haftanın ilk günü
    try { for (const v of [0, 4, 7, 10]) { km27Vip = () => v; state.xp404 = null; const x0 = kmC04.san(null); x0.last = 0; state.xp404 = x0; let n = 0; const days = []; for (let d = 0; d < 7; d++) { let m = 0; for (let j = 0; j < 4; j++) if (kmC04.buy('farm', t0 + d * 864e5 + v * 1000 + j).ok) { n++; m++; } days.push(m); } res[v] = { n, days }; } }
    finally { km27Vip = keepV; } return { res, cap: [0, 4, 7, 10].map(v => kmC04ShopLeft(kmC04.KMC04.shop.find(s => s.id === 'farm'), kmC04.san(null), 0, 0, v).wCap) }; });
  ok('J11 VIP: haftalık Çiftlik Kartı VIP0 2, VIP4 3, VIP7 4, VIP10 5 (C04 günlük VIP +1 artık gerçekten kullanılır); kota haftayı aşmaz',
    j11?.res?.[0]?.n === 2 && j11.res[4].n === 3 && j11.res[7].n === 4 && j11.res[10].n === 5 && j11.res[10].days[0] === 2 && JSON.stringify(j11.cap) === '[2,3,4,5]', j11);
  await ev(() => { state.xp404 = null; save(false, null, true); });

  // ---- J12 katı kayıt başarısızlığı: işlem tamamen geri alınır ----
  await fixInv([{ u: 1, s: 'horn', r: 2, st: 0, lv: 0 }]);
  const j12 = await ev(() => { const before = { c: state.coins, x: JSON.stringify(state.cmp505) }; const orig = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new Error('qa-quota'); };
    let r; try { r = kmC05b.enhance(1); } finally { Storage.prototype.setItem = orig; } km325SaveBlocked = false; return { r, same: state.coins === before.c && JSON.stringify(state.cmp505) === before.x }; });
  ok('J12 katı kayıt yazılamazsa geliştirme geri alınır (altın, öz, seviye aynen)', j12?.r?.ok === false && j12.r.why === 'save' && j12.same, j12);

  // ---- J13 kalıcılık + kurcalanmış kayıt ----
  const eq13 = await ev(() => { state.petLv = 50; const r = kmC05b.equip(1); return { r, mode: state.mode, blocked: typeof km325SaveBlocked !== 'undefined' ? km325SaveBlocked : null, modal: !document.getElementById('modal')?.classList.contains('hidden'), hp: state.player?.hp }; });
  await t.reload(); await boot();
  const j13 = await ev(() => ({ x: kmC05b.x(), pd: kmC05b.sum().pdmg }));
  ok('J13 yeniden yüklemede çanta, takılı eşya, kristal ve öz korunur', eq13?.r?.ok === true && j13?.x?.eq?.horn === 1 && j13.x.inv.length === 1 && j13.x.cry === 300 && j13.pd > 0, { eq13, j13 });

  // ---- J14 saat geri alma ----
  const j14 = await ev(() => { const x = kmC05b.x(); x.last = Date.now() + 864e5; state.cmp505 = x; const r = kmC05b.buy('cry'); x.last = 0; state.cmp505 = x; return r.why; });
  ok('J14 RED TEAM: son işlem anı gelecekteyse (saat geri alınmış) işlem reddedilir', j14 === 'clock', j14);

  // ---- J15 arayüz ve görsel denetim ----
  const vis = () => ev(() => { const b = document.getElementById('modalBody'), root = document.documentElement, box = b.querySelector('.kmc05b'); const btn = box ? [...box.querySelectorAll('button')] : [];
    const small = btn.filter(x => { const r = x.getBoundingClientRect(); return r.height < 40 || r.width < 40; }).length; const clip = box ? [...box.querySelectorAll('b,small')].filter(x => x.scrollWidth > x.clientWidth + 1).length : -1;
    return { box: !!box, slots: box ? box.querySelectorAll('[data-kmc05bslot],[data-kmc05bm]').length : 0, bag: box ? box.querySelectorAll('[data-kmc05bitem]').length : 0, act: !!box?.querySelector('[data-kmc05bact]'), small, clip, afterC05: !!(b.querySelector('.kmc05') && box && (b.querySelector('.kmc05').compareDocumentPosition(box) & 4)), beforeBack: !!(box && b.querySelector('#km3122Back') && (box.compareDocumentPosition(b.querySelector('#km3122Back')) & 4)), over: root.scrollWidth > root.clientWidth + 1 || b.scrollWidth > b.clientWidth + 1 }; });
  const shot = async (n) => { await ev(() => document.querySelector('.kmc05b')?.scrollIntoView({ block: 'start' })); await t.waitForTimeout(150); if (!BASE) await t.screenshot({ path: path.join(out, `c05b-${n}-${W}.png`) }); };
  await ev(() => { state.level = 300; state.petOpen = true; state.mountOpen = true; state.petLv = 50; state.mountLv = 50; state.cmp505 = kmC05b.san({ seq: 9, ess: 40, cry: 12, inv: [{ u: 1, s: 'horn', r: 3, st: 2, lv: 7 }, { u: 2, s: 'fang', r: 2, st: 0, lv: 0 }, { u: 3, s: 'fang', r: 2, st: 0, lv: 0 }, { u: 4, s: 'fang', r: 2, st: 0, lv: 3 }, { u: 5, s: 'armor', r: 1, st: 1, lv: 2 }], eq: { horn: 1 }, mt: { saddle: 6, bridle: 2 } }); baseStats(); km3129Comp('pet'); });
  await t.waitForTimeout(250); const u1 = await vis(); await shot('pet');
  // gerçek tıklama: çantadaki Diş füzyonu
  let clickFuse = null; if (!BASE) { try { await t.click('#modalBody [data-kmc05bfuse="4"]', { timeout: 3000 }); await t.waitForTimeout(250); clickFuse = await ev(() => kmC05b.x().inv.find(i => i.u === 4)); } catch (e) { clickFuse = { err: String(e).slice(0, 120) }; } }
  await ev(() => km3129Comp('mount')); await t.waitForTimeout(250); const u2 = await vis(); await shot('binek');
  let clickM = null; if (!BASE) { try { await t.click('#modalBody [data-kmc05bmup="bridle"]', { timeout: 3000 }); await t.waitForTimeout(250); clickM = await ev(() => kmC05b.x().mt.bridle); } catch (e) { clickM = { err: String(e).slice(0, 120) }; } }
  await ev(() => { state.look134 = { wings: { feather: 25 }, wing: 'feather', costumes: {} }; baseStats(); km3134Pick.wing = 'feather'; km3134UI('wing'); }); await t.waitForTimeout(250); const u3 = await vis(); await shot('kanat');
  await ev(() => { km27Vip = () => 7; km196Rule('shop').go(); }); await t.waitForTimeout(300);
  const u4 = await ev(() => { const el = document.querySelector('[data-kmc04shop="farm"] small'); return el ? el.textContent : null; }); if (!BASE) { await ev(() => document.querySelector('[data-kmc04shop="farm"]')?.scrollIntoView({ block: 'center' })); await t.waitForTimeout(120); await t.screenshot({ path: path.join(out, `c05b-vip-${W}.png`) }); }
  await ev(() => { km27Vip = () => 0; closeModal(); });
  ok('J15 arayüz: pet 5 yuva + çanta + aktif, binek 4 yuva + aktif, kanat aktif; C05 panelinin altında, Oyuna dön üstünde; taşma/kırpma yok, düğmeler ≥40 px; gerçek tıklamayla füzyon ve geliştirme; VIP7 dükkân satırı hafta /4',
    u1?.box && u1.slots === 5 && u1.bag === 4 && u1.act && u1.afterC05 && u1.beforeBack && !u1.over && u1.small === 0 && u1.clip === 0 && u2?.box && u2.slots === 4 && u2.act && !u2.over && u2.small === 0 && u3?.box && u3.act && !u3.over && clickFuse?.st === 1 && clickM === 3 && /hafta \d\/4/.test(u4 || ''), { u1, u2, u3, clickFuse, clickM, u4 });

  ok('J99 test boyunca sayfa hatası yok', errs.length === 0, { errs: errs.slice(0, 5) });
  fs.writeFileSync(path.join(out, `c05b-sonuc-${W}${BASE ? '-base' : ''}.json`), JSON.stringify(R, null, 1));
  console.log(`SONUÇ ${R.filter(r => r.pass).length}/${R.length} (${W}${BASE ? ' base' : ''})`); await br.close(); process.exit(R.every(r => r.pass) ? 0 : 1);
})();
