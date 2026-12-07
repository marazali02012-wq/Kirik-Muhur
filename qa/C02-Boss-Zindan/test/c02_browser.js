// C02 gerçek Chromium testi. Kullanım: node c02_browser.js <html> <seed.json> <cikti> <genislik> [base]
// "base" modu: C01 tabanında (C02 yamasız) aynı kuralları ölçer → RED kanıtı.
// Kontrollü fikstür: seviye, Peri seviyesi, altın, VIP (yalnız km27Vip saplaması ile kural ölçümü; istemci VIP yazamaz)
// test içinde atanır. Savaşta boss canı 1'e indirilir (sentetik); ölümcül vuruşu oyunun kendi otomatik savaşı yapar.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [html, seed, out, wArg, mode] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const W = +wArg || 360, H = { 320: 568, 360: 800, 393: 852, 412: 915 }[W] || 800, BASE = mode === 'base';
(async () => {
  const br = await chromium.launch(); const fx = JSON.parse(fs.readFileSync(seed, 'utf8'));
  const c = await br.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, hasTouch: true });
  await c.addInitScript(([k, v]) => { if (!localStorage.getItem('__qaSeeded')) { localStorage.setItem(k, v); localStorage.setItem('__qaSeeded', '1'); } }, [fx.key, typeof fx.save === 'string' ? fx.save : JSON.stringify(fx.save)]);
  const t = await c.newPage(); const errs = []; t.on('pageerror', e => errs.push(String(e))); t.on('console', m => { if (m.type() === 'error') errs.push('console:' + m.text()); });
  await t.goto('file://' + path.resolve(html)); await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted", null, { timeout: 120000 });
  await t.click('#km3114Start'); await t.waitForFunction("state.mode==='game'", null, { timeout: 60000 }); await t.waitForTimeout(800);
  const R = [], ok = (id, pass, d) => { R.push({ id, pass: !!pass, d }); console.log((pass ? 'GEÇTİ ' : 'KALDI ') + id, JSON.stringify(d).slice(0, 420)); };
  const setLv = (lv, peri) => t.evaluate(([lv, peri]) => { state.level = lv; state.peri165 = { lv: peri, xp: 0, legacyLevel: 0 }; baseStats(); }, [lv, peri]);
  const settle = async () => { for (let i = 0; i < 60; i++) { const open = await t.evaluate('(()=>{if(km325RewardOpen){const b=document.getElementById("km325RewardOk");if(b)b.click();return true}return km325RewardQueue.length>0})()'); if (!open) break; await t.waitForTimeout(250); } };
  const idle = async () => { await settle(); return t.waitForFunction('!km388Run&&!km325RewardOpen&&!km390Entering&&state.mode==="game"', null, { timeout: 30000 }); };
  const fight = async (id) => {
    await idle();
    if (!(await t.evaluate(id => KM3102_BOSSES.some(d => d.id === id), id))) return { ok: false, why: 'boss yok: ' + id }; // km388Start(undefined) varsayılan zindanı açar
    let okd = false;
    for (let k = 0; k < 3 && !okd; k++) { // açık ödül penceresi km388Start'ı reddeder (gerçek arayüz durumu): kapat, yeniden dene
      okd = await t.evaluate(`(async()=>!!(await km388Start(KM3102_BOSSES.find(d=>d.id===${JSON.stringify(id)}))))()`);
      if (!okd && !(await t.evaluate('km325RewardOpen||km325RewardQueue.length>0'))) break; if (!okd) await idle(); }
    if (!okd) return { ok: false, why: await t.evaluate(`(()=>{const d=KM3102_BOSSES.find(x=>x.id===${JSON.stringify(id)});return {acc:d&&km3102Access(d).allowed,lbl:d&&km3102Label(d),run:!!km388Run,mode:state.mode,hp:state.player.hp,rew:km325RewardOpen,ent:km390Entering,susp:km395Suspended()}})()`) };
    await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 });
    for (let i = 0; i < 200; i++) {
      const s = await t.evaluate("(()=>{if(!km388Run||km388Run.status!=='active')return km388Run?km388Run.status:'none';state.paused=false;state.autoBattle=true;state.player.hp=state.player.maxHp;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return 'active'})()");
      if (s !== 'active') break; await t.waitForTimeout(250);
    }
    const r = await t.evaluate('({st:km388Run&&km388Run.status,id:km388Run&&km388Run.def.id})');
    for (let i = 0; i < 40; i++) { const busy = await t.evaluate('(()=>{try{if(typeof km325RewardOpen!=="undefined"&&km325RewardOpen){const b=document.getElementById("km325RewardOk");if(b)b.click();}closeModal()}catch(e){};const b=document.querySelector("#km388Leave,#km388Exit,#km3107Ok");if(b)b.click();try{if(km388Run&&km388Run.status!=="active")km388Exit()}catch(e){};return !!km388Run})()'); if (!busy) break; await t.waitForTimeout(250); }
    await t.evaluate('state.autoBattle=false'); await idle(); return { ok: true, ...r }; // kök neden: açık kalan otomatik savaş dünyada görev bitirip ödül penceresi açıyordu
  };

  // ---- G01 bölge sınırları (gerçek km27RegLocked) ----
  const g1 = await t.evaluate(() => { const L = state.level, P = state.peri165, r = {};
    for (const [lv, p] of [[50, 0], [51, 0], [150, 0], [151, 0], [200, 0], [201, 0], [300, 0], [301, 0], [400, 0], [401, 0], [500, 0], [500, 1]]) { state.level = lv; state.peri165 = { lv: p, xp: 0, legacyLevel: 0 }; r[lv + '/' + p] = KM27_REG.filter(R => !km27RegLocked(R)).map(R => R.n).join(''); }
    state.level = L; state.peri165 = P; return r; });
  ok('G01 bölge eşikleri: Sv50→1, Sv51→1-2, Sv151→3, Sv201→4, Sv301→5, Sv401→6, Peri1→7', g1['50/0'] === '1' && g1['51/0'] === '12' && g1['150/0'] === '12' && g1['151/0'] === '123' && g1['200/0'] === '123' && g1['201/0'] === '1234' && g1['301/0'] === '12345' && g1['401/0'] === '123456' && g1['500/0'] === '123456' && g1['500/1'] === '1234567', g1);
  // ---- G02 her bölgede boss; B1/B2 aynı yeniden doğma; kesin süreler ----
  const g2 = await t.evaluate(() => { const by = {}; for (const R of KM27_REG) by[R.n] = km27Bosses(R.n).length;
    const d = id => KM27_DEFS.find(x => x.id === id); const same = KM27_FAM.every(f => { const a = KM27_DEFS.find(x => x.fam === f[0] && x.bz === '1'), b = KM27_DEFS.find(x => x.fam === f[0] && x.bz === '2'); return a && b && a.respawn === b.respawn && a.respawn === f[3]; });
    return { by, same, s50: d('bz1_b050')?.respawn, s100: d('bz2_b100')?.respawn, n: KM27_FAM.length, b500: d('bz1_b500')?.respawn, peri: d('bz2_b502')?.respawn }; });
  ok('G02 bölge 1–7 hepsinde boss; 30 aile; B1=B2 yeniden doğma; Sv50 600 sn, Sv100 1800 sn', Object.values(g2.by).every(n => n > 0) && g2.n === 30 && g2.same && g2.s50 === 600 && g2.s100 === 1800 && g2.b500 === 7200, g2);

  // ---- G03 gerçek düğme: Sv200 VIP0 bölge 3 girişi, ücret tek sefer, liste ----
  await setLv(200, 0); await t.evaluate(() => { state.coins = 50000; state.bz27 = {}; }); await t.evaluate(() => km27Menu('1')); await t.waitForTimeout(250);
  const regBtn = await t.evaluate(() => [...document.querySelectorAll('[data-km27reg]')].map(b => [+b.dataset.km27reg, b.disabled, Math.round(b.getBoundingClientRect().height)]));
  const c0 = await t.evaluate('state.coins'); let g3 = { regBtn };
  if (await t.locator('[data-km27reg="3"]:not([disabled])').count()) { await t.locator('[data-km27reg="3"]').tap(); await t.waitForTimeout(300);
    g3 = { ...g3, ...(await t.evaluate(c0 => ({ paid: c0 - state.coins, ses: state.bz27.b1, rows: [...document.querySelectorAll('[data-km27def]')].map(e => e.dataset.km27def), again: km27Admit('1', 3), c2: state.coins }), c0)) }; }
  await t.screenshot({ path: path.join(out, `b1-bolge3-${W}.png`) });
  ok('G03 Sv200 bölge 3 gerçek düğme: −700 altın bir kez, 4 boss (Sv160/175/190/200), tekrar giriş ücretsiz', g3.paid === 700 && g3.ses?.reg === 3 && (g3.rows || []).join() === 'bz1_b160,bz1_b175,bz1_b190,bz1_b200' && g3.again?.ok && g3.again.fee === 0 && g3.c2 === c0 - 700, g3);
  ok('G03b bölge düğmeleri ≥44 px; Sv200\'de 1–3 açık, 4–7 kapalı', regBtn.length === 7 && regBtn.every(x => x[2] >= 44) && regBtn.slice(0, 3).every(x => !x[1]) && regBtn.slice(3).every(x => x[1]), regBtn);

  // ---- G04 VIP kuralları (sunucu yetkisi saplanarak yalnız kural ölçümü) ----
  const g4 = await t.evaluate(() => { const fee = [], b2 = []; for (let v = 0; v <= 10; v++) fee.push([1, 2, 3, 4, 5, 6, 7].map(r => km27Fee(r, v)).join('/'));
    const base = km27Vip; const st = km27St(); for (let v = 0; v <= 10; v++) { km27Vip = () => v; state.bz27 = { ...st, b2d: { day: 0, used: 0 } }; b2.push(km27B2Left()); } km27Vip = base; return { fee, b2, real: km27Vip() }; });
  ok('G04 B1 ücret muafiyeti VIP4→2, VIP5→3 … VIP9→7; B2 hakkı VIP0–3:2, 4–5:3, 6+:4 (VIP8+ tanımsız→4); istemci VIP0', g4.fee[0] === '0/550/700/800/900/950/950' && g4.fee[4] === '0/0/700/800/900/950/950' && g4.fee[5] === '0/0/0/800/900/950/950' && g4.fee[9] === '0/0/0/0/0/0/0' && g4.b2.join() === '2,2,2,2,3,3,4,4,4,4,4' && g4.real === 0, g4);

  // ---- G05 B3 kişisel: Peri hariç, Sv500'e kadar, ortak 2 hak ----
  const g5 = await t.evaluate(() => { const b3 = KM27_DEFS.filter(d => d.bz === '3'); return { n: b3.length, peri: b3.filter(d => d.region === 7).length, max: Math.max(...b3.map(d => d.level)), daily: KM3101_RULES.individual.daily, pool: [...new Set(b3.map(d => d.pool))], resp: [...new Set(b3.map(d => d.respawn))] }; });
  ok('G05 Kişisel Boss: 27 boss Sv20–500, Peri yok, ortak havuz, günlük 2 hak', g5.n === 27 && g5.peri === 0 && g5.max === 500 && g5.daily === 2 && g5.pool.join() === 'seal_trial' && g5.resp.join() === '0', g5);
  const g5b = await t.evaluate(() => { const L = state.level, d = KM27_DEFS.find(x => x.id === 'bz3_b500'); if (!d) return { yok: true }; state.level = 499; const a = km27Locked(d); state.level = 500; const b = km27Locked(d); state.level = L; return { lv499: a, lv500: b }; });
  ok('G05b Kişisel Sv500 bossu Sv499 kilitli, Sv500 açık', g5b.lv499 && !g5b.lv500, g5b);

  // ---- G06 ganimet: Sv500 ve Peri kademeleri; yıldız yalnız 0/2 ----
  const g6 = await t.evaluate(() => { const P = state.peri165, L = state.level; state.level = 500; const seq = () => { const a = [0, 0, .9999, .9999, .5, .5, .5, .5]; let i = 0; return () => a[Math.min(i++, a.length - 1)]; };
    const L1 = id => { const d = KM27_DEFS.find(x => x.id === id); return d ? km27Loot(d, seq()) : null; }; const r = {};
    for (const id of ['bz1_b500', 'bz2_b500', 'bz3_b500']) { const l = L1(id); r[id] = l && [l.tier, l.stars]; }
    for (const [id, p] of [['bz1_b501', 1], ['bz1_b501', 100], ['bz2_b502', 30], ['bz2_b502', 60], ['bz1_b503', 80], ['bz1_b503', 100]]) { state.peri165 = { lv: p, xp: 0, legacyLevel: 0 }; const l = L1(id); r[id + '@' + p] = l && [l.tier, l.stars]; }
    state.peri165 = { lv: 100, xp: 0, legacyLevel: 0 }; const d = KM27_DEFS.find(x => x.id === 'bz1_b503'); const st = {}; let tiers = {};
    if (d) for (let i = 0; i < 20000; i++) { const l = km27Loot(d); if (l.slot) { tiers[l.tier] = (tiers[l.tier] || 0) + 1; if (l.rarity === 5) st[l.stars] = (st[l.stars] || 0) + 1; } }
    state.level = L; state.peri165 = P; return { r, st, tiers }; });
  const r6 = g6.r, eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  ok('G06 Sv500 B1/B2/B3 ganimeti K24 ve yalnız 2★', eq(r6.bz1_b500, [24, 2]) && eq(r6.bz2_b500, [24, 2]) && eq(r6.bz3_b500, [24, 2]), r6);
  ok('G06b Peri ganimeti: B501→K25 (Peri 100 olsa da), B502→K26 (Peri<50)/K27 (Peri≥50), B503→K28; yıldız 2', eq(r6['bz1_b501@1'], [25, 2]) && eq(r6['bz1_b501@100'], [25, 2]) && eq(r6['bz2_b502@30'], [26, 2]) && eq(r6['bz2_b502@60'], [27, 2]) && eq(r6['bz1_b503@80'], [28, 2]) && eq(r6['bz1_b503@100'], [28, 2]), r6);
  ok('G06c gerçek RNG 20000 zar Ay Pervanesi: hep K28, Kadim yalnız 2★', eq(Object.keys(g6.tiers), ['28']) && Object.keys(g6.st).every(s => s === '2'), { tiers: g6.tiers, st: g6.st });

  // ---- G07 Peri kapısı ----
  const g7 = await t.evaluate(() => { const L = state.level, P = state.peri165, r = {}; state.level = 500; state.coins = 50000; state.bz27 = {};
    state.peri165 = { lv: 30, xp: 0, legacyLevel: 0 }; r.admit = km27Admit('1', 7);
    const d = id => KM27_DEFS.find(x => x.id === id);
    for (const [id, p] of [['bz1_b501', 1], ['bz1_b502', 24], ['bz1_b502', 25], ['bz1_b503', 74], ['bz1_b503', 75]]) { state.peri165 = { lv: p, xp: 0, legacyLevel: 0 }; r[id + '@' + p] = d(id) ? km27Locked(d(id)) : 'yok'; }
    state.level = L; state.peri165 = P; return r; });
  ok('G07 Peri kapısı: B501 Peri1, B502 Peri25, B503 Peri75 (altı kilitli)', g7.admit?.ok && g7['bz1_b501@1'] === false && g7['bz1_b502@24'] === true && g7['bz1_b502@25'] === false && g7['bz1_b503@74'] === true && g7['bz1_b503@75'] === false, g7);
  await setLv(500, 60); await t.evaluate(() => km27Menu('1')); await t.waitForTimeout(300);
  const g7ui = await t.evaluate(() => ({ rows: [...document.querySelectorAll('[data-km27def]')].map(e => e.dataset.km27def + ':' + (e.querySelector('.kmC02peri')?.textContent || '')), ow: document.documentElement.scrollWidth <= innerWidth + 1, mb: (() => { const b = document.getElementById('modalBody'); return b ? b.scrollWidth <= b.clientWidth + 1 : false; })() }));
  await t.screenshot({ path: path.join(out, `b1-peri-bolge7-${W}.png`) });
  ok('G07b Peri bölgesi kartları Peri eşiği ve kademe gösterir; yatay taşma yok', g7ui.rows.length === 3 && /Peri 1\+ · K25/.test(g7ui.rows[0]) && /Peri 25\+ · K27/.test(g7ui.rows[1]) && /Peri 75\+ · kilitli/.test(g7ui.rows[2]) && g7ui.ow && g7ui.mb, g7ui);

  // ---- G08 gerçek savaş: Peri B502 zaferi → K27 eşya çantada; yeniden doğma 7200 sn ----
  await t.evaluate(() => { closeModal(); state.player.hp = state.player.maxHp; window.__r = km27Rand; km27Rand = () => 0.01; window.__inv = state.inv.slice(); });
  const f8 = await fight('bz1_b502');
  const g8 = await t.evaluate(() => { km27Rand = window.__r; const last = (state.bz27.log || []).slice(-1)[0] || {}; const nw = state.inv.filter(x => !window.__inv.includes(x)).map(id => ({ id, name: itemdefs[id]?.name, tier: itemdefs[id]?.tier, stars: itemdefs[id]?.stars, rar: itemdefs[id]?.rarity })); const boss = nw.filter(x => x.name === last.i); const d = KM27_DEFS.find(x => x.id === 'bz1_b502'); const now = Date.now(); const s = d ? km3101Status(d, state.bossLife, now) : null; const s2 = d ? km3101Status(d, state.bossLife, now + 7201e3) : null; return { nw, boss, peri: nw.filter(x => x.tier >= 25).length, cd: s && s.cooldown, cd2: s2 && s2.cooldown, log: (state.bz27.log || []).slice(-1) }; });
  ok('G08 gerçek savaş Çiy Işığı (Peri 60): zafer, düşen ekipman K27, yeniden doğma ~7200 sn, süre sonunda hazır', f8.ok && f8.st === 'won' && g8.log[0]?.b === 'Çiy Işığı' && g8.boss.length === 1 && g8.boss[0].tier === 27 && g8.peri === 1 && g8.cd > 7100 && g8.cd <= 7200 && g8.cd2 === 0, { f8, g8 });
  const f8b = await fight('bz1_b502');
  ok('G08b ölü boss yeniden doğmadan tekrar başlamaz', !f8b.ok || f8b.st !== 'won', f8b);

  // ---- G09 gerçek savaş Sv500 normal boss (bölge 6) ----
  await t.evaluate(() => { state.bz27 = {}; state.coins = 50000; }); const a9 = await t.evaluate(() => km27Admit('1', 6));
  await t.evaluate(() => { closeModal(); km27Rand = () => 0.01; window.__inv = state.inv.slice(); });
  const f9 = await fight('bz1_b500');
  const g9 = await t.evaluate(() => { km27Rand = window.__r; const last = (state.bz27.log || []).slice(-1)[0] || {}; return { b: last.b, boss: state.inv.filter(x => !window.__inv.includes(x) && itemdefs[x]?.name === last.i).map(id => ({ tier: itemdefs[id]?.tier, stars: itemdefs[id]?.stars })) }; });
  ok('G09 gerçek savaş Mühür Çekirdeği (Sv500, bölge 6, −950 altın): zafer, ekipman K24', a9.ok && a9.fee === 950 && f9.ok && f9.st === 'won' && g9.b === 'Mühür Çekirdeği' && g9.boss.length === 1 && g9.boss[0].tier === 24, { a9, f9, g9 });

  // ---- G10 B3 listesi görüntüsü ----
  await t.evaluate(() => { closeModal(); km27Menu('3'); }); await t.waitForTimeout(300);
  const vis = () => t.evaluate(() => { const b = document.getElementById('modalBody'); const txt = b?.innerText || ''; return { rows: [...document.querySelectorAll('article[data-km27def]')].filter(e => e.getClientRects().length > 0 && getComputedStyle(e).display !== 'none').map(e => e.dataset.km27def) /* gerçek görünürlük, hidden özniteliği değil */, has500: /Mühür Çekirdeği · Kişisel/.test(txt), peri: /Peri Kökü|Çiy Işığı|Ay Pervanesi/.test(txt), chips: [...document.querySelectorAll('[data-kmc02b3]')].map(x => [x.dataset.kmc02b3, x.getAttribute('aria-pressed'), Math.round(x.getBoundingClientRect().height)]), ow: b ? b.scrollWidth <= b.clientWidth + 1 : false }; });
  const g10 = await vis();
  await t.screenshot({ path: path.join(out, `b3-kisisel-sv500-${W}.png`) });
  ok('G10 Kişisel Boss Sv500: varsayılan 6. bölge (Sv420–500) + Mühür Denemesi, Peri yok, taşma yok', g10.has500 && !g10.peri && g10.ow && g10.rows.join() === 'seal_trial,bz3_b420,bz3_b440,bz3_b460,bz3_b480,bz3_b500', g10);
  const ch = t.locator('[data-kmc02b3="2"]'); let g10b = { yok: true };
  if (await ch.count()) { await ch.tap(); await t.waitForTimeout(200); g10b = await vis(); await t.screenshot({ path: path.join(out, `b3-kisisel-bolge2-${W}.png`) }); }
  ok('G10b bölge düğmesi (gerçek dokunma) 2. bölgeyi gösterir; 6 düğme ≥44 px, tek seçili', (g10b.rows || []).join() === 'seal_trial,bz3_b065,bz3_b080,bz3_b100,bz3_b125,bz3_b150' && g10b.chips.length === 6 && g10b.chips.every(c => c[2] >= 44) && g10b.chips.filter(c => c[1] === 'true').map(c => c[0]).join() === '2' && g10b.ow, g10b);
  const g10c = await t.evaluate(() => { const d = KM27_DEFS.find(x => x.id === 'bz3_b500'); if (!d) return { yok: true }; const r = km3102Access(d); return { allowed: r.allowed, rem: r.remaining }; });
  ok('G10c filtre giriş kuralını değiştirmez: gizli Sv500 kişisel bossu hâlâ erişilebilir, ortak hak', g10c.allowed === true, g10c);

  // ---- G11 kule: 500 kat, her 5 katta boss ----
  const g11 = await t.evaluate(() => { const big = KM3105_TOWER.filter(d => d.large); return { n: KM3105_TOWER.length, big: big.length, max: Math.max(...KM3105_TOWER.map(d => d.floor)), every5: big.every(d => d.floor % 5 === 0), lastBig: big[big.length - 1]?.floor, lv: [KM3105_TOWER[4].level, KM3105_TOWER[499].level] }; });
  ok('G11 Mühür Kulesi: 500 kat, her 5. kat büyük boss (100 büyük boss)', g11.n === 500 && g11.big === 100 && g11.every5 && g11.max === 500 && g11.lastBig === 500, g11);

  ok('G99 sayfa hatası yok', errs.length === 0, errs.slice(0, 5));
  fs.writeFileSync(path.join(out, `sonuc-${W}${BASE ? '-base' : ''}.json`), JSON.stringify({ html: path.basename(html), width: W, mode: BASE ? 'base' : 'c02', R, errs }, null, 1));
  await br.close(); process.exit(R.every(r => r.pass) ? 0 : 1);
})().catch(e => { console.error(e); process.exit(2); });
