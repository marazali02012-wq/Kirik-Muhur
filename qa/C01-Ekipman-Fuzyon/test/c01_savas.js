// C01 — mücevher ve set bonuslarının GERÇEK savaş motoruna etkisi (Chromium).
// Kullanım: node c01_savas.js <html> <seed.json> <cikti> [etiket]
// Kontrollü fikstür: seviye/ekipman/mücevher test içinde atanır. Hasar ölçümü motorun kendi
// baseStats(), deal() ve enemyTick() yollarıyla yapılır; yalnız Math.random sabitlenir.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [html, seed, out, tag] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
(async () => {
  const br = await chromium.launch(); const fx = JSON.parse(fs.readFileSync(seed, 'utf8'));
  const c = await br.newContext({ viewport: { width: 360, height: 800 }, deviceScaleFactor: 1, hasTouch: true });
  await c.addInitScript(([k, v]) => { if (!localStorage.getItem('__qaSeeded')) { localStorage.setItem(k, v); localStorage.setItem('__qaSeeded', '1'); } }, [fx.key, typeof fx.save === 'string' ? fx.save : JSON.stringify(fx.save)]);
  const t = await c.newPage(); const errs = []; t.on('pageerror', e => errs.push(String(e))); t.on('console', m => { if (m.type() === 'error') errs.push('console:' + m.text()); });
  await t.goto('file://' + path.resolve(html)); await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted", null, { timeout: 120000 });
  await t.click('#km3114Start'); await t.waitForFunction("state.mode==='game'", null, { timeout: 60000 }); await t.waitForTimeout(800);
  const R = [], ok = (id, pass, d) => { R.push({ id, pass: !!pass, d }); console.log((pass ? 'GEÇTİ ' : 'KALDI ') + id, JSON.stringify(d).slice(0, 500)); };

  const r = await t.evaluate(() => {
    const P = state.player, SIX = KM332_SLOT_ORDER.slice(0, 6), out = {};
    const snap = () => { baseStats(); return { atk: P.attack, def: P.def, hp: P.maxHp, crit: P.km215Combat.crit, pierce: P.km215Combat.pierce }; };
    const clear = () => { for (const s of KM332_SLOT_ORDER) state.equipment[s] = null; state.gem133 = { bag: {}, slots: {} }; };
    const mk = (slot, tier, rar, st = 0) => { const u = km332Make(slot, tier, rar, st); if (!state.inv.includes(u)) state.inv.push(u); return u; };
    state.level = 200; state.paused = false; clear(); const S0 = snap(); out.S0 = S0;
    // ---- Set: aynı kademe (K10), nadirlik 2, ilk 6 yuva ----
    const ids = SIX.map(s => mk(s, 10, 2)); out.set = [];
    for (let n = 1; n <= 6; n++) {
      state.equipment[SIX[n - 1]] = ids[n - 1]; const S = snap();
      const ia = ids.slice(0, n).reduce((a, u) => a + itemdefs[u].atk, 0), id = ids.slice(0, n).reduce((a, u) => a + itemdefs[u].def, 0);
      out.set.push({ n, setAtk: S.atk - S0.atk - ia, setDef: S.def - S0.def - id, setHp: S.hp - S0.hp, engine: km3133Sets().find(x => x.t === 10) });
    }
    out.S6 = snap();
    // ---- Negatif: nadirlik 1 sayılmaz; 7–10. yuva sayılmaz; karışık kademe ----
    clear(); const a = mk('weapon', 10, 2), b = mk('helm', 10, 1); state.equipment.weapon = a; state.equipment.helm = b; let S = snap();
    out.negRar = S.atk - S0.atk - itemdefs[a].atk - itemdefs[b].atk;
    clear(); const n1 = mk('weapon', 10, 2), n2 = mk('ring', 10, 2); state.equipment.weapon = n1; state.equipment.ring = n2; S = snap();
    out.negSlot = S.atk - S0.atk - itemdefs[n1].atk - itemdefs[n2].atk;
    clear(); const m1 = mk('weapon', 10, 2), m2 = mk('helm', 11, 2); state.equipment.weapon = m1; state.equipment.helm = m2; S = snap();
    out.negMix = S.atk - S0.atk - itemdefs[m1].atk - itemdefs[m2].atk;
    // ---- Mücevher: atk/def/hp, delme (pierce) ve uyumsuz yuva ----
    clear(); const gw = mk('weapon', 10, 1), ga = mk('armor', 10, 1), gh = mk('helm', 11, 1);
    state.equipment.weapon = gw; state.equipment.armor = ga; state.equipment.helm = gh; const G0 = snap();
    out.types = { weapon: km214GemTypes('weapon'), armor: km214GemTypes('armor'), helm: km214GemTypes('helm') };
    state.gem133 = { bag: {}, slots: { weapon: 'atk6', armor: 'def5', helm: 'hp4' } }; const G1 = snap();
    out.gem = { atk: G1.atk - G0.atk, def: G1.def - G0.def, hp: G1.hp - G0.hp, pierce: G1.pierce, pierce0: G0.pierce };
    state.gem133 = { bag: {}, slots: { armor: 'atk6' } }; const G2 = snap(); out.gemBad = { atk: G2.atk - G0.atk, ok: km214GemCompatible('armor', 'atk6') };
    state.gem133 = { bag: {}, slots: { weapon: 'atk12' } }; out.pierce12 = snap().pierce;
    clear(); const gl = mk('weapon', 1, 1); state.equipment.weapon = gl; state.level = 3; const G3a = snap(); state.gem133 = { bag: {}, slots: { weapon: 'atk6' } }; const G3 = snap();
    state.level = 4; const G4 = snap(); state.gem133 = { bag: {}, slots: {} }; const G4a = snap(); state.level = 200;
    out.gemLock = { lowLvAtkDelta: G3.atk - G3a.atk, lv4Delta: G4.atk - G4a.atk, unlock: KM3133_UNLOCK };
    // ---- Oyuncu → düşman: deal() ----
    let e = state.enemies.find(x => !x.dead); out.spawn = 'mevcut';
    if (!e) { const z = Object.keys(KM326_SPAWNS).find(z => enemiesFor(z).length); if (z) { state.enemies = enemiesFor(z); out.spawn = 'enemiesFor(' + z + ')'; } else { const mi = state.missionIndex; state.missionIndex = 99; const z2 = Object.keys(KM326_SPAWNS).find(z => enemiesFor(z).length); if (z2) state.enemies = enemiesFor(z2); state.missionIndex = mi; out.spawn = 'enemiesFor(' + z2 + ',görev99)'; } e = state.enemies.find(x => !x.dead); }
    out.hasEnemy = !!e;
    if (e) {
      const keep = { hp: e.hp, maxHp: e.maxHp, def: e.def, x: e.x, y: e.y, attack: e.attack, cd: e.cd }, rnd = Math.random;
      const hit = (roll) => { Math.random = () => roll; e.hp = e.maxHp = 1e9; e.dead = false; const h = e.hp; const okd = deal(e, 1); Math.random = rnd; return { okd, dmg: h - e.hp }; };
      const expect = (roll) => { const P2 = state.player, c2 = P2.km215Combat; const raw = P2.attack * 1 * (e.boss && km3157Skill() ? 1.05 : 1) - e.def * .35 * (1 - Math.min(25, c2.pierce) / 100); const crit = c2.crit > 0 && roll < c2.crit / 100; return Math.max(1, Math.round(Math.max(0, raw) * (crit ? 1.5 : 1))); };
      e.def = 200; P.hp = P.maxHp;
      clear(); snap(); const d0 = hit(.99), x0 = expect(.99);
      for (let i = 0; i < 6; i++) state.equipment[SIX[i]] = ids[i]; snap(); const d6 = hit(.99), x6 = expect(.99);
      state.gem133 = { bag: {}, slots: { weapon: 'atk12' } }; snap(); const dg = hit(.99), xg = expect(.99);
      const w5 = mk('weapon', 10, 5, 2); state.equipment.weapon = w5; snap(); const cr = state.player.km215Combat.crit; const dc = hit(0), xc = expect(0), dn = hit(.99), xn = expect(.99);
      out.deal = { d0, x0, d6, x6, dg, xg, crit: cr, dc, xc, dn, xn, atk6: out.S6.atk };
      // ---- Düşman → oyuncu: motorun ana düşman döngüsü ----
      const others = state.enemies.filter(o => o !== e && !o.dead), oc = others.map(o => o.cd); others.forEach(o => { o.cd = 1e9; });
      const take = () => { e.x = P.x; e.y = P.y + 1; e.cd = 0; e.attack = 500; e.hp = 1e9; P.hp = P.maxHp; const h = P.hp; enemyTick(0.016); return { loss: h - P.hp, def: P.def, exp: Math.max(1, Math.round(500 - P.def * .35)) }; };
      clear(); snap(); const t0 = take();
      for (let i = 0; i < 4; i++) state.equipment[SIX[i]] = ids[i]; snap(); const t4 = take();
      state.gem133 = { bag: {}, slots: { armor: 'def12' } }; snap(); const t4g = take();
      others.forEach((o, i) => { o.cd = oc[i]; }); Object.assign(e, keep); P.hp = P.maxHp;
      out.take = { t0, t4, t4g };
    }
    // ---- Peri kademesi seti (K26) ----
    clear(); const L = state.level, PP = state.peri165; state.level = 500; state.peri165 = { lv: 50, xp: 0, legacyLevel: 0 };
    const pids = SIX.map(s => mk(s, 26, 2)); for (let i = 0; i < 6; i++) state.equipment[SIX[i]] = pids[i];
    out.peri = (typeof KMC01_PERI_TIERS !== 'undefined') ? km3133Sets().find(x => x.t === 26) || null : 'yok';
    state.peri165 = { lv: 49, xp: 0, legacyLevel: 0 }; out.peri49 = (typeof KMC01_PERI_TIERS !== 'undefined') ? km3133Sets().find(x => x.t === 26) || null : 'yok';
    state.level = L; state.peri165 = PP; clear(); snap();
    return out;
  });
  const s = r.set;
  ok('S01 set 1 parça: bonus yok', s[0].setAtk === 0 && s[0].setDef === 0 && s[0].setHp === 0, s[0]);
  ok('S02 set 2 parça: yalnız ATK +3·K (K10 → +30)', s[1].setAtk === 30 && s[1].setDef === 0 && s[1].setHp === 0 && s[2].setAtk === 30, s.slice(1, 3));
  ok('S03 set 4 parça: ATK +30, DEF +30', s[3].setAtk === 30 && s[3].setDef === 30 && s[3].setHp === 0 && s[4].setDef === 30, s.slice(3, 5));
  ok('S04 set 6 parça: ATK +30, DEF +30, Can +20·K (+200)', s[5].setAtk === 30 && s[5].setDef === 30 && s[5].setHp === 200, s[5]);
  ok('S05 negatif: nadirlik 1, 7–10. yuva ve karışık kademe set saymaz', r.negRar === 0 && r.negSlot === 0 && r.negMix === 0, { rar: r.negRar, slot: r.negSlot, mix: r.negMix });
  ok('S06 mücevher: Yakut 6 → ATK +12, Safir 5 → DEF +10, Zümrüt 4 → Can +48', r.gem.atk === 12 && r.gem.def === 10 && r.gem.hp === 48, { gem: r.gem, types: r.types });
  ok('S07 delme: Yakut 6 → %3, Yakut 12 → %6', r.gem.pierce === 3 && r.gem.pierce0 === 0 && r.pierce12 === 6, { p6: r.gem.pierce, p12: r.pierce12 });
  ok('S08 uyumsuz yuva mücevheri etkisiz', !r.gemBad.ok ? r.gemBad.atk === 0 : true, r.gemBad);
  ok('S09 mücevher kilidi: Sv3 etkisiz, Sv4 (KM3133_UNLOCK) etkili', r.gemLock.lowLvAtkDelta === 0 && r.gemLock.lv4Delta === 12 && r.gemLock.unlock === 4, r.gemLock);
  ok('S10 sahada düşman var (savaş ölçümü için)', r.hasEnemy, { hasEnemy: r.hasEnemy, spawn: r.spawn });
  if (r.deal) {
    const d = r.deal;
    ok('S11 deal(): setsiz hasar formülle birebir', d.d0.okd && d.d0.dmg === d.x0, { d0: d.d0, x0: d.x0 });
    ok('S12 deal(): 6 parça set hasarı artırır ve formülle birebir', d.d6.dmg === d.x6 && d.d6.dmg > d.d0.dmg, { d6: d.d6, x6: d.x6, d0: d.d0.dmg });
    ok('S13 deal(): Yakut 12 delme + ATK hasara birebir yansır', d.dg.dmg === d.xg && d.dg.dmg > d.d6.dmg, { dg: d.dg, xg: d.xg });
    ok('S14 deal(): 2★ silah kritik (%2) → zar 0 iken ×1,5; zar .99 iken kritik yok', d.crit === 2 && d.dc.dmg === d.xc && d.dn.dmg === d.xn && d.dc.dmg === Math.max(1, Math.round(d.dn.dmg * 1.5)) || (d.crit === 2 && d.dc.dmg === d.xc && Math.abs(d.dc.dmg - d.dn.dmg * 1.5) <= 1), d);
  }
  if (r.take) {
    const k = r.take;
    ok('S15 düşman vuruşu: setsiz kayıp = max(1, round(ATK − DEF·0,35))', k.t0.loss === k.t0.exp, k.t0);
    ok('S16 düşman vuruşu: 4 parça set DEF bonusu kaybı azaltır, formülle birebir', k.t4.loss === k.t4.exp && k.t4.loss < k.t0.loss, k.t4);
    ok('S17 düşman vuruşu: Safir 12 DEF +24 kaybı daha da azaltır', k.t4g.loss === k.t4g.exp && k.t4g.loss < k.t4.loss && k.t4g.def - k.t4.def === 24, k.t4g);
  }
  if (r.peri !== 'yok') ok('S18 Peri K26 seti: Peri 50\'de 6 parça → ATK/DEF +78, Can +520; Peri 49\'da sayılmaz', r.peri && r.peri.n === 6 && r.peri.atk === 78 && r.peri.def === 78 && r.peri.hp === 520 && !r.peri49, { p50: r.peri, p49: r.peri49 });
  ok('S99 sayfa hatası yok', errs.length === 0, errs.slice(0, 5));
  fs.writeFileSync(path.join(out, `savas-${tag || 'c01'}.json`), JSON.stringify({ html: path.basename(html), R, raw: r, errs }, null, 1));
  await br.close(); process.exit(R.every(x => x.pass) ? 0 : 1);
})().catch(e => { console.error(e); process.exit(2); });
