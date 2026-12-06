// V29 — tavansız XP: günlük seviye sınırı yok, normal av bütçesi yok, XP Zindanı öldürme başı K_z, V29 eğrisi, eski kayıt göçü: gerçek oyun (Chromium).
// Beklenen değerler oyundan değil, v29_egri.json'dan bağımsız hesaplanır (oracle).
// Oyunun kendi fonksiyonları (km3132Award, km1106Lift, km388Start, km1106Buy, save/boot) ve gerçek düğmeler.
// Saat: Date.now kaydırılır (window.__qaS). Sentetik kısımlar: kayıttaki seviye/altın başlangıç değerleri ve
// düşman canını 1'e indirme (ölümcül vuruşu oyunun kendi otomatik savaşı yapar).
// usage: node test_v29.js <v29.html> <seed.json> <width> <outdir>
'use strict';
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [html, seedPath, widthS, out] = process.argv.slice(2);
const width = +widthS, H = { 320: 568, 360: 800, 393: 852, 412: 915 }[width];
fs.mkdirSync(out, { recursive: true });
const fx = JSON.parse(fs.readFileSync(seedPath, 'utf8')); const K = fx.key;
const base = typeof fx.save === 'string' ? JSON.parse(fx.save) : fx.save;
const DAY = 86400000, now = Date.now(), tday = Math.floor((now + 3 * 3600000) / DAY);
const START = (tday + 1) * DAY - 3 * 3600000 + 10 * 3600000 - now;   // yarın 10:00 TSİ
const R = { width, results: [], errors: [] };
const check = (n, ok, info) => { R.results.push({ n, ok: !!ok, info: ok ? undefined : info }); if (!ok) console.log('FAIL', n, String(JSON.stringify(info)).slice(0, 600)); };
const EG = JSON.parse(fs.readFileSync(path.join(__dirname, 'v29_egri.json'), 'utf8'));
const NEED = EG.need, KREF = EG.kref;
const need = (l) => (l >= 500 ? 0 : NEED[l]);
const CUM = [0, 0]; for (let l = 1; l < 500; l++) CUM[l + 1] = CUM[l] + need(l);
const scale = (x, lv) => Math.floor(x * need(lv) / (95 * lv));
const D = [[4, 1], [30, 1.25], [80, 1.5], [150, 1.8]];
const tier = (lv, i) => (D[i + 1] ? Math.min(lv, D[i + 1][0]) : lv);
const perKill = (lv, i) => Math.max(1, Math.floor(tier(lv, i) * 95 * 8 * Math.round(D[i][1] * 100) / (1000 * KREF[i])));
const v25Run = (lv, i) => Math.max(1, Math.floor(Math.max(1, Math.floor(tier(lv, i) * 95 * 0.8)) * D[i][1]));
// tavansız uygulama (oracle): toplam XP korunur
const total = (lv, xp) => CUM[lv] + xp;
function apply(lv, xp, add) { let L = lv, x = xp + add; while (L < 500 && x >= need(L)) { x -= need(L); L++; } if (L === 500) x = 0; return { lv: L, xp: x }; }

async function session(br, save, fn) {
  const c = await br.newContext({ viewport: { width, height: H }, hasTouch: true, isMobile: true });
  await c.addInitScript(([k, v]) => { try { if (!localStorage.getItem('__qaSeeded')) { localStorage.setItem(k, v); localStorage.setItem('__qaSeeded', '1'); } } catch (e) {} }, [K, JSON.stringify(save)]);
  const clk = { v: START };
  await c.addInitScript((v) => { window.__qaS = v; const n = Date.now.bind(Date); Date.now = () => n() + Number(window.__qaS || 0); }, START);
  const t = await c.newPage(); t.on('pageerror', (e) => R.errors.push(String(e)));
  const api = {
    t,
    async shift(ms) { clk.v += ms; await c.addInitScript((v) => { window.__qaS = v; }, clk.v); await t.evaluate((v) => { window.__qaS = v; }, clk.v); },
    // Gerçek saat test boyunca ilerler: hedef an = testin başlangıç anı + START + ms.
    async setAbs(msFromStart) { const real = await t.evaluate('Date.now()-Number(window.__qaS||0)'); await api.shift(now + START + msFromStart - real - clk.v); },
    async boot() {
      await t.goto('file://' + path.resolve(html));
      await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted", null, { timeout: 90000 });
      await t.locator('#km3114Start').tap(); await t.waitForFunction("state.mode==='game'"); await t.waitForTimeout(300);
      await api.settle();
    },
    async settle(keepOffer) {
      for (let i = 0; i < 40; i++) {
        await t.evaluate(() => { if (!$('km1105Go')) state.paused = false; km335CheckLevelRewards(); }); await t.waitForTimeout(120);
        if (await t.evaluate('km325RewardOpen')) { await t.locator('#km325RewardOk').tap(); continue; }
        if (!(await t.evaluate('km325RewardQueue.length'))) break;
      }
      if (!keepOffer) await t.evaluate(() => { if (!$('km1105Go')) closeModal(); });
    },
    async reload(keepOffer = true) { await t.goto('about:blank'); await api.boot(); await api.settle(keepOffer); },
    saved: () => t.evaluate((k) => JSON.parse(localStorage.getItem(k) || 'null'), K),
  };
  try { await fn(api); } finally { await c.close(); }
}
const S = (o) => ({ ...base, ...o });

