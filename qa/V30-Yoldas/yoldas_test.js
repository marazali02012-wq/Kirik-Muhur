// V30a yoldaş/kanat uzun gelişim — çalışma zamanı testi (Playwright). usage: node yoldas_test.js <html> <seed.json> <cikti_klasoru>
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [html, seed, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
(async () => {
  const br = await chromium.launch(); const fx = JSON.parse(fs.readFileSync(seed, 'utf8'));
  const c = await br.newContext({ viewport: { width: 360, height: 800 }, deviceScaleFactor: 1 });
  await c.addInitScript(([k, v]) => { if (!localStorage.getItem('__qaSeeded')) { localStorage.setItem(k, v); localStorage.setItem('__qaSeeded', '1') } }, [fx.key, typeof fx.save === 'string' ? fx.save : JSON.stringify(fx.save)]);
  const t = await c.newPage(); const errs = []; t.on('pageerror', e => errs.push(String(e))); t.on('console', m => { if (m.type() === 'error') errs.push('console:' + m.text()) });
  const boot = async () => { await t.goto('file://' + path.resolve(html)); await t.waitForFunction("typeof km328Booted!=='undefined'&&km328Booted", null, { timeout: 90000 }); await t.click('#km3114Start'); await t.waitForFunction("state.mode==='game'", null, { timeout: 60000 }); await t.waitForTimeout(800); };
  await boot();
  const R = [], ok = (id, pass, d) => { R.push({ id, pass: !!pass, d }); console.log((pass ? 'GEÇTİ ' : 'KALDI ') + id, JSON.stringify(d)) };
  // Y01 Sv1-9 V29d ile aynı
  const y1 = await t.evaluate(() => { const o = []; for (let l = 1; l <= 10; l++) { state.petLv = l; state.mountLv = l; const c = km334Cost('pet'); o.push({ l, c, dmg: km334PetDmg(), mul: +km334MountMul().toFixed(4), hp: km334MountHp({ hp: 1000 }) }) } return o });
  const sameOld = y1.every(r => (r.l === 10 || (r.c.gold === 40 * r.l && r.c.toz === 2 * r.l && r.c.ess === 0)) && Math.abs(r.mul - (1.55 + .03 * (r.l - 1))) < 1e-9 && r.hp === Math.round(1000 * .02 * (r.l - 1)));
  const lvl = await t.evaluate(() => state.level);
  ok('Y01 Sv1-9 maliyet/etki V29d ile aynı; Sv10 bonus aynı', sameOld && y1[9].dmg === Math.round((4 + lvl * 2) * 2.35), y1.slice(8));
  // Y02 açık tavan
  const y2 = await t.evaluate(() => { const L = state.level, o = {}; for (const v of [1, 30, 50, 60, 120, 250, 499, 500]) { state.level = v; o[v] = km30Cap() } state.level = L; return o });
  ok('Y02 tavan=clamp(Sv/5,10,100)', y2[1] === 10 && y2[50] === 10 && y2[60] === 12 && y2[120] === 24 && y2[250] === 50 && y2[499] === 99 && y2[500] === 100, y2);
  // Y03 evrim kapısı
  const y3 = await t.evaluate(() => { state.level = 500; state.petOpen = true; state.petLv = 10; state.coins = 1e7; state.materials = 1e6; state.mat29 = { pet_evo: 2 }; baseStats();
    const a = { can: km334CanUp('pet'), up: km334PetUp('pet'), lv: state.petLv };
    state.mat29 = { pet_evo: 3 }; const c0 = state.coins, m0 = state.materials; const up = km334PetUp('pet');
    return { a, up, lv: state.petLv, ess: km29MatSan(state.mat29).pet_evo, dg: c0 - state.coins, dm: m0 - state.materials } });
  ok('Y03 Sv10→11 kapısı 3 öz ister, 2 ile reddeder', !y3.a.can && !y3.a.up && y3.a.lv === 10 && y3.up && y3.lv === 11 && y3.ess === 0 && y3.dg === 800 && y3.dm === 21, y3);
  // Y04 karakter seviyesi tavanı
  const y4 = await t.evaluate(() => { state.level = 60; state.petLv = 12; state.mat29 = { pet_evo: 99 }; const r = { can: km334CanUp('pet'), up: km334PetUp('pet'), lv: state.petLv }; state.level = 65; r.can65 = km334CanUp('pet'); r.up65 = km334PetUp('pet'); r.lv65 = state.petLv; return r });
  ok('Y04 Sv60 tavan 12; Sv65 ile 13 açılır', !y4.can && !y4.up && y4.lv === 12 && y4.can65 && y4.up65 && y4.lv65 === 13, y4);
  // Y05 Sv<10 öz yerine toz kuralı korunur
  const y5 = await t.evaluate(() => { state.level = 100; state.mountOpen = true; state.mountLv = 4; state.mat29 = { mount_evo: 1 }; const m0 = state.materials; const up = km334PetUp('mount'); return { up, lv: state.mountLv, ess: km29MatSan(state.mat29).mount_evo, dm: m0 - state.materials } });
  ok('Y05 Sv<10: öz tozun yerine geçer (V29d kuralı)', y5.up && y5.lv === 5 && y5.ess === 0 && y5.dm === 0, y5);
  // Y06 kanat
  const y6 = await t.evaluate(() => { state.level = 500; const id = Object.keys(KM3134_W).find(k => km207WingReady(state, k)); if (!id) return { id: null };
    const d = km3134San(state.look134); d.wings[id] = 10; d.wing = id; state.look134 = d; state.mat29 = { wing_essence: 2 }; const r0 = km3134Change('wing', 'up', id), n0 = km3134San(state.look134).wings[id];
    state.mat29 = { wing_essence: 3 }; const r1 = km3134Change('wing', 'up', id), n1 = km3134San(state.look134).wings[id];
    const b100 = km30WBonus(100), b10 = km30WBonus(10); return { id, r0, n0, r1, n1, ess: km29MatSan(state.mat29).wing_essence, b10, b100, price50: km3134Price(id, 50) } });
  ok('Y06 kanat Sv10 kapısı + azalan bonus', y6.id && !y6.r0 && y6.n0 === 10 && y6.r1 && y6.n1 === 11 && y6.ess === 0 && y6.b10.atk === 20 && y6.b100.atk === 110 && y6.b100.def === 55 && y6.b100.hp === 440, y6);
  // Y07 kayıt gidiş-dönüş (>10 değerler korunur)
  await t.evaluate(() => { state.level = 500; state.petLv = 57; state.mountLv = 33; const d = km3134San(state.look134); const id = Object.keys(d.wings)[0]; if (id) d.wings[id] = 42; state.look134 = d; baseStats(); save(false, null, true) });
  await boot();
  const y7 = await t.evaluate(() => ({ pet: state.petLv, mount: state.mountLv, wings: km3134San(state.look134).wings, lv: state.level }));
  ok('Y07 kayıt/yeniden yükleme Sv57/33/42 korunur', y7.pet === 57 && y7.mount === 33 && Object.values(y7.wings).includes(42), y7);
  // Y08 arayüz
  const y8 = await t.evaluate(() => { km3129Comp('pet'); const lvTxt = document.querySelector('.km3129level')?.innerText, stars = document.querySelectorAll('.km3155stars span').length, lit = document.querySelectorAll('.km3155stars span.lit').length, btn = document.querySelector('#km3129Up small')?.innerText; return { lvTxt, stars, lit, btn } });
  await t.screenshot({ path: path.join(out, 'pet-sv57-360.png') });
  ok('Y08 pet ekranı: SEVİYE 57/100 · EVRE 6, 10 yıldız, 7 yanık', /57 \/ 100 · EVRE 6/.test(y8.lvTxt) && y8.stars === 10 && y8.lit === 7, y8);
  const y9 = await t.evaluate(() => { state.mountLv = 60; state.mat29 = { mount_evo: 1 }; km3129Comp('mount'); return { why: document.querySelector('.km3129why')?.innerText, btn: document.querySelector('#km3129Up small')?.innerText, dis: document.querySelector('#km3129Up')?.disabled } });
  await t.screenshot({ path: path.join(out, 'binek-kapi-360.png') });
  ok('Y09 binek Sv60 kapısı: 18 öz gerekir, düğme kapalı', /18/.test(y9.why) && /18 öz/.test(y9.btn) && y9.dis, y9);
  ok('Y10 sayfa hatası yok', errs.length === 0, errs.slice(0, 5));
  fs.writeFileSync(path.join(out, 'sonuc.json'), JSON.stringify({ html: path.basename(html), R, errs }, null, 1));
  await br.close(); process.exit(R.every(r => r.pass) ? 0 : 1);
})();
