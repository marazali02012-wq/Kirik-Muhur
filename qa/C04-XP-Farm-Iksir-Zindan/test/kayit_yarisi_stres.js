// KÖK NEDEN (O-C03-T1): kayıt → anında yeniden yükleme döngüsü + açılış anı tanılaması.
// Sayfa açılmadan (addInitScript, oyun betiklerinden önce) localStorage ve IndexedDB kopyasının savedAt / tur değeri okunur.
// Kullanım: node kayit_yarisi_stres.js <html> <seed.json> <genislik> <dongu> <cikti.json> [fail]  (yük altında birkaç kopya paralel çalıştırılır)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [html, seed, wArg, nArg, out, mode] = process.argv.slice(2); const FAIL = mode === 'fail'; const W = +wArg || 320, N = +nArg || 12;
(async () => {
  const br = await chromium.launch(); const fx = JSON.parse(fs.readFileSync(seed, 'utf8'));
  const c = await br.newContext({ viewport: { width: W, height: 640 }, deviceScaleFactor: 1, hasTouch: true });
  await c.addInitScript(([k, v]) => { if (!localStorage.getItem('__qaSeeded')) { localStorage.setItem(k, v); localStorage.setItem('__qaSeeded', '1'); } }, [fx.key, typeof fx.save === 'string' ? fx.save : JSON.stringify(fx.save)]);
  await c.addInitScript((k) => { try { const v = JSON.parse(localStorage.getItem(k) || 'null'); window.__boot0 = { lsAt: v && v.savedAt, lsI: v && v.eco303 && v.eco303.d20 && v.eco303.d20.i, fresh: localStorage.getItem('kirikMuhurV324Fresh'), keys: Object.keys(localStorage) }; } catch (e) { window.__boot0 = { err: String(e) }; }
    indexedDB.databases().then(list => { if (!list.some(d => d.name === 'kirikMuhurKayit')) { window.__boot0.idb = 'yok'; return; } const rq = indexedDB.open('kirikMuhurKayit'); rq.onsuccess = () => { try { const db = rq.result; const g = db.transaction('kayit', 'readonly').objectStore('kayit').get(k); g.onsuccess = () => { const v = g.result ? JSON.parse(g.result) : null; window.__boot0.idbAt = v && v.savedAt; window.__boot0.idbI = v && v.eco303 && v.eco303.d20 && v.eco303.d20.i; db.close(); }; } catch (e) { window.__boot0.idbErr = String(e); } }; }).catch(e => { window.__boot0.idbErr = String(e); }); }, fx.key);
  const t = await c.newPage(); const errs = []; t.on('pageerror', e => errs.push(String(e)));
  const boot = async () => { await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted", null, { timeout: 120000 }); await t.click('#km3114Start'); await t.waitForFunction("state.mode==='game'", null, { timeout: 60000 }); await t.waitForTimeout(300); };
  await t.goto('file://' + path.resolve(html)); await boot();
  await t.evaluate(() => { state.level = 30; baseStats(); state.eco303 = null; kmC03.roll(state); save(false, null, true); });
  const rows = [];
  for (let k = 0; k < N; k++) {
    if (FAIL) await t.evaluate(() => { const e = kmC03.roll(state); e.d20.p = kmC03.KMC03.kinds[e.d20.list[e.d20.i]].goal; const o = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new Error('dolu'); }; try { kmC03.turn(); } finally { Storage.prototype.setItem = o; } });
    const pre = await t.evaluate((key) => { const e = kmC03.roll(state); e.d20.p = kmC03.KMC03.kinds[e.d20.list[e.d20.i]].goal; const r = kmC03.turn(); const ls = JSON.parse(localStorage.getItem(key)); return { ok: r.ok, i: state.eco303.d20.i, lsI: ls.eco303?.d20?.i, lsAt: ls.savedAt }; }, fx.key);
    if (k % 3 === 2) await t.waitForTimeout(0); else await t.waitForTimeout(200);   // bazı döngülerde IndexedDB yazımı bitmeden yeniden yükle
    await t.reload(); await boot();
    const post = await t.evaluate(async (key) => { const ls = JSON.parse(localStorage.getItem(key)); let idb = null; try { const r = await km328ReadIdb(); const v = r && r.value ? JSON.parse(r.value) : null; idb = v ? { at: v.savedAt, i: v.eco303?.d20?.i } : r; } catch (e) { idb = String(e); } return { boot0: window.__boot0, i: kmC03.san(state.eco303).d20.i, fromIdb: km328FromIdb, lsAt: ls.savedAt, lsI: ls.eco303?.d20?.i, idb }; }, fx.key);
    rows.push({ k, pre, post, ok: post.i === pre.i }); console.log(JSON.stringify(rows[rows.length - 1]));
  }
  const bad = rows.filter(r => !r.ok).length; fs.writeFileSync(out, JSON.stringify({ W, N, bad, errs, rows }, null, 1)); console.log('KAYIP', bad, '/', N, 'hata', errs.length); await br.close();
})().catch(e => { console.error(e); process.exit(2); });