const G = tday + 1;

(async () => {
  const br = await chromium.launch({ executablePath: process.env.CHROME || '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });

  // ---------------------------------------------------------------- 1: eğri + günlük sınır yok
  await session(br, S({ level: 19, xp: 0, cap106: null }), async (a) => {
    const { t } = a; await a.boot();
    const tab = await t.evaluate('({n1:km29Need(1),n200:km29Need(200),n201:km29Need(201),n499:km29Need(499),n500:km29Need(500),cum:KM29_CUM[500],k:KM29.kref})');
    check('1.0 oyundaki tablo = v29_egri.json', tab.n1 === 95 && tab.n200 === need(200) && tab.n201 === need(201) && tab.n499 === need(499) && tab.n500 === 0 && tab.cum === CUM[500] && JSON.stringify(tab.k) === JSON.stringify(KREF), tab);
    const c0 = await t.evaluate('km1106Cap(state)');
    check('1.1 sınır = Sv500 (günlük sınır yok), v=29', c0.cap === 500 && c0.v === 29, c0);
    const add = total(150, 1234) - total(19, 0);
    const r = await t.evaluate(`(()=>{const r=km3132Award(state,${add},'main');save(false,null,true);return {r,lv:state.level,xp:state.xp,bank:state.cap106.bank}})()`);
    check('1.2 tek günde Sv19→150: tamamı işlenir, banka yok', r.lv === 150 && r.xp === 1234 && r.bank === 0 && r.r.xp === add && !r.r.capped, r);
    await a.reload(false);
    const p = await t.evaluate('({lv:state.level,xp:state.xp,cap:state.cap106})');
    check('1.3 yeniden açılış: aynı seviye/XP, v=29 (çift ölçekleme yok)', p.lv === 150 && p.xp === 1234 && p.cap.v === 29, p);
    await a.shift(-2 * DAY);
    const back = await t.evaluate("(()=>{const b=state.level;const x=km3132Award(state,1000,'hunt');return {b,lv:state.level,x}})()");
    check('1.4 saat geri alınca av XP verilmez (saat koruması korunur), seviye düşmez', back.lv >= back.b && back.x.xp === 0, back);
    await a.shift(2 * DAY);
    await a.settle();
    await t.screenshot({ path: `${out}/xp-cubugu-${width}.jpg`, quality: 60 });
    const ui = await t.evaluate("({hud:($('km3168XP')||{}).textContent||'',lv:state.level,xp:state.xp})");
    check('1.5 HUD XP metni V29 ihtiyacını gösterir', ui.hud.includes('/' + need(ui.lv)), ui);
  });

  // ---------------------------------------------------------------- 2: normal av bütçesi yok
  await session(br, S({ level: 40, xp: 0, cap106: { born: tday - 10, bank: 0, v: 29 }, xp132: { day: G, lastAt: 1, budget: 2850, used: 2850 } }), async (a) => {
    const { t } = a; await a.boot();
    const r = await t.evaluate("(()=>{let g=0;for(let i=0;i<400;i++)g+=km3132Award(state,20,'hunt').xp;const d=km3132Ledger(state);return {g,lv:state.level,xp:state.xp,used:d.used,budget:d.budget}})()");
    const o = apply(40, 0, 8000);
    check('2.1 eski kayıttaki dolu av bütçesi (2850/2850) engellemez: 400×20 XP tamamı', r.g === 8000 && r.lv === o.lv && r.xp === o.xp, { r, o });
    check('2.2 av sayacı istatistik olarak sürer', r.used >= 8000 && r.budget === Number.MAX_SAFE_INTEGER, r);
  });

  // ---------------------------------------------------------------- 3: eski kayıt göçü
  await session(br, S({ level: 80, xp: 3000, cap106: { born: tday - 100, bank: 5000 } }), async (a) => {
    const { t } = a; await a.boot();
    const c = await t.evaluate('(()=>{km1106Lift();return {lv:state.level,xp:state.xp,cap:state.cap106}})()');
    const ex = Math.min(scale(3000, 80), need(80) - 1), eb = scale(5000, 80);
    check('3.1 V27 Sv80 kaydı: XP+banka bir kez ölçeklenir, banka seviyeye işlenir (toplam korunur), v=29',
      c.cap.v === 29 && c.cap.bank === 0 && total(c.lv, c.xp) === total(80, ex) + eb && c.lv >= 80, { c, ex, eb });
    await t.evaluate('save(false,null,true)'); await a.reload(false);
    const c2 = await t.evaluate('({lv:state.level,xp:state.xp})');
    check('3.2 ikinci açılış: yeniden ölçekleme yok', c2.lv === c.lv && c2.xp === c.xp, { c, c2 });
  });
  await session(br, S({ level: 499, xp: 0, cap106: { born: tday - 400, bank: 0, v: 29 } }), async (a) => {
    const { t } = a; await a.boot();
    const r = await t.evaluate("(()=>{const x=km3132Award(state,1e9,'main');const y=km3132Award(state,1000,'main');return {x,y,lv:state.level,xp:state.xp,peri:km3165San(state)}})()");
    check('3.3 499→500 (need(499)), XP 0, dönüşümsüz Peri XP almaz', r.lv === 500 && r.xp === 0 && r.x.xp === need(499) && r.y.xp === 0 && r.peri.lv === 0, r);
    const pn = await t.evaluate('[km3165Need(1),km3165Need(99),km3165Need(100)]');
    check('3.4 Peri ihtiyacı değişmedi (100 seviye korunur)', pn[0] === 47500 && pn[1] === 47500 + 950 * 98 && pn[2] === 0, pn);
  });

  // ---------------------------------------------------------------- 4: kurcalanmış kayıt
  await session(br, S({ level: 30, xp: 999999999, cap106: { born: tday + 50, bank: -5, v: 29 } }), async (a) => {
    const { t } = a; await a.boot();
    const c = await t.evaluate('({cap:state.cap106,xp:state.xp,lv:state.level})');
    check('4.1 aşırı XP need−1; negatif banka reddedilir', c.lv === 30 && c.cap.bank === 0 && c.xp === need(30) - 1, c);
    const neg = await t.evaluate('[km29Need(-5),km29Need("x"),km29Need(1e9),km29Scale(-10,30),km29Scale(1e6,0),km1106PerKill(KM3132_XPD,30,9)]');
    check('4.2 geçersiz girdi güvenli (zorluk dışı → Normal)', neg[0] === 95 && neg[1] === 95 && neg[2] === 0 && neg[3] === 0 && Number.isSafeInteger(neg[4]) && neg[5] === perKill(30, 0), neg);
  });

  // ---------------------------------------------------------------- 5: XP Zindanı öldürme başı (K_z), koşu tavanı yok
  await session(br, S({ level: 30, xp: 0, coins: 20000, autoBattle: false, cap106: { born: tday - 100, bank: 0, v: 29 } }), async (a) => {
    const { t } = a; await a.boot();
    const pts = [[30, 0], [30, 1], [80, 1], [80, 2], [150, 2], [200, 3], [500, 3]];
    const u = await t.evaluate(`(${JSON.stringify(pts)}).map(([l,i])=>km1106PerKill(KM3132_XPD,l,i))`);
    check('5.0 öldürme başı = floor(Lt·95·8·zXP%/(1000·K_z))', pts.every(([l, i], j) => u[j] === perKill(l, i)), { u, e: pts.map(([l, i]) => perKill(l, i)) });
    const typ = pts.map(([l, i]) => ({ l, i, run: KREF[i] * perKill(l, i), v25: v25Run(l, i) }));
    check('5.0b tipik zafer (K_z öldürme) ≈ V25 koşu ödülü (±%3)', typ.every((x) => Math.abs(x.run - x.v25) / x.v25 < 0.03), typ);
    const big = await t.evaluate('km1106RunPrize({def:KM3132_XPD,wave:30,startLevel:30},0)');
    let k30 = 0; for (let w = 1; w < 30; w++) k30 += Math.min(4, w + 1);
    check('5.0c koşu tavanı yok: 30. dalga (' + k30 + ' öldürme) = öldürme × değer', big === k30 * perKill(30, 0), { big, k30 });
    const ent = await t.evaluate('({daily:KM3132_XPD.daily,time:KM3132_XPD.time,diff:KM3132_DIFF.map(d=>[d.lv,d.hp,d.atk,d.xp])})');
    check('5.0d giriş hakkı/süre/zorluk V27 ile aynı', ent.daily === 2 && ent.time === 150 && JSON.stringify(ent.diff.map((d) => [d[0], d[3]])) === JSON.stringify(D), ent);
    await t.evaluate('km3132Detail(KM3132_XPD)'); await t.waitForTimeout(300);
    const dt = await t.evaluate('document.body.innerText');
    check('2.3 ayrıntı: "günlük sınır yok", eski "her gün +10" ve "/bütçe" yok', /günlük sınır yok/.test(dt) && !dt.includes('her gün +10') && !/Normal av XP\s*\n?\s*\d+\/\d+/.test(dt), { a: /günlük sınır yok/.test(dt), b: dt.includes('her gün +10'), c: (dt.match(/Normal av XP[^\n]*\n?[^\n]*/) || [''])[0], i: dt.indexOf('Seviye sınırı'), seg: dt.slice(dt.indexOf('Öldürme'), dt.indexOf('Öldürme') + 300) });
    check('5.0e ayrıntıda "' + perKill(30, 0) + ' XP · koşu tavanı yok"', dt.includes(perKill(30, 0) + ' XP · koşu tavanı yok'), dt.slice(0, 300));
    await t.screenshot({ path: `${out}/zindan-ayrinti-${width}.jpg`, quality: 60 });
    await t.evaluate('closeModal()');
    const ok = await t.evaluate('(async()=>!!(await km388Start(KM3132_XPD)))()');
    await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 });
    check('5.1 gerçek giriş', ok);
    for (let i = 0; i < 160; i++) {
      const k = await t.evaluate("(()=>{if(!km388Run||km388Run.status!=='active')return -1;state.paused=false;state.autoBattle=true;state.player.hp=state.player.maxHp;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return km1106Kills(km388Run)})()");
      if (k < 0 || k >= 14) break; await t.waitForTimeout(250);
    }
    await t.evaluate("(()=>{state.autoBattle=false;for(const e of state.enemies)e.attack=0;km388Run.left=0.3})()");
    await t.waitForFunction("!km388Run||km388Run.status!=='active'", null, { timeout: 30000 });
    await t.waitForTimeout(1500);
    const rw = await t.evaluate("({s:km388Run&&km388Run.status,r:km388Run&&km388Run.reward&&JSON.parse(JSON.stringify(km388Run.reward))})");
    check('5.2 süre sonu zafer: XP = öldürme × ' + perKill(30, 0), rw.s === 'won' && rw.r.kills >= 14 && rw.r.xp === rw.r.kills * perKill(30, 0), rw);
    await t.evaluate('km388Panel()'); await t.waitForTimeout(300);
    await t.screenshot({ path: `${out}/zindan-sonuc-${width}.jpg`, quality: 60 });
    await t.locator('#km388Exit, #km3132Exit').first().tap({ timeout: 8000 }); await t.waitForTimeout(800); await a.settle();
    const x1 = await t.evaluate('({lv:state.level,xp:state.xp})');
    const o = apply(30, 0, rw.r.xp);
    check('5.3 ödül V29 eğrisiyle işlendi', x1.lv === o.lv && x1.xp === o.xp, { x1, o });
  });

  // ---------------------------------------------------------------- 6: Sınav Mührü fiyatı V27 (bu komutta değişmez)
  await session(br, S({ level: 200, coins: 50000, cap106: { born: tday - 400, bank: 0, v: 29 } }), async (a) => {
    const { t } = a; await a.boot();
    const p = await t.evaluate('km1106Price(state)');
    check('6.1 mühür fiyatı V27: 40·Sv (Sv200 = 8000)', p === 8000, p);
  });

  await br.close();
  check('sayfa hatası yok', R.errors.length === 0, R.errors.slice(0, 3));
  R.summary = `${R.results.filter((x) => x.ok).length}/${R.results.length}`;
  fs.writeFileSync(`${out}/sonuc-${width}.json`, JSON.stringify(R, null, 1));
  console.log('SONUC', width, R.summary);
  process.exit(R.results.every((x) => x.ok) ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(2); });
