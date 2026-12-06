// E04 ölçüm: gerçek V26 oyununda doğal otomatik av. Seviye ve bölge başına gerçek zamanlı süre boyunca
// öldürme, altın, XP ve ruh tozu sayılır. Sentetik olan tek şey kayıttaki seviyenin ayarlanmasıdır.
// usage: node olcum_av.js <v26.html> <seed.json> <saniye> <out.json>
'use strict';
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [html, seedPath, secS, out] = process.argv.slice(2);
const SEC = +secS || 90;
const fx = JSON.parse(fs.readFileSync(seedPath, 'utf8')); const K = fx.key;
const save = typeof fx.save === 'string' ? JSON.parse(fx.save) : fx.save;
(async () => {
  const br = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });
  const c = await br.newContext({ viewport: { width: 360, height: 800 }, hasTouch: true, isMobile: true });
  await c.addInitScript(([k, v]) => { if (!localStorage.getItem('__qaSeeded')) { localStorage.setItem(k, v); localStorage.setItem('__qaSeeded', '1'); } }, [K, JSON.stringify(save)]);
  const t = await c.newPage(); const errors = []; t.on('pageerror', (e) => errors.push(String(e)));
  await t.goto('file://' + path.resolve(html));
  await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted", null, { timeout: 120000 });
  await t.locator('#km3114Start').tap(); await t.waitForFunction("state.mode==='game'");
  await t.evaluate(() => { window.__k = []; const o = killEnemy; window.killEnemy = killEnemy = function (e) { const r = o.apply(this, arguments); try { window.__k.push(e.type); } catch (x) {} return r; }; });
  // V26 testindeki settle: seviye ödülü kuyruğunu gerçek "Tamam" düğmesiyle boşaltır, sonra modalı kapatır.
  const settle = async () => { for (let i = 0; i < 60; i++) {
    await t.evaluate(() => { state.paused = false; km335CheckLevelRewards(); }); await t.waitForTimeout(100);
    if (await t.evaluate('km325RewardOpen')) { await t.locator('#km325RewardOk').tap(); continue; }
    if (!(await t.evaluate('km325RewardQueue.length'))) break; }
    await t.evaluate(() => { closeModal(); state.paused = false; }); };
  const rows = [];
  for (const lv of [20, 60, 150, 300, 480]) for (const z of ['forest', 'ashpass']) {
    await t.evaluate(([lv, z]) => {
      closeModal(); km3156Suspend && km3156Suspend(); state.level = lv; state.xp = 0; state.cap106 = { born: km3101Day(Date.now()) - 60, bank: 0 };
      state.xp132 = null; baseStats(); state.player.hp = state.player.maxHp; state.player.mp = state.player.maxMp;
      state.missionIndex = KM323_STORY.length; state.questPhase = 'ready'; state.questDaily = { day: km3101Day(Date.now()), used: 0 };
      const g = KM326_GATES[z][0]; enterZone(z, g.ax, g.ay); state.paused = false; state.autoPath = false; state.autoBattle = true; km3156Suspend && km3156Suspend(false);
      // km3130Auto ile aynı yeniden doldurma kuralı: canlı (hikâye dışı) düşman kalmayınca, 2 sn bekleme ile bölge yeniden dolar.
      clearInterval(window.__iv); window.__iv = setInterval(() => { if (state.zone !== z || state.mode !== 'game') return;
        const live = state.enemies.filter((e) => !e.dead && !KM326_CREATURES[e.type]?.story);
        if (!live.length && state.navDelay <= 0) { state.enemies = enemiesFor(z); state.navDelay = 2; state.targetId = null; }
        state.autoPath = false; state.autoBattle = true; }, 250);
      window.__k = []; window.__s = { coins: state.coins, xp: state.xp, lv: state.level, mat: state.materials, t: performance.now(), deaths: 0, hp0: state.player.maxHp };
    }, [lv, z]);
    await settle();
    await t.evaluate(() => { state.manual156 = false; window.__s.coins = state.coins; window.__s.mat = state.materials; window.__s.t = performance.now(); window.__k = []; });
    let deaths = 0;
    for (let s = 0; s < SEC; s += 5) {
      await t.waitForTimeout(5000);
      deaths += await t.evaluate(() => { let d = 0; if (state.player.hp <= 0 || state.mode === 'dead') { d = 1; state.mode = 'game'; state.player.hp = state.player.maxHp; } return d; }); await settle();
    }
    const r = await t.evaluate(() => { const s = window.__s, need = (l) => 95 * l; let xp = state.xp - s.xp; for (let l = s.lv; l < state.level; l++) xp += need(l);
      return { zone: state.zone, kills: window.__k.length, types: window.__k.reduce((m, k) => (m[k] = (m[k] || 0) + 1, m), {}), coins: state.coins - s.coins, xp, mat: state.materials - s.mat, sec: (performance.now() - s.t) / 1000, lvEnd: state.level }; });
    r.lv = lv; r.deaths = deaths; r.killsPerMin = +(r.kills / r.sec * 60).toFixed(2); r.coinsPerMin = +(r.coins / r.sec * 60).toFixed(1);
    rows.push(r); console.log(JSON.stringify(r));
  }
  fs.writeFileSync(out, JSON.stringify({ html: path.basename(html), sec: SEC, rows, errors }, null, 1));
  await br.close();
})();
