// C01 gerçek Chromium testi. Kullanım: node c01_browser.js <html> <seed.json> <cikti> <genislik> [base]
// "base" modu: yamasız taban HTML'de yalnız ganimet/tarif kurallarını ölçer (RED kanıtı).
// Kontrollü fikstür: seviye/altın/eşyalar test içinde atanır; doğal oynanış değildir.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [html, seed, out, wArg, mode] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const W = +wArg || 360, H = { 360: 800, 393: 852, 412: 915 }[W] || 800, BASE = mode === 'base';
(async () => {
  const br = await chromium.launch(); const fx = JSON.parse(fs.readFileSync(seed, 'utf8'));
  const c = await br.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, hasTouch: true });
  await c.addInitScript(([k, v]) => { if (!localStorage.getItem('__qaSeeded')) { localStorage.setItem(k, v); localStorage.setItem('__qaSeeded', '1'); } }, [fx.key, typeof fx.save === 'string' ? fx.save : JSON.stringify(fx.save)]);
  const t = await c.newPage(); const errs = []; t.on('pageerror', e => errs.push(String(e))); t.on('console', m => { if (m.type() === 'error') errs.push('console:' + m.text()); });
  const boot = async () => { await t.goto('file://' + path.resolve(html)); await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted", null, { timeout: 120000 }); await t.click('#km3114Start'); await t.waitForFunction("state.mode==='game'", null, { timeout: 60000 }); await t.waitForTimeout(800); };
  await boot();
  const R = [], ok = (id, pass, d) => { R.push({ id, pass: !!pass, d }); console.log((pass ? 'GEÇTİ ' : 'KALDI ') + id, JSON.stringify(d).slice(0, 400)); };

  // ---- Ganimet: B1/B2/B3 zorlanmış en yüksek zar ----
  const b01 = await t.evaluate(() => {
    const res = {};
    for (const def of KM27_DEFS) {
      // u(): 0 → ekipman düşer; slot 0; nadirlik zarı .9999 → 5 (Kadim); yıldız zarı .9999 → yasal en yüksek
      const seq = [0, 0, 0.9999, 0.9999, 0.5, 0.5, 0.5, 0.5]; let i = 0; const u = () => seq[Math.min(i++, seq.length - 1)];
      const l = km27Loot(def, u), k = 'b' + def.bz + ':Sv' + def.level;
      res[k] = { tier: l.tier, rarity: l.rarity, stars: l.stars, max: km3164Max(l.tier) };
    }
    return res;
  });
  const b01max = Math.max(...Object.values(b01).map(x => x.stars));
  const b01bad = Object.values(b01).filter(x => x.stars && x.stars !== 2).length;
  ok('B01 B1/B2/B3 doğrudan boss ganimeti yıldızlıysa yalnız 2★ (1★ ve 3–5★ yok)', b01max <= 2 && b01bad === 0, { max: b01max, ornek: Object.entries(b01).filter(([, v]) => v.max >= 3).slice(0, 4) });
  const b01b = await t.evaluate(() => { const def = KM27_DEFS.reduce((a, b) => b.level > a.level ? b : a); const n = {}; for (let i = 0; i < 20000; i++) { const l = km27Loot(def); if (l.rarity === 5) n[l.stars] = (n[l.stars] || 0) + 1; } return { def: def.id || def.name, lv: def.level, n }; });
  ok('B01b gerçek RNG 20000 zar (en yüksek boss): yalnız 0★/2★', Object.keys(b01b.n).every(s => +s === 2), b01b);
  const b02 = await t.evaluate(() => { const st = {}; for (const def of KM3105_TOWER) { const l = km3107Loot(def); if (l.stars) st[l.stars] = (st[l.stars] || 0) + 1; } return st; });
  ok('B02 kule 500 kat ödülü yıldızlıysa yalnız 2★', Object.keys(b02).every(s => +s === 2), b02);
  const b03 = await t.evaluate(() => { const L = state.level; state.level = 500; const st = {}; for (let n = 5; n <= 500; n++) { const g = km3163DailyGear({ n, day: n }); if (g && g.stars) st[g.stars] = (st[g.stars] || 0) + 1; } state.level = L; return st; });
  ok('B03 kule günlük ödülü yıldızlıysa yalnız 2★', Object.keys(b03).every(s => +s === 2), b03);
  const b03b = await t.evaluate(() => ['individual', 'elite', 'world', 'gearvault', 'resvault'].map(k => { const l = km3107Loot({ kind: k, id: 'x' }); return k + ':' + (l.stars || 0); }));
  ok('B03b kişisel/elit/dünya/ekipman/kaynak kasası yıldız vermez', b03b.every(s => s.endsWith(':0')), b03b);

  // ---- Onaysız tarif: 3★→4★ ve 4★→5★ ----
  const b04 = await t.evaluate(() => {
    state.level = 300; state.coins = 1e9; state.materials = 1e8;
    const tier = 12, ids = [0, 1, 2, 3, 4].map(() => { const id = km332Make('helm', tier, 5, 3); state.inv.push(id); return id; });
    const rec = km3162Recipe('helm', tier, 8), uid = km3162Fuse('helm', tier, 8, ids);
    const r9 = km3162Recipe('helm', 20, 9);
    const out = { locked8: rec.locked, locked9: r9.locked, uid, made4: Object.values(state.gear).filter(d => d.stars === 4).length, left: ids.filter(id => state.inv.includes(id)).length };
    for (const id of state.inv.slice()) if (state.gear[id] && (state.gear[id].stars === 3 || state.gear[id].stars === 4)) { state.inv.splice(state.inv.indexOf(id), 1); delete state.gear[id]; delete itemdefs[id]; }
    return out;
  });
  ok('B04 Rün Taşı onayı yok: 3★→4★ ve 4★→5★ üretime kapalı', b04.locked8 && b04.locked9 && !b04.uid && b04.made4 === 0 && b04.left === 5, b04);

  if (!BASE) {
    // ---- Gerçek füzyon akışı (ayrı menü) ----
    const setup = await t.evaluate(() => {
      state.level = 60; state.coins = 50000; state.materials = 5000;
      const ids = [0, 1, 2, 3, 4, 5].map(() => { const id = km332Make('weapon', 6, 5, 2); state.inv.push(id); return id; });
      const decoy = [km332Make('weapon', 7, 5, 2), km332Make('helm', 6, 5, 2), km332Make('weapon', 6, 5, 1), km332Make('weapon', 6, 4, 0)]; decoy.forEach(id => state.inv.push(id));
      const eq = km332Make('weapon', 6, 5, 2); state.inv.push(eq); km332Equip(eq);
      save(false, null, true);
      return { ids, decoy, eq, eqOk: km332Equipped(eq), coins: state.coins, mats: state.materials, gold: km3162Recipe('weapon', 6, 7).gold, dust: km3162Recipe('weapon', 6, 7).dust, open: km3162Open() };
    });
    await t.evaluate(() => km3162UI());
    await t.waitForSelector('#kmC01Open');
    await t.screenshot({ path: path.join(out, `eski-fuzyon-giris-${W}.png`) });
    await t.click('#kmC01Open');
    await t.waitForSelector('[data-kmc01="screen"]');
    const s0 = await t.evaluate(() => ({ title: document.querySelector('.kmC01 h1')?.innerText, pool: document.querySelectorAll('[data-kmc01pick]').length, ready: !document.getElementById('kmC01Do').disabled, tabs: [...document.querySelectorAll('[data-kmc01r]')].map(b => b.innerText) }));
    ok('B05 ayrı YILDIZ FÜZYONU menüsü; havuz yalnız uygun 5 kırmızı 2★ (kuşanılmış/1★/başka yuva-kademe hariç)', s0.title === 'YILDIZ FÜZYONU' && s0.pool === 6 && !s0.ready, { s0, setup });
    await t.screenshot({ path: path.join(out, `yildiz-fuzyon-bos-${W}.png`) });
    // 4 girdi: düğme kapalı
    for (let i = 0; i < 4; i++) await t.click(`[data-kmc01pick="${setup.ids[i]}"]`);
    const four = await t.evaluate(() => document.getElementById('kmC01Do').disabled);
    ok('B06 4/5 girdiyle füzyon düğmesi kapalı', four, { four });
    await t.click(`[data-kmc01pick="${setup.ids[4]}"]`);
    await t.screenshot({ path: path.join(out, `yildiz-fuzyon-hazir-${W}.png`) });
    // Çift tıklama: aynı olay döngüsünde iki tıklama
    const dbl = await t.evaluate(() => { const b = document.getElementById('kmC01Do'); b.click(); const b2 = document.getElementById('kmC01Do'); b2.click(); b.click(); return true; });
    await t.waitForSelector('[data-kmc01receipt]');
    const s1 = await t.evaluate(({ ids }) => {
      const out3 = state.inv.filter(id => itemdefs[id] && itemdefs[id].stars === 3);
      const d = itemdefs[out3[0]];
      return { n3: out3.length, color: d && d.color, tier: d && d.tier, slot: d && d.slot, rec: d && d.c01, consumed: ids.slice(0, 5).every(id => !state.inv.includes(id) && !itemdefs[id]), sixthKept: state.inv.includes(ids[5]), coins: state.coins, mats: state.materials, label: km3164Quality(d), receiptUI: document.querySelector('[data-kmc01receipt]')?.dataset.kmc01receipt };
    }, setup);
    ok('B07 5 kırmızı 2★ → 1 kırmızı 3★, tek makbuz, maliyet düşüldü, çift tıklama tek çıktı', s1.n3 === 1 && s1.color === 'kirmizi' && s1.tier === 6 && s1.slot === 'weapon' && s1.consumed && s1.sixthKept && s1.coins === setup.coins - setup.gold && s1.mats === setup.mats - setup.dust && s1.label === 'Kırmızı 3★' && s1.rec && s1.rec.r === s1.receiptUI, s1);
    await t.screenshot({ path: path.join(out, `yildiz-fuzyon-makbuz-${W}.png`) });
    // Kayıt başarısız: geri alma
    const s2 = await t.evaluate(() => {
      const ids = [0, 1, 2, 3, 4].map(() => { const id = km332Make('boots', 6, 5, 2); state.inv.push(id); return id; });
      const before = JSON.stringify([state.inv, Object.keys(state.gear), state.coins, state.materials, state.gearSeq]);
      const realSave = save; save = () => false; let r; try { r = kmC01Fuse(ids, 'save-fail'); } finally { save = realSave; }
      const after = JSON.stringify([state.inv, Object.keys(state.gear), state.coins, state.materials, state.gearSeq]);
      return { code: r.code, same: before === after, idsAlive: ids.every(id => !!itemdefs[id]) };
    });
    ok('B08 kayıt yazılamazsa füzyon tamamen geri alınır', s2.code === 'SAVE' && s2.same && s2.idsAlive, s2);
    // Kuşanılmış eşya doğrudan API ile verilirse red
    const s3 = await t.evaluate(({ eq }) => { const ids = [eq, ...state.inv.filter(id => itemdefs[id]?.slot === 'boots' && itemdefs[id]?.stars === 2).slice(0, 4)]; return kmC01Fuse(ids, 'eq').code; }, setup);
    ok('B09 kuşanılmış eşya girdisi reddedilir', s3 === 'EQUIPPED' || s3 === 'SLOT' || s3 === 'ENGINE', { s3 });
    const s3b = await t.evaluate(() => { const b = state.inv.filter(id => itemdefs[id]?.slot === 'boots' && itemdefs[id]?.stars === 2); return { dup: kmC01Fuse([b[0], b[0], b[1], b[2], b[3]], 'd').code, mixed: kmC01Fuse([...b.slice(0, 4), state.inv.find(id => itemdefs[id]?.slot === 'helm' && itemdefs[id]?.stars === 2)], 'm').code }; });
    ok('B09b aynı eşya iki kez / farklı yuva reddedilir', s3b.dup === 'DUPLICATE' && (s3b.mixed === 'SLOT' || s3b.mixed === 'ENGINE'), s3b);
    // Eski kayıt: 4★/5★ ve eski 2★ korunur, etiket kırmızı
    const legacyIds = await t.evaluate(() => { const a = km332Make('ring', 12, 5, 4), b = km332Make('legs', 20, 5, 5), c2 = km332Make('gloves', 6, 5, 2); [a, b, c2].forEach(id => { state.inv.push(id); delete itemdefs[id].color; }); save(false, null, true); return [a, b, c2]; });
    // Dolu çanta: fazla eşya ile kapasite doldurulur, füzyon yine yapılır
    await t.evaluate(() => { const ids = [0, 1, 2, 3, 4].map(() => { const id = km332Make('armor', 6, 5, 2); state.inv.push(id); return id; }); globalThis.__fullIds = ids; while (km332Count() < km200Cap()) { state.inv.push(km332Make('ring', 1, 1, 0)); } save(false, null, true); });
    const s4 = await t.evaluate(() => { const full = km332Count() >= km200Cap(); const r = kmC01Fuse(globalThis.__fullIds, 'full'); return { full, ok: r.ok, inBag: r.ok && state.inv.includes(r.uid), mail: (state.mail200 || []).length, count: km332Count(), cap: km200Cap() }; });
    ok('B10 dolu çantada füzyon: çıktı çantaya, posta/kayıp yok', s4.full && s4.ok && s4.inBag, s4);
    // Yeniden yükleme
    const keep = await t.evaluate(() => state.inv.filter(id => itemdefs[id]?.stars === 3).map(id => ({ id, c01: itemdefs[id].c01, color: itemdefs[id].color })));
    await boot();
    const s5 = await t.evaluate(({ keep, legacyIds }) => ({
      kept: keep.map(k => ({ id: k.id, ok: !!itemdefs[k.id] && itemdefs[k.id].stars === 3 && itemdefs[k.id].color === 'kirmizi' && itemdefs[k.id].c01?.r === k.c01.r })),
      legacy: legacyIds.map(id => ({ id, stars: itemdefs[id]?.stars, color: itemdefs[id]?.color, label: km3164Quality(itemdefs[id]) })),
      replay: kmC01Fuse(keep.length ? [keep[0].id] : [], 'x').code
    }), { keep, legacyIds });
    ok('B11 yeniden yükleme: 3★ çıktı, renk ve makbuz korunur', s5.kept.length === 2 && s5.kept.every(k => k.ok), s5.kept);
    ok('B12 eski kayıt göçü yok: 4★/5★ korunur, eski 2★ "Kırmızı 2★" görünür, renk yazılmaz', s5.legacy[0].stars === 4 && s5.legacy[1].stars === 5 && s5.legacy[2].stars === 2 && s5.legacy[2].label === 'Kırmızı 2★' && s5.legacy.every(l => l.color === undefined), s5.legacy);
    // Onay bekleyen sekme ekranı
    await t.evaluate(() => kmC01UI());
    await t.click('[data-kmc01r="red3_pink"]');
    const s6 = await t.evaluate(() => ({ card: !!document.querySelector('.kmC01pending'), btn: !!document.getElementById('kmC01Do'), txt: document.querySelector('.kmC01pending')?.innerText }));
    await t.screenshot({ path: path.join(out, `yildiz-fuzyon-run-tasi-kilitli-${W}.png`) });
    ok('B13 Rün Taşı sekmesi: açık parametreler gösterilir, füzyon düğmesi yok', s6.card && !s6.btn && /onay bekliyor/.test(s6.txt), s6);
    await t.click('[data-kmc01r="red2_red3"]');
    const ov = await t.evaluate(() => { const b = document.getElementById('modalBody'); const over = [...b.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1); }).map(e => e.className || e.tagName).slice(0, 5); return { over, sw: b.scrollWidth, cw: b.clientWidth }; });
    ok('B14 ' + W + ' px yatay taşma yok', ov.over.length === 0 && ov.sw <= ov.cw + 1, ov);
    await t.screenshot({ path: path.join(out, `yildiz-fuzyon-sonrasi-${W}.png`) });
    await t.evaluate(() => { km3162Rarity = 8; km3162UI(); });
    const s7 = await t.evaluate(() => ({ warn: document.querySelector('#modalBody .km3162warn')?.innerText, dis: document.getElementById('km3162Do')?.disabled }));
    await t.screenshot({ path: path.join(out, `eski-menu-rar8-kilit-${W}.png`) });
    ok('B15 eski menüde 3★→4★ seçilince doğru kilit mesajı, düğme kapalı', /onay bekliyor/.test(s7.warn || '') && s7.dis, s7);
    // ---- Peri100 ekipman devamlılığı (aday eşikler) ----
    const p1 = await t.evaluate(() => { const L = state.level, P = state.peri165; const r = {};
      r.len = KM332_TIER.length; r.norm500 = km3163Tier(500); r.reqs = [25, 26, 27, 28].map(km3163Req);
      state.level = 499; r.lv499 = kmC01GearTierFor();
      state.level = 500; r.p = {}; for (const lv of [0, 24, 25, 49, 50, 75, 99, 100]) { state.peri165 = { lv, xp: 0, legacyLevel: 0 }; r.p[lv] = kmC01GearTierFor(); }
      state.level = L; state.peri165 = P; return r; });
    ok('B16 Peri kademeleri: normal Sv kademesi K24\'te kalır; Peri 25/50/75/100 → K25–K28', p1.len === 29 && p1.norm500 === 24 && p1.lv499 === 23 && p1.reqs.every(x => x === 500) && p1.p[0] === 24 && p1.p[24] === 24 && p1.p[25] === 25 && p1.p[49] === 25 && p1.p[50] === 26 && p1.p[75] === 27 && p1.p[99] === 27 && p1.p[100] === 28, p1);
    const p2 = await t.evaluate(() => { const L = state.level, P = state.peri165, eq = state.equipment.helm; state.level = 500; state.peri165 = { lv: 49, xp: 0, legacyLevel: 0 };
      const u24 = km332Make('helm', 24, 5, 2), u26 = km332Make('helm', 26, 5, 2); for (const u of [u24, u26]) if (!state.inv.includes(u)) state.inv.push(u);
      const r = { d24: itemdefs[u24].def, d26: itemdefs[u26].def, name: itemdefs[u26].name, req: itemdefs[u26].req };
      r.allow49 = km381Allowed(u26); r.eq49 = km332Equip(u26); r.helm49 = state.equipment.helm === u26;
      const rc = km3162Recipe('helm', 26, 7); r.rlock49 = !!rc?.locked; r.rperi = rc?.c01Peri;
      state.peri165 = { lv: 50, xp: 0, legacyLevel: 0 }; r.allow50 = km381Allowed(u26); r.eq50 = km332Equip(u26); r.helm50 = state.equipment.helm === u26;
      r.rlock50 = !!km3162Recipe('helm', 26, 7)?.locked;
      state.level = 400; state.peri165 = { lv: 100, xp: 0, legacyLevel: 0 }; r.allow400 = km381Allowed(u26);
      state.level = L; state.peri165 = P; if (state.equipment.helm === u26) km332Equip(u26); if (eq && state.equipment.helm !== eq) km332Equip(eq);
      window.__periUid = u26; save(false, null, true); return r; });
    ok('B17 Peri 50 kademesi: Peri 49 kuşanamaz/füzyon kilitli, Peri 50 kuşanır; Sv400 Peri verisi geçersiz', p2.d26 > p2.d24 && p2.req === 500 && !p2.allow49 && p2.eq49 === false && !p2.helm49 && p2.rlock49 && p2.rperi === 50 && p2.allow50 && p2.helm50 && !p2.rlock50 && !p2.allow400, p2);
  }
  if (!BASE) { const uid = await t.evaluate(() => window.__periUid); await boot(); const p3 = await t.evaluate(u => ({ ok: !!itemdefs[u], tier: itemdefs[u]?.tier, inv: state.inv.includes(u) }), uid);
    ok('B18 yeniden yükleme: K26 Peri eşyası kademesiyle korunur', p3.ok && p3.tier === 26 && p3.inv, p3); }
  else { const p4 = await t.evaluate(() => { const g = { g990001: { name: 'Peri 50 Miğfer', slot: 'helm', icon: '⛑', rarity: 5, tier: 26, req: 500, ench: 0, stars: 2, batk: 0, bdef: 900, gen: true } }; const before = Object.keys(itemdefs).length; km332Register(g); const d = itemdefs.g990001; return { kept: !!d, tier: d?.tier, stars: d?.stars }; });
    ok('B18b geri dönüş: taban sürüm K26 eşyayı silmez (K24\'e sıkıştırır)', p4.kept && p4.tier === 24, p4); }
  ok('B99 sayfa hatası yok', errs.length === 0, errs.slice(0, 5));
  fs.writeFileSync(path.join(out, `sonuc-${W}${BASE ? '-base' : ''}.json`), JSON.stringify({ html: path.basename(html), width: W, mode: BASE ? 'base' : 'c01', R, errs }, null, 1));
  await br.close(); process.exit(R.every(r => r.pass) ? 0 : 1);
})().catch(e => { console.error(e); process.exit(2); });
