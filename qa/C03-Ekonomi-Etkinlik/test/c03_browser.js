// C03 gerçek Chromium testi. Kullanım: node c03_browser.js <html> <seed.json> <cikti> <genislik> [base]
// "base" modu: C02 tabanında (C03 yamasız) aynı beklentileri ölçer → RED kanıtı.
// Fikstür: seviye 30, altın/toz test içinde atanır (seed Sv1). Turlar oyunun gerçek yollarıyla ilerletilir:
// killEnemy (av), km332Smelt (eritme), km332Enhance (yükseltme), km3133Change('craft') (mücevher),
// km3162Fuse (füzyon), km388Start + otomatik savaş (boss). Zaman testleri fonksiyonlara "now" verilerek yapılır.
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
  const R = [], ok = (id, pass, d) => { R.push({ id, pass: !!pass, d }); console.log((pass ? 'GEÇTİ ' : 'KALDI ') + id, String(JSON.stringify(d)).slice(0, 420)); };
  const ev = async (fn, arg) => { try { return await t.evaluate(fn, arg); } catch (e) { return { err: String(e).slice(0, 240) }; } };
  const settle = async () => { for (let i = 0; i < 60; i++) { const open = await ev('(()=>{if(km325RewardOpen){const b=document.getElementById("km325RewardOk");if(b)b.click();return true}return km325RewardQueue.length>0})()'); if (open !== true) break; await t.waitForTimeout(250); } };
  const idle = async () => { await settle(); try { await t.waitForFunction('!km388Run&&!km325RewardOpen&&!km390Entering&&state.mode==="game"', null, { timeout: 30000 }); } catch (e) { } };
  const fight = async () => {
    await idle(); let okd = false, id = null;
    for (let k = 0; k < 3 && !okd; k++) {
      okd = await ev(`(async()=>{const d=KM3102_BOSSES.find(d=>km3102Access(d).allowed);if(!d)return false;window.__qaBoss=d.id;return !!(await km388Start(d))})()`);
      if (okd !== true) { okd = false; await idle(); } }
    if (!okd) return { ok: false };
    try { await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 }); } catch (e) { return { ok: false, why: 'aktif değil' }; }
    for (let i = 0; i < 240; i++) { const s = await ev("(()=>{if(!km388Run||km388Run.status!=='active')return km388Run?km388Run.status:'none';state.paused=false;state.autoBattle=true;state.player.hp=state.player.maxHp;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return 'active'})()"); if (s !== 'active') break; await t.waitForTimeout(250); }
    const r = await ev('({st:km388Run&&km388Run.status})');
    for (let i = 0; i < 40; i++) { const busy = await ev('(()=>{try{if(km325RewardOpen){const b=document.getElementById("km325RewardOk");if(b)b.click();}closeModal()}catch(e){};const b=document.querySelector("#km388Leave,#km388Exit,#km3107Ok");if(b)b.click();try{if(km388Run&&km388Run.status!=="active")km388Exit()}catch(e){};return !!km388Run})()'); if (busy !== true) break; await t.waitForTimeout(250); }
    await ev('state.autoBattle=false'); await idle(); return { ok: true, ...r };
  };
  // Geçerli turun türünü oyunun gerçek işlemiyle ilerletir.
  const drive = async (kind) => {
    if (kind === 'boss') return fight();
    return ev((kind) => {
      state.coins = Math.max(state.coins, 200000); state.materials = Math.max(state.materials, 20000);
      if (kind === 'hunt') { const z = Object.keys(KM326_SPAWNS).find(z => enemiesFor(z).filter(e => !e.boss && !KM326_CREATURES[e.type]?.story).length >= 8); state.enemies = enemiesFor(z); let n = 0; for (const e of state.enemies) { if (n >= 8) break; if (!e.boss && !KM326_CREATURES[e.type]?.story && !e.dead) { killEnemy(e); n++; } } return { ok: n === 8, z, n }; }
      if (kind === 'smelt') { const id = km332Make('ring', 1, 1, 0); state.inv.push(id); return { ok: !!km332Smelt(id) }; }
      if (kind === 'forge') { let id = state.equipment.weapon; let r = km332Enhance(id, 1); if (!r) { id = km332Make('weapon', 1, 1, 0); state.inv.push(id); km332Equip(id); r = km332Enhance(id, 1); } return { ok: !!r }; }
      if (kind === 'gem') { const r = ['atk1', 'def1', 'hp1']?.some(g => km3133Change('craft', g)); return { ok: r }; }
      if (kind === 'fusion') { const rc = km3162Recipe('ring', 2, 2); const n = rc && (rc.n || rc.count || rc.need || 3); const ids = Array.from({ length: n }, () => { const id = km332Make('ring', 2, 2, 0); state.inv.push(id); return id; }); const r = km3162Fuse('ring', 2, 2, ids); return { ok: !!r, rc }; }
      if (kind === 'comp') { state.petOpen = true; return { ok: !!km334PetUp('pet') }; }
      return { ok: false };
    }, kind);
  };

  ok('E01 C03 modülü yüklü; açılışta hata yok', await ev("!!window.kmC03&&!!document.getElementById('km-c03')") === true && errs.length === 0, { errs: errs.slice(0, 3) });
  await ev(() => { state.level = 30; baseStats(); state.coins = 200000; state.materials = 20000; });

  // ---- E02 Sv15 kapısı ve liste kuralları (gerçek kmC03Plan, 60 gün × 2 kahraman) ----
  const e2 = await ev(() => { const L = state.level, C = kmC03.KMC03, out = { lock: null, bad: [], lens: new Set(), det: true, diff: 0 };
    state.level = 14; out.lock = kmC03.plan(state, 20000).length === 20 ? 'açık' : 'kilitli'; out.lock14 = kmC03.eligible && (() => { const e = kmC03.san(null); return e.d20.list.length; })();
    state.level = 14; const sv14 = (() => { const s = JSON.parse(JSON.stringify(state.eco303 || null)); state.eco303 = null; const e = kmC03.roll(state); const n = e.d20.list.length; state.eco303 = s; return n; })();
    state.level = L; let prev = null;
    for (let d = 20400; d < 20460; d++) { const a = kmC03.plan(state, d), b = kmC03.plan(state, d); if (JSON.stringify(a) !== JSON.stringify(b)) out.det = false; out.lens.add(a.length);
      const cnt = {}; a.forEach((k, i) => { cnt[k] = (cnt[k] || 0) + 1; if (i && a[i - 1] === k) out.bad.push(d + ':ardışık'); }); for (const k in cnt) if (cnt[k] > C.kinds[k].cap) out.bad.push(d + ':' + k + '>' + C.kinds[k].cap);
      if (prev && JSON.stringify(prev) !== JSON.stringify(a)) out.diff++; prev = a; }
    return { sv14, lens: [...out.lens], bad: out.bad.slice(0, 5), det: out.det, diff: out.diff }; });
  ok('E02 Sv14 kilitli (0 tur), Sv30 her gün 20 tur; aynı tür art arda yok, tür tavanı aşılmıyor, aynı gün aynı liste, günler farklı', e2.sv14 === 0 && JSON.stringify(e2.lens) === '[20]' && e2.bad.length === 0 && e2.det && e2.diff >= 55, e2);

  // ---- E03 20 turun tamamı oyunun gerçek işlemleriyle ----
  await ev(() => { state.eco303 = null; kmC03.roll(state); save(false, null, true); });
  const turns = []; let e3fail = null;
  for (let i = 0; i < 20; i++) {
    const cur = await ev(() => { const e = kmC03.roll(state); return { i: e.d20.i, k: e.d20.list[e.d20.i], p: e.d20.p, n: e.d20.list.length }; });
    if (!cur || !cur.k) { e3fail = { i, cur }; break; }
    const early = i === 0 ? await ev(() => kmC03.turn()) : null;
    const d = await drive(cur.k);
    const st = await ev(() => { const e = kmC03.roll(state); return { p: e.d20.p, g: kmC03.KMC03.kinds[e.d20.list[e.d20.i]].goal }; });
    const before = await ev(() => ({ c: state.coins, x: state.xp, l: state.level }));
    const r = await ev(() => kmC03.turn()); const after = await ev(() => { const e = kmC03.roll(state); return { c: state.coins, i: e.d20.i, act: e.act.pts }; });
    turns.push({ i, k: cur.k, drv: d && d.ok, p: st.p, g: st.g, ok: r && r.ok, gold: r && r.gold, gExp: Math.floor((50 + Math.floor(before.l / 5)) * 0.5), xExp: Math.round(95 * before.l * 0.06), dc: after.c - before.c, xp: r && r.xp, act: after.act, early: early && early.why });
    if (!(r && r.ok)) { e3fail = { i, k: cur.k, d, st, r }; break; }
  }
  ok('E03 20 tur gerçek işlemlerle tamamlandı (av/boss/eritme/yükseltme/mücevher/füzyon)', turns.length === 20 && !e3fail && turns?.every(x => x.drv && x.p === x.g && x.ok), { fail: e3fail, kinds: turns.map(x => x.k)?.join(','), n: turns.length });
  ok('E03b her tur ödülü: altın ⌊u/2⌋ (u=50+⌊Sv/5⌋; Sv30→28) cüzdanda birebir, XP 95·Sv·0,06 (Sv30→171); aktiflik +5 → 100', turns.length === 20 && turns?.every(x => x.gold === x.gExp && x.dc === x.gExp && x.xp === x.xExp) && turns[19].act === 100, turns.slice(0, 3).concat(turns.slice(-1)));
  ok('E03c ilerleme yokken teslim reddedilir', turns[0] && turns[0].early === 'progress', turns[0]);
  const e3d = await ev(() => { const e = kmC03.roll(state); return { i: e.d20.i, turn: kmC03.turn().why, hunt: kmC03.note(state, 'hunt') }; });
  ok('E03d 20/20 sonrası teslim "done", olay ilerletmez', e3d.i === 20 && e3d.turn === 'done' && e3d.hunt === false, e3d);

  // ---- E04 yanlış tür ilerlemez; ilerlemeden sonra değiştirme yok; değiştirme hakkı 2 ----
  const e4 = await ev(() => { const keep = JSON.parse(JSON.stringify(state.eco303)); state.eco303 = null; const e = kmC03.roll(state); const k = e.d20.list[0];
    const other = Object.keys(kmC03.KMC03.kinds).find(x => x !== k); const wrong = kmC03.note(state, other); const p0 = kmC03.roll(state).d20.p;
    const r1 = kmC03.reroll(), k1 = kmC03.roll(state).d20.list[0]; const okNote = kmC03.note(state, k1); const r4 = kmC03.reroll().why;
    state.eco303.d20.p = 0; const r2 = kmC03.reroll(), r3 = kmC03.reroll(); const list = kmC03.roll(state).d20.list; const adj = list?.some((x, i) => i && list[i - 1] === x);
    state.eco303 = keep; save(false, null, true); return { k, other, wrong, p0, r1: r1.ok, k1, okNote, r4, r2: r2.ok, r3: r3.why, adj }; });
  ok('E04 yanlış tür tur ilerletmez; 2 değiştirme hakkı, 3. reddedilir; ilerleme varsa değiştirme yok; liste kuralı korunur', e4.wrong === false && e4.p0 === 0 && e4.r1 && e4.k1 !== e4.k && e4.r2 && e4.r3 === 'limit' && e4.r4 === 'progress' && !e4.adj, e4);

  // ---- E05 seçmeli sandık: tüketicisi kapalı malzeme seçilemez ----
  const e5 = await ev(() => { const r = {}; state.petOpen = false; state.mountOpen = false; r.choices = kmC03.choices(); r.bad = kmC03.chest(0, 'pet_evo').why;
    const m0 = km29MatSan(state.mat29).upgrade_stone, d0 = state.materials; const a = kmC03.chest(0, 'upgrade_stone'); r.ok = a.ok; r.stone = km29MatSan(state.mat29).upgrade_stone - m0; r.dust = state.materials - d0; r.again = kmC03.chest(0, 'upgrade_stone').why;
    state.petOpen = true; r.choices2 = kmC03.choices(); const p0 = km29MatSan(state.mat29).pet_evo; const b = kmC03.chest(3, 'pet_evo'); r.pet = km29MatSan(state.mat29).pet_evo - p0; r.b = b.ok; state.petOpen = false; return r; });
  ok('E05 sandık: kapalı tüketici (Tilki Evrim Özü) reddedilir; Geliştirme Taşı +1, ❖ +10; ikinci kez alınamaz; Tilki açılınca 20. tur sandığı +2', e5.bad === 'material' && e5.ok && e5.stone === 1 && e5.dust === 10 && e5.again === 'claimed' && e5.choices2?.includes('pet_evo') && !e5.choices?.includes('pet_evo') && e5.b && e5.pet === 2, e5);

  // ---- E06 aktiflik eşikleri ----
  const e6 = await ev(() => { const u = kmC03.unit(state.level), c0 = state.coins, d0 = state.materials, r = [0, 1, 2, 3].map(j => kmC03.act(j).ok); return { u, exp: 8 * u, r, gold: state.coins - c0, dust: state.materials - d0, again: kmC03.act(0).why }; });
  ok('E06 aktiflik 25/50/75/100: altın u·(1+2+2+3)=8u, ❖ 38; tekrar alınamaz', e6.r?.every(Boolean) && e6.gold === e6.exp && e6.dust === 38 && e6.again === 'claimed', e6);

  // ---- E07 dükkan: fiyat, kota, tüketici kapısı, toz takası, Uçan Ayakkabı ----
  const e7 = await ev(() => { const r = { u: kmC03.unit(state.level) }; state.coins = 100000; state.materials = 5000; const c0 = state.coins, s0 = km29MatSan(state.mat29).upgrade_stone;
    r.buys = []; for (let i = 0; i < 6; i++) r.buys.push(kmC03.buy('stone_g').ok || kmC03.buy('stone_g').why); r.buys = r.buys.map(x => x === true ? 1 : x);
    r.paid = c0 - state.coins; r.stone = km29MatSan(state.mat29).upgrade_stone - s0;
    const d0 = state.materials; r.dust = kmC03.buy('stone_d').ok; r.dustPaid = d0 - state.materials;
    state.petOpen = false; r.pet = kmC03.buy('pet').why; state.petOpen = true; r.pet2 = kmC03.buy('pet').ok; r.pet3 = kmC03.buy('pet').why; state.petOpen = false;
    const f0 = km1010Count(state); r.fly = kmC03.buy('fly').ok; r.flyN = km1010Count(state) - f0;
    state.coins = 10; r.poor = kmC03.buy('fly').why; state.coins = 100000; return r; });
  ok('E07 dükkan: taş 8u altın, günde 5 (6. kota), toz takası 2u toz, Tilki özü tüketici kapalıyken satılmaz, açıkken günde 1, yetersiz altın reddedilir', JSON.stringify(e7.buys) === '[1,1,1,1,1,"quota"]' && e7.paid === 40 * e7.u && e7.stone === 5 && e7.dust && e7.dustPaid === 2 * e7.u && e7.pet === 'consumer' && e7.pet2 && e7.pet3 === 'quota' && e7.fly && e7.flyN === 1 && e7.poor === 'funds', e7);

  // ---- E08 VIP yalnız kural modeli; istemci VIP0 ----
  const e8 = await ev(() => { const base = km27Vip, e = kmC03.roll(state), it = kmC03.KMC03.shop[0], r = { real: km27Vip() }; r.cap = []; for (const v of [0, 3, 6, 9, 10]) { km27Vip = () => v; r.cap.push(kmC03.shopLeft(it, e).dayCap); } km27Vip = base;
    r.field = Object.keys(state.eco303).filter(k => /vip/i.test(k)); return r; });
  ok('E08 VIP: istemci VIP0; kural ölçümü taş kotası 5/6/7/8/8; kayıtta VIP alanı yok', e8.real === 0 && JSON.stringify(e8.cap) === '[5,6,7,8,8]' && e8.field.length === 0, e8);

  // ---- E09 arayüz: 20 tur, dükkan, ödül merkezi, takvim ----
  const geo = async (sel) => ev((sel) => { const b = document.getElementById('modalBody'); const bt = [...document.querySelectorAll(sel + ' button')].filter(x => x.getClientRects().length); return { ow: document.documentElement.scrollWidth <= innerWidth + 1 && (!b || b.scrollWidth <= b.clientWidth + 1), small: bt.filter(x => { const r = x.getBoundingClientRect(); return r.height < 44 || r.width < 44; }).map(x => x.id || x.textContent.trim().slice(0, 12)), n: bt.length }; }, sel);
  await ev(() => { state.eco303 = null; kmC03.roll(state); save(false, null, true); });
  await ev(() => km3124Category('event', 0)); await t.waitForTimeout(250);
  const has20 = await ev(() => !!document.querySelector('.km3131screen #kmc03Open20') && !!document.querySelector('[data-km3131claim],[data-km122claim],[data-km122hunt]'));
  await ev(() => document.querySelector('.kmc03panel')?.scrollIntoView({ block: 'start' })); await t.waitForTimeout(150); await t.screenshot({ path: path.join(out, `c03-etkinlik-gunluk-${W}.png`) });
  if (has20 === true) { await t.locator('#kmc03Open20').tap(); await t.waitForTimeout(300); }
  const u1 = await ev(() => ({ s: !!document.querySelector('.kmc03[data-kmc03="d20"]'), li: document.querySelectorAll('.kmc03list li').length, cur: document.querySelector('.kmc03cur')?.dataset.kind })); const g1 = await geo('.kmc03');
  await t.screenshot({ path: path.join(out, `c03-20tur-${W}.png`) });
  ok('E09 Etkinlik › Günlük (mevcut görev/av listesi korunur) › Günlük 20 Tur kartı gerçek dokunuşla açılır; 20 satır; taşma yok; düğmeler ≥44 px', has20 === true && u1.s && u1.li === 20 && g1.ow && g1.small.length === 0, { u1, g1 });
  await ev(() => km3124Category('market', 0)); await t.waitForTimeout(250);
  if (await ev(() => !!document.querySelector('[data-km3124-id="shop"]')) === true) { await t.locator('[data-km3124-id="shop"]').tap(); await t.waitForTimeout(300); }
  const u2 = await ev(() => ({ s: !!document.querySelector('.kmc03[data-kmc03="shop"]'), rows: [...document.querySelectorAll('[data-kmc03shop]')].map(x => x.dataset.kmc03shop + ':' + x.dataset.open) })); const g2 = await geo('.kmc03');
  await t.screenshot({ path: path.join(out, `c03-dukkan-${W}.png`) });
  const c0 = await ev('state.coins'), u9 = await ev('kmC03.unit(state.level)'); if (u2.s) { await t.locator('[data-kmc03buy="fly"]').tap(); await t.waitForTimeout(250); } const c1 = await ev('state.coins');
  ok('E09b Pazar › Dükkan gerçek dokunuşla açılır; 6 ürün; AL düğmesi Uçan Ayakkabı için 1u altın düşer; taşma yok', u2.s && u2.rows.length === 6 && c0 - c1 === u9 && g2.ow && g2.small.length === 0, { u2, paid: c0 - c1, u9, g2 });
  await ev(() => km3124Category('event', 2)); await t.waitForTimeout(300);
  const u3 = await ev(() => ({ p: !!document.querySelector('.km3131screen .kmc03panel[data-kmc03="center"]'), old: !!document.querySelector('#km204All'), src: [...document.querySelectorAll('[data-kmc03src]')].map(x => x.dataset.kmc03src) })); const g3 = await geo('.kmc03panel');
  await ev(() => document.querySelector('.kmc03panel')?.scrollIntoView({ block: 'start' })); await t.waitForTimeout(150); await t.screenshot({ path: path.join(out, `c03-odul-merkezi-${W}.png`), fullPage: false });
  const k0 = await ev(() => ({ claimed: km3131Ledger(state).claimed.slice(), l7: kmC03.san(state.eco303).l7.n }));
  if (u3.old) { await t.locator('#km204All').tap(); await t.waitForTimeout(400); }
  if (u3.p) { await t.locator('#kmc03All').tap(); await t.waitForTimeout(400); }
  const k1 = await ev(() => ({ claimed: km3131Ledger(state).claimed.slice(), l7: kmC03.san(state.eco303).l7.n, left: kmC03.center().filter(x => x.auto).length }));
  ok('E09c Ödüller sekmesi: mevcut km204 listesi ve "Tümünü al" korunur, altına C03 bölümü eklenir; iki düğme gerçek dokunuşla günlük girişi (km3131) ve 7 gün 1. adımı alır', u3.p && u3.old && u3.src?.includes('l7') && !u3.src?.includes('km3131') && k1.claimed?.includes('login') && k1.l7 === k0.l7 + 1 && k1.left === 0 && g3.ow && g3.small.length === 0, { u3, k0, k1, g3 });
  await ev(() => km3124Category('event', 1)); await t.waitForTimeout(300);
  const u4 = await ev(() => ({ p: !!document.querySelector('.km3131screen .kmc03panel[data-kmc03="calendar"]'), rows: document.querySelectorAll('.kmc03cal .kmc03card').length, km205: !!document.getElementById('km205cal') })); const g4 = await geo('.kmc03panel');
  await ev(() => document.querySelector('.kmc03panel')?.scrollIntoView({ block: 'start' })); await t.waitForTimeout(150); await t.screenshot({ path: path.join(out, `c03-takvim-${W}.png`) });
  ok('E09d Takvim: mevcut km205 takvimi korunur, altına 5 gerçek sıfırlama satırı eklenir; taşma yok', u4.p && u4.rows === 5 && u4.km205 && g4.ow, { u4, g4 });
  await ev(() => closeModal());

  // ---- E10 kayıt hatası: ödül ve tur geri alınır ----
  const e10 = await ev(() => { state.eco303 = null; const e = kmC03.roll(state); e.d20.p = kmC03.KMC03.kinds[e.d20.list[0]].goal; save(false, null, true);
    const c0 = state.coins, x0 = state.xp, i0 = state.eco303.d20.i; const orig = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new Error('dolu'); };
    let r; try { r = kmC03.turn(); } finally { Storage.prototype.setItem = orig; } return { why: r.why, dc: state.coins - c0, dx: state.xp - x0, i: state.eco303.d20.i - i0 }; });
  ok('E10 kayıt yazılamazsa tur teslimi geri alınır (altın/XP/tur değişmez)', e10.why === 'save' && e10.dc === 0 && e10.dx === 0 && e10.i === 0, e10);

  // ---- E11 yeniden yükleme kalıcılığı + kurcalanmış kayıt süzülür ----
  const pre = await ev((k) => { const r = kmC03.turn(); const sv = save(false, null, true); const e = kmC03.san(state.eco303); let ls = null; try { ls = JSON.parse(localStorage.getItem(k)).eco303?.d20?.i; } catch (x) { } return { ok: r.ok, why: r.why, sv: !!sv, i: e.d20.i, buy: JSON.stringify(e.shop.buy), l7: e.l7.n, ls }; }, fx.key);
  await t.reload(); await boot();
  const post = await ev((k) => { const e = kmC03.san(state.eco303); let ls = null; try { ls = JSON.parse(localStorage.getItem(k)).eco303?.d20?.i; } catch (x) { } return { i: e.d20.i, buy: JSON.stringify(e.shop.buy), l7: e.l7.n, ls, idb: km328FromIdb }; }, fx.key);
  ok('E11 yeniden yüklemede 20 tur, dükkan kotası ve 7 gün ilerlemesi korunur', pre.ok && post.i === pre.i && post.buy === pre.buy && post.l7 === pre.l7 && post.i === 1, { pre, post });
  const e11 = await ev(() => { const day = kmC03.day(); const x = kmC03.san({ first: day, d20: { day, list: ['hunt', 'hunt', 'boss'], i: 9, p: 99, chest: [1, 1, 1, 1] }, act: { day, pts: 100, got: [1, 1, 1, 1] }, l7: { n: 99, last: day + 5 }, mon: { m: 1, days: [1, 2] }, shop: { day, week: 0, buy: { stone_g: { d: -3, w: 1e9 } } }, hist: [{ day: day + 3, done: 20, n: 20 }], rec: ['x', day + 9] });
    return { list: x.d20.list.length, i: x.d20.i, chest: x.d20.chest, act: x.act.pts, got: x.act.got, l7: x.l7, mon: x.mon.days.length, buy: x.shop.buy, hist: x.hist.length, rec: x.rec.length }; });
  ok('E11b kurcalanmış kayıt: ardışık aynı tür listesi, taşan tur/ilerleme, erken sandık/aktiflik, gelecek tarih ve negatif kota süzülür', e11.list === 0 && e11.i === 0 && e11.chest?.join() === '0,0,0,0' && e11.act === 0 && e11.got?.join() === '0,0,0,0' && e11.l7.n === 0 && e11.l7.last === -1 && e11.mon === 0 && JSON.stringify(e11.buy) === '{}' && e11.hist === 0 && e11.rec === 0, e11);

  // ---- E12 zaman: 7 gün döngüsü, aylık eşikler, kaçırılanı geri kazanma, saat geri alma ----
  const e12 = await ev(() => { const keep = JSON.parse(JSON.stringify({ e: state.eco303, ev: state.event131, c: state.coins, x: state.xp, l: state.level, m: state.mat29 }));
    const D = 86400000, base = (kmC03.day() + 40) * D - 3 * 3600000 + 12 * 3600000; const at = k => base + k * D; const r = {};
    state.eco303 = null; state.event131 = null; state.level = 30; baseStats();
    // gün 0: 3 tur tamam; gün 1–2 hiç girilmedi; gün 3: geri kazanma
    kmC03.roll(state, at(0)); r.first = kmC03.missed(state, at(0)).length;
    for (let i = 0; i < 3; i++) { const e = state.eco303; e.d20.p = kmC03.KMC03.kinds[e.d20.list[e.d20.i]].goal; kmC03.turn(at(0)); }
    kmC03.roll(state, at(1)); r.m1 = kmC03.missed(state, at(1)).map(m => m.miss);
    kmC03.roll(state, at(3)); const ms = kmC03.missed(state, at(3)); r.m3 = ms.map(m => [m.day - kmC03.day(at(0)), m.miss]);
    const c0 = state.coins, lv0 = state.level; const rc = kmC03.recover(ms[0]?.day, at(3)); r.rec = rc.ok; r.recGold = rc.gold; r.recXp = rc.xp; r.lv = lv0; r.recXpExp = Math.floor(Math.round(95 * r.lv * 0.06) * ms[0]?.miss * 50 / 100); r.recExp = Math.floor(Math.floor((50 + Math.floor(lv0 / 5)) * 0.5) * ms[0]?.miss * 50 / 100); r.again = kmC03.recover(ms[0]?.day, at(3)).why;
    r.m5 = kmC03.missed(state, at(5)).map(m => m.day - kmC03.day(at(0)));
    // 7 gün: 8 farklı gün, 8. gün yeni döngü
    state.eco303 = null; const l7 = []; for (let k = 10; k < 18; k++) { kmC03.roll(state, at(k)); const a = kmC03.login7('upgrade_stone', at(k)); const b = kmC03.login7('upgrade_stone', at(k)); l7.push([a.ok, b.why, state.eco303.l7.n]); }
    r.l7 = l7;
    // aylık: aynı ay içinde 28 giriş günü
    const m0 = new Date((kmC03.day() + 70) * D); const first = Math.floor(Date.UTC(m0.getUTCFullYear(), m0.getUTCMonth() + 1, 1) / D); state.eco303 = null;
    for (let k = 0; k < 28; k++) kmC03.roll(state, first * D - 3 * 3600000 + 12 * 3600000 + k * D);
    const tm = first * D - 3 * 3600000 + 12 * 3600000 + 27 * D; r.monDays = state.eco303.mon.days.length; r.mon = [0, 1, 2, 3, 4].map(j => kmC03.month(j, 'upgrade_stone', tm).ok); r.mon2 = kmC03.month(0, null, tm).why;
    const next = first * D - 3 * 3600000 + 12 * 3600000 + 40 * D; kmC03.roll(state, next); r.nextMon = state.eco303.mon.days.length;
    // saat geri alma
    r.clock = kmC03.turn(next - 5 * D).why;
    state.eco303 = keep.e; state.event131 = keep.ev; state.coins = keep.c; state.xp = keep.x; state.level = keep.l; state.mat29 = keep.m; baseStats(); save(false, null, true); return r; });
  ok('E12 kaçırılan tur: gün1\'de gün0 için 17; gün3\'te yalnız gün1–2 (20+20), gün0 süresi geçti; %50 altın/XP birebir; ikinci kez yok; gün5\'te yalnız gün3–4', JSON.stringify(e12.m1) === '[17]' && JSON.stringify(e12.m3) === '[[1,20],[2,20]]' && e12.rec && e12.recGold === e12.recExp && e12.recXp === e12.recXpExp && e12.again === 'none' && JSON.stringify(e12.m5) === '[3,4]', e12);
  ok('E12b 7 günlük giriş: günde bir, 7. adımdan sonra döngü 1\'e döner', e12.l7 && e12.l7?.every(x => x[0] && x[1] === 'claimed') && e12.l7.map(x => x[2])?.join() === '1,2,3,4,5,6,7,1', e12.l7);
  ok('E12c aylık giriş: 28 gün → 3/7/14/21/28 eşikleri alınır, tekrar yok; yeni ayda sayaç sıfırlanır', e12.monDays === 28 && e12.mon && e12.mon?.every(Boolean) && e12.mon2 === 'claimed' && e12.nextMon === 1, { d: e12.monDays, m: e12.mon, n: e12.nextMon });
  ok('E12d saat geri alınınca teslim reddedilir', e12.clock === 'clock', e12.clock);
  const e12b = await ev(() => { const keep = state.eco303; state.eco303 = null; const day = kmC03.day(), e = kmC03.roll(state); e.d20.i = 3; e.hist = []; const f = kmC03.missed(state).length; state.eco303 = keep; return { f, first: e.first === day }; });
  ok('E12e kayıt ilk kez görüldüğü günden önceki günler geri kazanılamaz (geriye dönük hediye yok)', e12b.f === 0 && e12b.first, e12b);

  // ---- E13 mevcut sistemler korunur ----
  const e13 = await ev(() => ({ tasks: JSON.stringify(KM3131_TASKS.map(t => [t.id, t.target, t.points, t.gold, t.dust])), rw: KM3131_REWARDS.length, hunt: KM122.slots, wk: typeof km205Html === 'function', route: !!km213WalletPlan({ coins: 100, materials: 1 }, 'shop', 10, 0), badRoute: km213WalletPlan({ coins: 100, materials: 1 }, 'paid', 10, 0) }));
  ok('E13 KM3131 görev/ödül tabloları, av emirleri ve takvim yerinde; cüzdan yalnız "shop" yolunu ek tanır', e13.tasks === '[["hunt",12,40,40,4],["quest",2,40,50,5],["boss",1,20,60,6]]' && e13.rw === 7 && e13.hunt === 3 && e13.wk && e13.route && e13.badRoute === null, e13);
  ok('E99 test boyunca sayfa hatası yok', errs.length === 0, errs.slice(0, 5));
  fs.writeFileSync(path.join(out, `sonuc-${W}.json`), JSON.stringify({ html: path.basename(html), W, base: BASE, gecti: R.filter(x => x.pass).length, kaldi: R.filter(x => !x.pass).length, R }, null, 1));
  console.log(`TOPLAM ${R.filter(x => x.pass).length}/${R.length} geçti`); await br.close();
})().catch(e => { console.error(e); process.exit(2); });
