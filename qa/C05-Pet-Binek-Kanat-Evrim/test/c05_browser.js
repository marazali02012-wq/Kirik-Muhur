// C05 gerçek Chromium testi. Kullanım: node c05_browser.js <html> <seed.json> <cikti> <genislik> [base]
// "base" modu: C04 tabanında (C05 yamasız) aynı beklentileri ölçer → RED kanıtı.
// Etkiler oyunun gerçek yollarından ölçülür: tick() içindeki pet saldırısı, baseStats() (binek hızı/canı, kanat istatistiği),
// deal() boss vuruşu (km215Damage, kritik kapalı), km334PetUp evrim kapısı. Seviye/kanat durumları fikstürdür ve öyle işaretlidir.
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
  ok('H01 C05 modülü yüklü; açılışta hata yok; kayda yeni alan eklenmez', await ev("!!window.kmC05&&!!document.getElementById('km-c05')&&!Object.keys(JSON.parse(save(false,null,true))).some(k=>/c05|505|skill5/i.test(k))") === true && errs.length === 0, { errs: errs.slice(0, 3) });
  // fikstür: ileri seviye kahraman, pet ve binek açık
  await ev(() => { state.level = 460; state.petOpen = true; state.pet = true; state.mountOpen = true; state.mount = true; state.coins = 1e7; state.materials = 1e6; baseStats(); save(false, null, true); });

  // ---- H02 pet hasarı ve aralığı (gerçek km334PetDmg / km334PetCd; taban formülü motorun kendisi) ----
  const h2 = await ev(() => { const o = []; for (const l of [10, 11, 30, 31, 51, 71, 91, 100]) { state.petLv = l; const st = Math.floor((l - 1) / 10) + 1, base = Math.round((4 + state.level * 2) * km30PetMul(l)), cdb = Math.max(2.3, 3.4 - .12 * (l - 1));
      const mul = (st >= 2 ? 1.05 : 1) * (st >= 6 ? 1.08 : 1) * (st >= 10 ? 1.10 : 1), red = (st >= 4 ? .1 : 0) + (st >= 8 ? .1 : 0);
      o.push({ l, st, dmg: km334PetDmg(), exp: Math.round(base * mul), cd: km334PetCd(), cdExp: red ? Math.max(2, Math.round((cdb - red) * 100) / 100) : cdb }); } return o; });
  ok('H02 Ruh Tilkisi: Evre 2/6/10 hasar ×1,05/×1,08/×1,10 (bileşik), Evre 4/8 aralık −0,1 sn (taban 2,0); Sv10 ve altı değişmez', Array.isArray(h2) && h2.every(x => x.dmg === x.exp && x.cd === x.cdExp) && h2[0].dmg === Math.round((4 + 460 * 2) * 2.35), h2);

  // ---- H03 gerçek pet saldırısı: tick() ----
  const petHit = async (l) => ev((l) => { state.petLv = l; state.paused = false; const p = state.player; const z = Object.keys(KM326_SPAWNS).find(z => enemiesFor(z).some(e => !e.boss && !KM326_CREATURES[e.type]?.story)); state.enemies = enemiesFor(z).filter(e => !e.boss && !KM326_CREATURES[e.type]?.story).slice(0, 1); const e = state.enemies[0]; if (!e) return { err: 'düşman yok' };
    e.x = p.x + 40; e.y = p.y; e.hp = e.maxHp = 1e9; e.dead = false; e.boss = false; state.petTimer = 0; state.petHits = 0; const h0 = e.hp; tick(0.016); return { lost: h0 - e.hp, exp: km334PetDmg(), timer: Math.round(state.petTimer * 100) / 100, cd: km334PetCd() }; }, l);
  const p10 = await petHit(10), p91 = await petHit(91);
  await ev(() => { state.enemies = []; state.paused = false; });
  ok('H03 gerçek tick(): tilki vuruşu km334PetDmg kadar (Sv91 becerili) ve sonraki aralık km334PetCd', p10?.lost === p10.exp && p91?.lost === p91.exp && p91.timer === p91.cd && p91.cd === 2.1 && p91.lost > p10.lost, { p10, p91 });

  // ---- H04 binek: baseStats() hız ve can ----
  const mount = async (l) => ev((l) => { state.mountLv = l; state.mount = true; km336FightT = 0; baseStats(); const c = classes[state.classId]; return { l, spd: state.player.speed, base: c.speed, mul: km334MountMul(), mulB: kmC05.base.mountMul(), hp: km334MountHp(c), hpB: kmC05.base.mountHp(c), maxHp: state.player.maxHp }; }, l);
  const m10 = await mount(10), m31 = await mount(31), m91 = await mount(91), m100 = await mount(100);
  ok('H04 Ay Işığı Geyiği: hız Evre 2/6/10 +0,03/+0,03/+0,04 (Sv10 tavanını aşar), can Evre 4/8/10 ×1,10/×1,15/×1,10; baseStats gerçek hız = sınıf hızı × çarpan',
    m10?.mul === m10.mulB && m10.hp === m10.hpB && Math.abs(m91.mul - (m91.mulB + 0.10)) < 1e-9 && m91.hp === Math.round(m91.hpB * 1.1 * 1.15 * 1.1) && m31.hp === Math.round(m31.hpB * 1.1) && Math.abs(m31.mul - (m31.mulB + 0.03)) < 1e-9 && Math.abs(m91.spd - m91.base * m91.mul) < 1e-6 && m100.mul === m91.mul, { m10, m31, m91, m100 });

  // ---- H05 kanat: baseStats() SAL/SAV/CAN ----
  const wing = async (n) => ev((n) => { const keep = state.look134; state.look134 = n ? { wings: { feather: n }, wing: 'feather', costumes: {} } : { wings: {}, costumes: {} }; baseStats(); const p = { a: state.player.attack, d: state.player.def, h: state.player.maxHp, b: km3134Bonus(), raw: kmC05.base.wing(), boss: kmC05.bossMul(), sk: km3157Skill() }; state.look134 = keep; return p; }, n);
  const w0 = await wing(0), w10 = await wing(10), w31 = await wing(31), w91 = await wing(91);
  const mulW = { 10: [1, 1, 1], 31: [1.1, 1.1, 1], 91: [1.1 * 1.1, 1.1 * 1.1, 1.15 * 1.1] };
  const chk = (w, k) => !!w?.b && !!w.raw && w.b.atk === Math.round(w.raw.atk * mulW[k][0]) && w.b.def === Math.round(w.raw.def * mulW[k][1]) && w.b.hp === Math.round(w.raw.hp * mulW[k][2]) && w.a - w0.a === w.b.atk && w.d - w0.d === w.b.def && w.h - w0.h === w.b.hp;
  ok('H05 kanat: Evre 2 SAV ×1,1, Evre 4 SAL ×1,1, Evre 6 CAN ×1,15, Evre 10 hepsi ×1,1; baseStats farkı km3134Bonus ile birebir; Sv10 değişmez', w10 && chk(w10, 10) && chk(w31, 31) && chk(w91, 91) && w10.b?.atk === w10.raw?.atk, { w0: { a: w0.a, d: w0.d, h: w0.h }, w10, w31, w91 });

  // ---- H06 gerçek deal(): boss vuruşu çarpanı ----
  const hit = async (n) => ev((n) => { const keep = state.look134; state.look134 = n ? { wings: { feather: n }, wing: 'feather', costumes: {} } : { wings: {}, costumes: {} }; baseStats(); const p = state.player;
    const e = { id: 'qa-boss', type: 'boss', boss: true, x: p.x + 30, y: p.y, hp: 1e9, maxHp: 1e9, def: 40, atk: 1, dead: false }; state.enemies = [e]; const rnd = Math.random; Math.random = () => 0.99;
    let r; try { const h0 = e.hp; r = { ok: deal(e, 1), lost: h0 - e.hp }; r.exp = km215Damage(p.attack, 1, e.def, n >= 5 ? kmC05.bossMul() : 1, p.km215Combat, () => 0.99)?.damage; } finally { Math.random = rnd; state.look134 = keep; state.enemies = []; baseStats(); }
    r.mul = kmC05.bossMul(); return r; }, n);
  const b5 = await hit(5), b71 = await hit(71);
  ok('H06 gerçek deal(): takılı kanat Sv5 boss ×1,05 (mevcut), Sv71 Mühür Darbesi II ×1,08; hasar km215Damage ile birebir', b5?.ok === true && b5.lost === b5.exp && b71?.ok === true && b71.lost === b71.exp && b71.lost > b5.lost, { b5, b71 });

  // ---- H07 evrim kapısı: beceri ancak gerçek evrimle açılır ----
  const h7 = await ev(() => { state.petLv = 10; const m = km29MatSan(state.mat29); m.pet_evo = 0; state.mat29 = m; const r = { lockSk: kmC05.skills('pet').filter(s => s.on).length, upNo: km334PetUp('pet'), lv1: state.petLv };
    const m2 = km29MatSan(state.mat29); m2.pet_evo = 3; state.mat29 = m2; r.up = km334PetUp('pet'); r.lv2 = state.petLv; r.ess = km29MatSan(state.mat29).pet_evo; r.sk = kmC05.skills('pet').filter(s => s.on).map(s => s.n); return r; });
  ok('H07 Sv10 → 11: özsüz evrim reddedilir ve beceri kilitli; 3 Tilki Evrim Özü ile gerçek yükseltme → Evre 2 "Kor Pençe" açılır, öz 0', h7?.lockSk === 0 && h7.upNo === false && h7.lv1 === 10 && h7.up !== false && h7.lv2 === 11 && h7.ess === 0 && JSON.stringify(h7.sk) === '["Kor Pençe"]', h7);

  // ---- H08 evrim yolu bilgisi ----
  const h8 = await ev(() => { state.petLv = 15; const g = kmC05.gate('pet'); state.mountLv = 100; const g2 = kmC05.gate('mount'); return { g, g2, src: kmC05.sources('pet') }; });
  ok('H08 evrim yolu: Sv15 → kapı Sv20, 6 öz, karakter Sv105, sonraki beceri "Çevik Ruh"; Sv100 tamam; kaynaklar (B2, 20 tur, aylık, dükkân)', h8?.g?.gate === 20 && h8.g.ess === 6 && h8.g.reqSv === 105 && h8.g.skillNext?.n === 'Çevik Ruh' && h8.g2?.done === true && h8.src?.length === 4, h8);

  // ---- H09 RED TEAM: kurcalanmış seviye ----
  const h9 = await ev(() => { const o = {}; for (const v of ['x', -5, 1e9, 3.5, null]) { state.petLv = v; o[String(v)] = { st: kmC05.lvOf('pet') ? kmC05.stage(kmC05.lvOf('pet')) : 0, on: kmC05.skills('pet').filter(s => s.on).length }; } state.petOpen = false; o.closed = kmC05.skills('pet').filter(s => s.on).length; state.petOpen = true; state.petLv = 31; return o; });
  ok('H09 RED TEAM: geçersiz petLv (metin/negatif/kesirli/boş) Evre 1 sayılır, 1e9 en çok Evre 10; pet kapalıysa beceri yok', h9?.x?.on === 0 && h9['-5']?.on === 0 && h9['3.5']?.on === 0 && h9.null?.on === 0 && h9['1000000000']?.st === 10 && h9.closed === 0, h9);

  // ---- H10 kalıcılık: beceriler kayıttaki seviyeden yeniden türetilir ----
  await ev(() => { state.petLv = 51; state.mountLv = 71; save(false, null, true); });
  await t.reload(); await boot();
  const h10 = await ev(() => ({ pet: kmC05.skills('pet').filter(s => s.on).length, mount: kmC05.skills('mount').filter(s => s.on).length, cd: km334PetCd() }));
  ok('H10 yeniden yüklemede Sv51 pet 3 beceri, Sv71 binek 4 beceri', h10?.pet === 3 && h10.mount === 4, h10);

  // ---- H11 arayüz ve görsel denetim ----
  const vis = () => ev(() => { const b = document.getElementById('modalBody'), root = document.documentElement, box = b.querySelector('.kmc05'); const small = [...b.querySelectorAll('.kmc05card')].filter(x => x.getBoundingClientRect().height < 44).length;
    return { box: !!box, cards: box ? box.querySelectorAll('[data-kmc05skill]').length : 0, on: box ? box.querySelectorAll('[data-state=on]').length : 0, gate: !!b.querySelector('.kmc05gate'), eff: b.querySelector('.kmc05eff')?.textContent || '', small, over: root.scrollWidth > root.clientWidth + 1 || b.scrollWidth > b.clientWidth + 1 }; });
  const shot = async (n) => { await ev(() => document.querySelector('.kmc05')?.scrollIntoView({ block: 'start' })); await t.waitForTimeout(150); if (!BASE) await t.screenshot({ path: path.join(out, `c05-${n}-${W}.png`) }); };
  await ev(() => { state.level = 460; state.petOpen = true; state.mountOpen = true; baseStats(); km3129Comp('pet'); }); await t.waitForTimeout(250); const u1 = { ...(await vis()), dmg: await ev('km334PetDmg()') }; await shot('pet');
  await ev(() => km3129Comp('mount')); await t.waitForTimeout(250); const u2 = await vis(); await shot('binek');
  await ev(() => { state.look134 = { wings: { feather: 71 }, wing: 'feather', costumes: {} }; baseStats(); km3134Pick.wing = 'feather'; km3134UI('wing'); }); await t.waitForTimeout(250); const u3 = await vis(); await shot('kanat');
  await ev('closeModal()');
  ok('H11 pet/binek/kanat ekranlarında 5 evrim becerisi (açık sayısı seviyeye uygun), gerçek etki satırı ve evrim kapısı; kart ≥44 px, yatay taşma yok',
    u1.box && u1.cards === 5 && u1.on === 3 && u1.eff.includes(String(u1.dmg)) && u1.gate && u2.cards === 5 && u2.on === 4 && u3.cards === 5 && u3.on === 4 && u3.eff.includes('×1,08') && [u1, u2, u3].every(u => u.small === 0 && !u.over), { u1, u2, u3 });

  ok('H99 test boyunca sayfa hatası yok', errs.length === 0, errs.slice(0, 5));
  fs.writeFileSync(path.join(out, `sonuc-${W}.json`), JSON.stringify({ html: path.basename(html), W, base: BASE, gecti: R.filter(x => x.pass).length, kaldi: R.filter(x => !x.pass).length, R }, null, 1));
  console.log(`TOPLAM ${R.filter(x => x.pass).length}/${R.length} geçti`); await br.close();
})().catch(e => { console.error(e); process.exit(2); });
