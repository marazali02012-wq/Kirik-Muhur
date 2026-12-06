// V28 — XP eğrisi (KM28.need), günlük tavan tablosu, XP Zindanı koşu tavanı, mühür fiyat tavanı, eski kayıt göçü: gerçek oyun (Chromium).
// Beklenen değerler oyundan değil, v28_egri.json'dan bağımsız hesaplanır (oracle).
// Oyunun kendi fonksiyonları (km3132Award, km1106Lift, km388Start, km1106Buy, save/boot) ve gerçek düğmeler.
// Saat: Date.now kaydırılır (window.__qaS). Sentetik kısımlar: kayıttaki seviye/altın başlangıç değerleri ve
// düşman canını 1'e indirme (ölümcül vuruşu oyunun kendi otomatik savaşı yapar).
// usage: node test_v28.js <v28.html> <seed.json> <width> <outdir>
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
const EG = JSON.parse(fs.readFileSync(path.join(__dirname, 'v28_egri.json'), 'utf8'));
const NEED = EG.need, CAPT = Array.from({ length: 399 }, (_, i) => EG.cap[String(i + 1)]);
const need = (l) => (l >= 500 ? 0 : NEED[l]);
const bankMax = (lv) => { let s = 0; for (let l = lv; l < lv + 10 && l < 500; l++) s += need(l); return s; };
const capOn = (d) => (d > 399 ? 500 : CAPT[Math.max(1, d) - 1]);
const dayFor = (lv) => { const i = CAPT.findIndex((c) => c >= lv); return i < 0 ? 399 : i + 1; };
const scale = (x, lv) => Math.floor(x * need(lv) / (95 * lv));
const prize = (lv, i) => { const D = [[4, 1], [30, 1.25], [80, 1.5], [150, 1.8]]; const t = D[i + 1] ? Math.min(lv, D[i + 1][0]) : lv; return Math.max(1, Math.floor(Math.max(1, Math.floor(t * 95 * 0.8)) * D[i][1])); };
// km1106Apply'ın bağımsız kopyası (oracle)
function apply(w, add, cap) { let L = w.lv, x = w.xp + add + w.bank, bank = 0; while (L < 500 && L < cap && x >= need(L)) { x -= need(L); L++; }
  if (L === 500) x = 0; else if (x >= need(L)) { bank = Math.min(x - (need(L) - 1), bankMax(L)); x = need(L) - 1; } return { lv: L, xp: x, bank }; }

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

const G = tday + 1;   // oyun günü (yarın 10:00 TSİ)

(async () => {
  const br = await chromium.launch({ executablePath: process.env.CHROME || '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });

  // ---------------------------------------------------------------- 1: yeni eğri + tavan tablosu + banka + gün geçişi
  await session(br, S({ level: 19, xp: 0, cap106: null }), async (a) => {
    const { t } = a; await a.boot();
    const tab = await t.evaluate('({n1:km28Need(1),n50:km28Need(50),n200:km28Need(200),n499:km28Need(499),n500:km28Need(500),c1:KM28.cap[0],len:KM28.need.length,cum:KM28_CUM[500]})');
    let cum = 0; for (let l = 1; l < 500; l++) cum += need(l);
    check('1.0 oyundaki tablo = v28_egri.json (Sv1 95, Sv500 0, toplam)', tab.n1 === 95 && tab.n50 === need(50) && tab.n200 === need(200) && tab.n499 === need(499) && tab.n500 === 0 && tab.cum === cum && tab.c1 === capOn(1), { tab, cum });
    const c0 = await t.evaluate('km1106Cap(state)');
    check('1.1 yeni karakter: doğum = bugün, sınır gün1 = Sv' + capOn(1), c0.cap === capOn(1) && c0.born === G && c0.v === 28, c0);
    const r = await t.evaluate("(()=>{const r=km3132Award(state,10000000,'main');save(false,null,true);return {r,lv:state.level,xp:state.xp,cap:state.cap106}})()");
    const e = apply({ lv: 19, xp: 0, bank: 0 }, need(19) + need(20) - 1 + bankMax(20), capOn(1));
    check('1.2 Sv19→20: XP = need(20)−1, banka = 10 seviye (yeni eğri)', r.lv === 20 && r.xp === need(20) - 1 && r.cap.bank === bankMax(20) && e.lv === 20, { r, e });
    check('1.3 verilen XP yalnız sığan kadar', r.r.xp === need(19) + need(20) - 1 + bankMax(20), r.r);
    await a.reload(false);
    const p = await t.evaluate('({lv:state.level,xp:state.xp,cap:state.cap106})');
    check('1.4 yeniden açılış: XP, banka, doğum, v=28 korunur (çift ölçekleme yok)', p.lv === 20 && p.xp === need(20) - 1 && p.cap.bank === bankMax(20) && p.cap.born === c0.born && p.cap.v === 28, p);
    const sv0 = await a.saved();
    check('1.4b diskteki kayıt v=28 taşır', sv0.cap106 && sv0.cap106.v === 28, sv0.cap106);
    await a.setAbs(14 * 3600000 - 1000);
    const l5 = await t.evaluate('(()=>{const r=km1106Lift();return {r,lv:state.level}})()');
    check('1.5 23:59:59 sınır açılmaz', l5.r === false && l5.lv === 20, l5);
    // Gün geçişleri: her gün oracle ile aynı seviye/XP/banka
    let w = { lv: 20, xp: need(20) - 1, bank: bankMax(20) }, days = [];
    for (let d = 2; d <= 4; d++) {
      await a.setAbs((d - 1) * DAY + 14 * 3600000 + 1000 - DAY);
      const g = await t.evaluate('(()=>{km1106Lift();return {lv:state.level,xp:state.xp,bank:state.cap106.bank,cap:km1106Cap(state).cap}})()');
      w = apply({ ...w, xp: w.xp }, 0, capOn(d)); days.push({ d, g, o: w, cap: capOn(d) });
    }
    check('1.6 gün 2–4: açılış oracle ile aynı (seviye, XP, banka, sınır)', days.every((x) => x.g.lv === x.o.lv && x.g.xp === x.o.xp && x.g.bank === x.o.bank && x.g.cap === x.cap), days);
    const sv = await a.saved();
    check('1.7 açılan seviye diske yazıldı', sv.level === w.lv && sv.cap106.bank === w.bank, { lv: sv.level, cap: sv.cap106 });
    await a.shift(-2 * DAY);
    const back = await t.evaluate("(()=>{const before=state.level;km3132Award(state,100000,'main');return {before,lv:state.level}})()");
    check('1.8 saat geri alınınca seviye düşmez/artmaz', back.lv === w.lv && back.before === w.lv, back);
    await a.shift(2 * DAY + 30 * DAY);
    const jump = await t.evaluate('km1106Cap(state).cap');
    check('1.9 gün 34 sınırı = tablo (Sv' + capOn(34) + ')', jump === capOn(34), { jump, exp: capOn(34) });
    await t.evaluate('km1106Lift()'); await a.settle();
    await t.screenshot({ path: `${out}/xp-cubugu-${width}.jpg`, quality: 60 });
    const ui = await t.evaluate("({hud:($('km3168XP')||{}).textContent||'',lv:state.level,xp:state.xp})");
    check('1.10 HUD XP metni yeni ihtiyacı gösterir', ui.hud.includes('/' + need(ui.lv)), ui);
  });

  // ---------------------------------------------------------------- 2: eski kayıt göçü (seviye korunur, XP/banka bir kez ölçeklenir)
  await session(br, S({ level: 80, xp: 3000, cap106: { born: tday - 100, bank: 5000 } }), async (a) => {
    const { t } = a; await a.boot();
    const c = await t.evaluate('({lv:state.level,xp:state.xp,cap:state.cap106})');
    const ex = Math.min(scale(3000, 80), need(80) - 1), eb = Math.min(scale(5000, 80), bankMax(80));
    check('2.1 V27 Sv80 kaydı: seviye 80, XP ve banka need oranıyla ölçeklenir, v=28', c.lv === 80 && c.xp === ex && c.cap.bank === eb && c.cap.v === 28 && c.cap.born === tday - 100, { c, ex, eb });
    await t.evaluate('save(false,null,true)'); await a.reload(false);
    const c2 = await t.evaluate('({lv:state.level,xp:state.xp,bank:state.cap106.bank})');
    check('2.2 ikinci açılış: yeniden ölçekleme yok', c2.lv === 80 && c2.xp === ex && c2.bank === eb, c2);
  });
  await session(br, S({ level: 80, xp: 100, cap106: null }), async (a) => {
    const { t } = a; await a.boot();
    const c = await t.evaluate('({cap:km1106Cap(state),lv:state.level})');
    check('2.3 doğum günü olmayan eski Sv80: seviye korunur, doğum = tablodan (sınır ≥ 80)', c.lv === 80 && c.cap.born === G - (dayFor(80) - 1) && c.cap.cap === capOn(dayFor(80)) && c.cap.cap >= 80, { c, d: dayFor(80) });
  });
  await session(br, S({ level: 300, xp: 0, cap106: { born: G, bank: 0, v: 28 } }), async (a) => {
    const { t } = a; await a.boot();
    const r = await t.evaluate("(()=>{const x=km3132Award(state,100000000,'main');return {x,lv:state.level,xp:state.xp,bank:state.cap106.bank,cap:km1106Cap(state).cap}})()");
    check('2.4 sınırın üstündeki eski Sv300: seviye düşmez/artmaz, XP need−1, banka dolu', r.lv === 300 && r.cap === capOn(1) && r.xp === need(300) - 1 && r.bank === bankMax(300) && r.x.xp === need(300) - 1 + bankMax(300), r);
  });
  await session(br, S({ level: 499, xp: 0, cap106: { born: tday - 400, bank: 0, v: 28 } }), async (a) => {
    const { t } = a; await a.boot();
    const r = await t.evaluate("(()=>{const x=km3132Award(state,10000000,'main');const y=km3132Award(state,1000,'main');return {x,y,lv:state.level,xp:state.xp,peri:km3165San(state)}})()");
    check('2.5 499→500 (need(499)), XP 0, dönüşümsüz Peri XP almaz', r.lv === 500 && r.xp === 0 && r.x.xp === need(499) && r.y.xp === 0 && r.peri.lv === 0, r);
    const pn = await t.evaluate('[km3165Need(1),km3165Need(99),km3165Need(100)]');
    check('2.6 Peri ihtiyacı değişmedi (P1 47500, P99 140600, P100 tavan 0)', pn[0] === 47500 && pn[1] === 47500 + 950 * 98 && pn[2] === 0, pn);
  });

  // ---------------------------------------------------------------- 4: kurcalanmış kayıt
  await session(br, S({ level: 30, xp: 999999999, cap106: { born: tday + 50, bank: -5, v: 28 } }), async (a) => {
    const { t } = a; await a.boot();
    const c = await t.evaluate('({cap:state.cap106,xp:state.xp})');
    check('4.1 gelecek doğum/negatif banka reddedilir; aşırı XP need−1', c.cap.born <= G + 1 && c.cap.bank === 0 && c.xp === need(30) - 1, c);
    const huge = await t.evaluate('km1106San({born:' + (tday - 3) + ',bank:1e12,v:28},{level:30})');
    check('4.2 aşırı banka tavana kırpılır', huge.bank === bankMax(30), huge);
    const frac = await t.evaluate('km1106San({born:1.5,bank:"9"},{level:30})');
    check('4.3 tam sayı olmayan alanlar reddedilir', Number.isSafeInteger(frac.born) && frac.born !== 1.5 && frac.bank === 0, frac);
    const neg = await t.evaluate('[km28Need(-5),km28Need("x"),km28Need(1e9),km28Scale(-10,30),km28Scale(1e6,0)]');
    check('4.4 geçersiz girdi: need/ölçek güvenli', neg[0] === 95 && neg[1] === 95 && neg[2] === 0 && neg[3] === 0 && Number.isSafeInteger(neg[4]) && neg[4] >= 0, neg);
  });

  // ---------------------------------------------------------------- 3: XP Zindanı koşu tavanı
  await session(br, S({ level: 30, xp: 0, coins: 20000, autoBattle: false, cap106: { born: tday - 100, bank: 0, v: 28 } }), async (a) => {
    const { t } = a; await a.boot();
    const u = await t.evaluate('({p0:km1106PerKill(KM3132_XPD,30,0),c0:km3132DiffPrize(KM3132_XPD,30,0),p3:km1106PerKill(KM3132_XPD,200,3),c3:km3132DiffPrize(KM3132_XPD,200,3),p2:km1106PerKill(KM3132_XPD,400,2),c2:km3132DiffPrize(KM3132_XPD,400,2),big:km1106RunPrize({def:KM3132_XPD,wave:30,startLevel:30},0),few:km1106RunPrize({def:KM3132_XPD,wave:3,startLevel:30},0)})');
    check('3.0 tavan = zafer ödülü, öldürme başına tavan/40 (Sv30 N, Sv200 Cehennem, Sv400 Kâbus)',
      u.c0 === prize(30, 0) && u.p0 === Math.floor(prize(30, 0) / 40) && u.c3 === prize(200, 3) && u.p3 === Math.floor(prize(200, 3) / 40) && u.c2 === prize(400, 2) && u.p2 === Math.floor(prize(400, 2) / 40), u);
    check('3.0b 113 öldürme → tavan; 5 öldürme → 5×öldürme başına', u.big === prize(30, 0) && u.few === 5 * u.p0, u);
    await t.evaluate('km3132Detail(KM3132_XPD)'); await t.waitForTimeout(300);
    const dt = await t.evaluate("document.body.innerText");
    check('3.0c ayrıntıda "koşu tavanı ' + prize(30, 0) + ' XP (40 öldürme)"', dt.includes('koşu tavanı ' + prize(30, 0) + ' XP (40 öldürme)') && dt.includes(Math.floor(prize(30, 0) / 40) + ' XP'), dt.slice(0, 200));
    const capTxt = await t.evaluate("(()=>{const c=km1106Cap(state);return {cap:c.cap,born:c.born}})()");
    check('3.0d sınır satırı tablo ile: "Sv ' + '<bugün> · yarın Sv <yarın>", eski "her gün +10" yok',
      !dt.includes('her gün +10') && dt.includes('Sv ' + capTxt.cap) && (capTxt.cap >= 500 || dt.includes('yarın Sv ' + capOn(G + 1 - capTxt.born + 1))), { capTxt, exp: capOn(G + 1 - capTxt.born + 1) });
    await t.screenshot({ path: `${out}/zindan-ayrinti-${width}.jpg`, quality: 60 });
    await t.evaluate('closeModal()');
    const xp0 = await t.evaluate('({lv:state.level,xp:state.xp})');
    const ok = await t.evaluate('(async()=>!!(await km388Start(KM3132_XPD)))()');
    await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 });
    check('3.1 gerçek giriş', ok);
    for (let i = 0; i < 160; i++) {
      const k = await t.evaluate("(()=>{if(!km388Run||km388Run.status!=='active')return -1;state.paused=false;state.autoBattle=true;state.player.hp=state.player.maxHp;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return km1106Kills(km388Run)})()");
      if (k < 0 || k >= 14) break; await t.waitForTimeout(250);
    }
    await t.evaluate("(()=>{state.autoBattle=false;for(const e of state.enemies)e.attack=0;km388Run.left=0.3})()");
    await t.waitForFunction("!km388Run||km388Run.status!=='active'", null, { timeout: 30000 });
    await t.waitForTimeout(1500);
    const rw = await t.evaluate("({s:km388Run&&km388Run.status,r:km388Run&&km388Run.reward&&JSON.parse(JSON.stringify(km388Run.reward))})");
    check('3.2 süre sonu zafer: XP = min(tavan, öldürme × ' + Math.floor(prize(30, 0) / 40) + ')', rw.s === 'won' && rw.r.kills >= 14 && rw.r.xp === Math.min(prize(30, 0), rw.r.kills * Math.floor(prize(30, 0) / 40)), rw);
    await t.evaluate('km388Panel()'); await t.waitForTimeout(300);
    await t.locator('#km388Exit, #km3132Exit').first().tap({ timeout: 8000 }); await t.waitForTimeout(800); await a.settle();
    const x1 = await t.evaluate('({lv:state.level,xp:state.xp})');
    const o = apply({ lv: 30, xp: 0, bank: 0 }, rw.r.xp, 500);
    check('3.3 ödül oyuncuya yeni eğriyle işlendi', x1.lv === o.lv && x1.xp === o.xp && (x1.lv > xp0.lv || x1.xp > xp0.xp), { x1, o });
  });
  await session(br, S({ level: 30, xp: 0, autoBattle: false, cap106: { born: G - 1, bank: 0, v: 28 } }), async (a) => {
    const { t } = a; await a.boot();
    // sınırın üstünde (gün 2 sınırı < 30), banka dolu, XP need−101: yalnız 100 XP sığar
    await t.evaluate(`(()=>{state.xp=${need(30) - 101};state.cap106={born:${G - 1},bank:${bankMax(30)},v:28}})()`);
    await t.evaluate('(async()=>!!(await km388Start(KM3132_XPD)))()');
    await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 });
    for (let i = 0; i < 40; i++) {
      const k = await t.evaluate("(()=>{if(!km388Run||km388Run.status!=='active')return -1;state.paused=false;state.autoBattle=true;state.player.hp=state.player.maxHp;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return km1106Kills(km388Run)})()");
      if (k < 0 || k >= 5) break; await t.waitForTimeout(250);
    }
    await t.evaluate("(()=>{state.autoBattle=false;for(const e of state.enemies)e.attack=0;km388Run.left=0.3})()");
    await t.waitForFunction("!km388Run||km388Run.status!=='active'", null, { timeout: 30000 });
    await t.waitForTimeout(600);
    const r = await t.evaluate("({s:km388Run&&km388Run.status,r:km388Run&&JSON.parse(JSON.stringify(km388Run.reward||{}))})");
    await t.evaluate('km388Panel()'); await t.waitForTimeout(300);
    const txt = await t.evaluate("document.body.innerText");
    await t.locator('#km388Exit, #km3132Exit').first().tap({ timeout: 8000 }); await t.waitForTimeout(800); await a.settle();
    const w = await t.evaluate("({lv:state.level,xp:state.xp,bank:state.cap106.bank})");
    check('3.4 sınırda zafer: yalnız 100 XP, capped, "sınırda birikti", Sv30 XP need−1 banka dolu',
      r.s === 'won' && r.r.xp === 100 && r.r.capped === true && /sınırda birikti/.test(txt) && w.lv === 30 && w.xp === need(30) - 1 && w.bank === bankMax(30), { r, w });
  });

  // ---------------------------------------------------------------- 5: Sınav Mührü fiyat tavanı
  await session(br, S({ level: 30, coins: 5000, cap106: { born: tday - 100, bank: 0, v: 28 } }), async (a) => {
    const { t } = a; await a.boot();
    await t.evaluate('km3132Detail(KM3132_XPD)'); await t.waitForTimeout(300);
    const btn = t.locator('#km1106Buy');
    const b0 = { n: await btn.count(), txt: await btn.innerText().catch(() => ''), box: await btn.boundingBox().catch(() => null) };
    check('5.1 Sv30 fiyat değişmedi: 1200, ≥44 px', b0.n === 1 && /1200 altın/.test(b0.txt) && b0.box && b0.box.height >= 44, b0);
    const c0 = await t.evaluate('state.coins'); await btn.tap(); await t.waitForTimeout(400);
    const c1 = await t.evaluate('({c:state.coins,p:km1106Price(state)})');
    check('5.2 1. alım −1200, 2. fiyat 2400', c0 - c1.c === 1200 && c1.p === 2400, { c0, c1 });
  });
  const prices = [];
  for (const lv of [100, 150, 151, 200, 450]) {
    await session(br, S({ level: lv, coins: 50000, cap106: { born: tday - 400, bank: 0, v: 28 } }), async (a) => {
      const { t } = a; await a.boot();
      const p1 = await t.evaluate('km1106Price(state)'); const r = await t.evaluate('km1106Buy()'); const p2 = await t.evaluate('km1106Price(state)');
      prices.push({ lv, p1, r: r.price, p2, e1: Math.min(40 * lv, 6000), e2: 2 * Math.min(40 * lv, 6000) });
    });
  }
  check('5.3 fiyat k·min(40·Sv, 6000): Sv100 4000/8000, Sv150 6000/12000, Sv151+ 6000/12000', prices.every((x) => x.p1 === x.e1 && x.r === x.e1 && x.p2 === x.e2), prices);

  await br.close();
  check('sayfa hatası yok', R.errors.length === 0, R.errors.slice(0, 3));
  R.summary = `${R.results.filter((x) => x.ok).length}/${R.results.length}`;
  fs.writeFileSync(`${out}/sonuc-${width}.json`, JSON.stringify(R, null, 1));
  console.log('SONUC', width, R.summary);
  process.exit(R.results.every((x) => x.ok) ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(2); });
