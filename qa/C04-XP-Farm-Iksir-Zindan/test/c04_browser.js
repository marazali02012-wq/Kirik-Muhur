// C04 gerçek Chromium testi. Kullanım: node c04_browser.js <html> <seed.json> <cikti> <genislik> [base]
// "base" modu: C03 tabanında (C04 yamasız) aynı beklentileri ölçer → RED kanıtı.
// XP oyunun gerçek yollarıyla ölçülür: killEnemy (av), km121Claim (çevrim dışı eğitim), km388Start + gerçek XP arenası/zindanı koşusu
// (km3132Settle). Envanter/süre fikstürleri açıkça "fikstür" diye işaretlidir; ödül ve harcama sonuçları her zaman gerçek işlevden okunur.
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
  // Toplam XP: seviye eşiği + seviye içi XP + XP bankası (km1106). İksirin etkisi buradan ölçülür.
  const TOT = '(KM29_CUM[state.level]+state.xp+((state.cap106&&state.cap106.bank)||0))';
  // Gerçek XP koşusu: km388Start → düşmanlar 1 cana indirilip otomatik savaş; zindanda süre 1 sn'ye çekilir (dalga XP'si öldürülen kadar).
  const xpRun = async (defName, di) => {
    await idle(); await ev(`(()=>{km1102Set(${defName},${di});})()`);
    const started = await ev(`(async()=>!!(await km388Start(${defName})))()`); if (started !== true) return { ok: false, why: 'start', started };
    try { await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 }); } catch (e) { return { ok: false, why: 'aktif değil' }; }
    let k = 0;
    for (let i = 0; i < 240; i++) { const s = await ev(`(()=>{if(!km388Run||km388Run.status!=='active')return km388Run?km388Run.status:'none';state.paused=false;state.autoBattle=true;state.player.hp=state.player.maxHp;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);if(km388Run.def.kind==='xpdungeon'&&km1106Kills(km388Run)>=6)km388Run.left=Math.min(km388Run.left,0.5);return 'active'})()`); if (s !== 'active') break; await t.waitForTimeout(250); k++; }
    const r = await ev('({st:km388Run&&km388Run.status,reward:km388Run&&km388Run.reward,kills:km388Run&&km1106Kills(km388Run),startLevel:km388Run&&km388Run.startLevel,prizeBase:km388Run&&km1106RunPrize(km388Run,km3132DiffOf(km388Run))})');
    for (let i = 0; i < 40; i++) { const busy = await ev('(()=>{try{if(km325RewardOpen){const b=document.getElementById("km325RewardOk");if(b)b.click();}closeModal()}catch(e){};const b=document.querySelector("#km388Leave,#km388Exit,#km3107Ok");if(b)b.click();try{if(km388Run&&km388Run.status!=="active")km388Exit()}catch(e){};return !!km388Run})()'); if (busy !== true) break; await t.waitForTimeout(250); }
    await ev('state.autoBattle=false'); await idle(); return { ok: true, ...r };
  };
  const fixInv = (inv, extra = {}) => ev(([inv, extra]) => { const x = kmC04.san(state.xp404); Object.assign(x.inv, inv); Object.assign(x, extra); state.xp404 = x; return save(false, null, true); }, [inv, extra]);

  ok('F01 C04 modülü yüklü; açılışta hata yok', await ev("!!window.kmC04&&!!document.getElementById('km-c04')") === true && errs.length === 0, { errs: errs.slice(0, 3) });
  await ev(() => { state.level = 31; state.xp = 0; baseStats(); state.coins = 200000; state.materials = 20000; save(false, null, true); });

  // ---- F02 RED TEAM süzgeç ----
  const f2 = await ev(() => { const s = kmC04.san;
    const a = s({ inv: { p15: -5, p20: 1e9, farm: '3' }, pot: { k: 'p99', until: 5 }, ms: [25, 25, 26, 500, 525, '50'], mw: { xpdungeon: [-1, 2.5, 7, 1e12], hack: [1] }, mc: ['xpdungeon:0:0', 'xpdungeon:0:0', 'x:9:9', 'xparena:3:2'], last: -1, buy: { day: 'x', d: { p15: 500 } }, vip: 10, extra: 1 });
    return { inv: a.inv, pot: a.pot, ms: a.ms, mw: a.mw.xpdungeon, hack: 'hack' in a.mw, mc: a.mc, last: a.last, buyp15: a.buy.d.p15, keys: Object.keys(a).sort().join(','), arr: JSON.stringify(s([1, 2])) === JSON.stringify(s(null)) }; });
  ok('F02 süzgeç: negatif/aşırı/tip dışı sayı, bilinmeyen iksir, tekrar eden/geçersiz kilometre taşı ve ustalık kimliği, bilinmeyen alan atılır', f2?.inv?.p15 === 0 && f2.inv.p20 === 0 && f2.inv.farm === 0 && f2.pot?.k === null && JSON.stringify(f2.ms) === '[25,500]' && JSON.stringify(f2.mw) === '[0,0,7,0]' && !f2.hack && JSON.stringify(f2.mc) === '["xpdungeon:0:0","xparena:3:2"]' && f2.last === 0 && f2.buyp15 === 0 && f2.keys === 'buy,inv,last,mc,ms,mw,pot,v' && f2.arr, f2);

  // ---- F03 seviye kilometre taşı (gerçek kmC04Milestone, katı kayıt) ----
  const f3 = await ev(() => { const r = { ready: kmC04.msReady(), lock50: kmC04.milestone(50).why };
    const i0 = kmC04.san(state.xp404).inv.p15; const a = kmC04.milestone(25); r.a = a.ok; r.d = kmC04.san(state.xp404).inv.p15 - i0; r.again = kmC04.milestone(25).why; r.after = kmC04.msReady();
    r.rw = [100, 50, 75].map(l => kmC04.msReward(l)); r.n = kmC04.msList().length; return r; });
  ok('F03 Sv31: hazır [25], 50 kilitli; 25 ödülü +2 iksir bir kez; tekrar "claimed"; 20 taş (25…500); 100→Büyük+Kart, 50→İksir+Kart', JSON.stringify(f3?.ready) === '[25]' && f3.lock50 === 'locked' && f3.a && f3.d === 2 && f3.again === 'claimed' && f3.after?.length === 0 && f3.n === 20 && JSON.stringify(f3.rw) === '[{"p20":1,"farm":1},{"p15":1,"farm":1},{"p15":2}]', f3);

  // ---- F04 iksir kullanma kuralları ----
  await fixInv({ p15: 9, p20: 2, farm: 0 }, { pot: { k: null, until: 0 } }); // fikstür
  const f4 = await ev(() => { const n0 = Date.now(), r = {};
    r.a = kmC04.use('p15'); const x1 = kmC04.san(state.xp404); r.left1 = Math.round((x1.pot.until - n0) / 60000); r.inv1 = x1.inv.p15;
    r.other = kmC04.use('p20').why; r.ext = kmC04.use('p15').ok; r.left2 = Math.round((kmC04.san(state.xp404).pot.until - n0) / 60000);
    for (let i = 0; i < 8; i++) { const q = kmC04.use('p15'); if (!q.ok) { r.stop = q.why; break; } }
    r.left3 = Math.round((kmC04.san(state.xp404).pot.until - n0) / 60000); r.act = kmC04.active(state); r.exp = kmC04.active(state, kmC04.san(state.xp404).pot.until + 1); r.bad = kmC04.use('zz').why; return r; });
  ok('F04 İksir 30 dk; başka tür etkinken reddedilir; aynı tür uzar; 240 dk üstü "full"; süre bitince etkisiz', f4?.a?.ok && f4.left1 === 30 && f4.inv1 === 8 && f4.other === 'active' && f4.ext && f4.left2 === 60 && f4.stop === 'full' && f4.left3 === 240 && f4.act?.mul === 1.5 && f4.exp === null && f4.bad === 'input', f4);

  // ---- F05 gerçek av: iksirsiz ve ×1,5 / ×2 ----
  const kill = async (pot) => ev(([pot, TOT]) => { const x = kmC04.san(state.xp404); x.pot = pot ? { k: pot, until: Date.now() + 600000 } : { k: null, until: 0 }; state.xp404 = x; // fikstür: iksir durumu
    const z = Object.keys(KM326_SPAWNS).find(z => enemiesFor(z).some(e => !e.boss && !KM326_CREATURES[e.type]?.story)); state.enemies = enemiesFor(z); const e = state.enemies.find(e => !e.boss && !KM326_CREATURES[e.type]?.story);
    const b = eval(TOT); killEnemy(e); return { type: e.type, z, gain: eval(TOT) - b }; }, [pot, TOT]);
  const k0 = await kill(null), k15 = await kill('p15'), k20 = await kill('p20'), kN = await kill(null);
  ok('F05 gerçek killEnemy: iksirsiz X, Deneyim İksiri ⌊1,5X⌋, Büyük ⌊2X⌋; iksir kalkınca yine X', k0?.gain > 0 && k15?.gain === Math.floor(k0.gain * 1.5) && k20?.gain === Math.floor(k0.gain * 2) && kN?.gain === k0.gain && k0.type === k15.type, { k0, k15, k20, kN });

  // ---- F06 kapsam dışı kaynaklar çarpılmaz ----
  const f6 = await ev((TOT) => { const x = kmC04.san(state.xp404); x.pot = { k: 'p20', until: Date.now() + 600000 }; state.xp404 = x; const o = {};
    for (const s of ['main', 'side']) { const b = eval(TOT); const r = km3132Award(state, 500, s); o[s] = { xp: r.xp, gain: eval(TOT) - b }; }
    const b = eval(TOT); const r = km3132Award(state, 500, 'hunt'); o.hunt = { xp: r.xp, pot: r.pot, base: r.base, gain: eval(TOT) - b }; return o; }, TOT);
  ok('F06 iksir etkinken ana/yan görev XP ×1 (C03 tur ödülleri de "side"), av ×2 ve sonuç işaretli', f6?.main?.xp === 500 && f6.side?.xp === 500 && f6.hunt?.xp === 1000 && f6.hunt.pot === 'p20' && f6.hunt.base === 500, f6);

  // ---- F07 saat geri alma ----
  const f7 = await ev((TOT) => { const x = kmC04.san(state.xp404); const keep = JSON.parse(JSON.stringify(x)); x.pot = { k: 'p20', until: Date.now() + 600000 }; x.last = Date.now() + 3600000; state.xp404 = x; // fikstür: daha ileri bir an görülmüş
    const o = { blocked: kmC04.blocked(state), act: kmC04.active(state), use: kmC04.use('p15').why, buy: kmC04.buy('p15').why, ms: kmC04.milestone(25).why };
    const b = eval(TOT); const r = km3132Award(state, 500, 'hunt'); o.hunt = r.xp; o.gain = eval(TOT) - b; keep.pot = { k: null, until: 0 }; state.xp404 = keep; save(false, null, true); return o; }, TOT);
  ok('F07 saat geride: iksir çarpanı durur (av ×1), kullanma/alma/ödül "clock"', f7?.blocked === true && f7.act === null && f7.use === 'clock' && f7.buy === 'clock' && f7.ms === 'clock' && f7.hunt === 500, f7);

  // ---- F08 dükkan: fiyat ×u, günlük/haftalık kota, "shop" harcama yolu ----
  await fixInv({ p15: 0, p20: 0, farm: 0 }, { buy: { day: -1, wk: -1, d: {}, w: {} } });
  const f8 = await ev(() => { const u = 50 + Math.floor(state.level / 5), o = { u, ids: kmC04.KMC04.shop.map(s => s.id).join(',') };
    const c0 = state.coins; o.a = kmC04.buy('p15'); o.da = c0 - state.coins; o.q = kmC04.buy('p15').why; o.g = kmC04.buy('p20').why;
    const c2 = state.coins; o.f = kmC04.buy('farm'); o.df = c2 - state.coins; o.fq = kmC04.buy('farm').why; o.inv = kmC04.san(state.xp404).inv;
    const it = kmC04.KMC04.shop.find(s => s.id === 'farm'), day = km3101Day(Date.now()), wk = km3131Week(day);
    const syn = { buy: { day: day + 6, wk, d: { farm: 0 }, w: { farm: 2 } } }; o.week = kmC04.shopLeft(it, syn, day + 6, wk, 0).w; o.vip4 = kmC04.shopLeft(it, kmC04.san(null), day, wk, 4).dayCap; o.vip0 = kmC04.shopLeft(it, kmC04.san(null), day, wk, 0).dayCap; return o; });
  ok('F08 dükkan (A1): Deneyim İksiri 4u (u=50+⌊Sv/5⌋) 1/gün, Çiftlik Kartı 12u 1/gün ve 2/hafta, Büyük iksir satılmaz; tutar cüzdandan birebir; VIP4 kart +1/gün (yalnız sunucu yetkisi, yerel 0)', f8?.ids === 'p15,farm' && f8.a?.ok && f8.da === 4 * f8.u && f8.q === 'quota' && f8.g === 'input' && f8.f?.ok && f8.df === 12 * f8.u && f8.fq === 'quota' && f8.inv?.p15 === 1 && f8.inv.farm === 1 && f8.week === 0 && f8.vip4 === 2 && f8.vip0 === 1, f8);
  const f8b = await ev(() => { state.coins = 0; const x = kmC04.san(state.xp404); x.buy.d.p15 = 0; state.xp404 = x; const r = kmC04.buy('p15').why; state.coins = 200000; return r; });
  ok('F08b altın 0 → "funds", kota ve envanter değişmez', f8b === 'funds', f8b);

  // ---- F09 katı kayıt başarısız → her şey geri ----
  const f9 = await ev(() => { const x = kmC04.san(state.xp404); x.buy.d.p15 = 0; x.pot = { k: null, until: 0 }; x.inv.p15 = 3; state.xp404 = x; save(false, null, true);
    const c0 = state.coins, s0 = JSON.stringify(kmC04.san(state.xp404)); const orig = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new Error('dolu'); };
    let a, b; try { a = kmC04.buy('p15'); b = kmC04.use('p15'); } finally { Storage.prototype.setItem = orig; }
    return { a: a.why, b: b.why, dc: state.coins - c0, same: JSON.stringify(kmC04.san(state.xp404)) === s0, act: kmC04.active(state) }; });
  ok('F09 kayıt yazılamazsa satın alma ve kullanma "save"; altın, kota, envanter ve iksir süresi geri alınır', f9?.a === 'save' && f9.b === 'save' && f9.dc === 0 && f9.same && f9.act === null, f9);

  // ---- F10 Çiftlik Kartı (gerçek km121Claim) ----
  const farm = async (min, cards, arm, failSave) => ev(([min, cards, arm, failSave, TOT]) => { const x = kmC04.san(state.xp404); x.inv.farm = cards; x.pot = { k: null, until: 0 }; state.xp404 = x; state.off121 = { at: Date.now() - 1000, min }; save(false, null, true); // fikstür: birikmiş süre
    kmC04.arm(arm); const rate = km121Rate(state), b = eval(TOT); const orig = Storage.prototype.setItem; if (failSave) Storage.prototype.setItem = function () { throw new Error('dolu'); };
    let r; try { r = km121Claim(); } finally { Storage.prototype.setItem = orig; }
    return { r, rate, gain: eval(TOT) - b, cards: kmC04.san(state.xp404).inv.farm, left: km121San(state.off121).min }; }, [min, cards, arm, failSave, TOT]);
  const fa = await farm(600, 1, true), fb = await farm(300, 1, true), fc = await farm(600, 1, false), fd = await farm(600, 0, true), fe = await farm(600, 2, true, true);
  ok('F10 Kart: 600 dk → oran×(600+480), kart −1; 300 dk → oran×600; kart seçilmezse/yoksa ×1 ve kart korunur', fa?.r?.ok && fa.gain === fa.rate * 1080 && fa.r.xp === fa.gain && fa.r.card && fa.cards === 0 && fb?.r?.ok && fb.gain === fb.rate * 600 && fb.cards === 0 && fc?.r?.ok && fc.gain === fc.rate * 600 && fc.cards === 1 && fd?.r?.ok && fd.gain === fd.rate * 600 && fd.cards === 0, { fa, fb, fc, fd });
  ok('F10b kayıt yazılamazsa çevrim dışı toplama "save": XP yok, kart (2) ve 600 dk süre korunur', fe?.r?.why === 'save' && fe.gain === 0 && fe.cards === 2 && fe.left === 600, fe);

  // ---- F11 Kartın arayüz yolu: çevrim dışı eğitim ekranında KULLAN + EĞİTİMİ TOPLA ----
  await ev(() => { const x = kmC04.san(state.xp404); x.inv.farm = 1; state.xp404 = x; state.off121 = { at: Date.now() - 1000, min: 120 }; save(false, null, true); kmC04.arm(false); km121UI(); });
  const f11 = { box: await ev("!!document.querySelector('[data-kmc04farm]')"), rate: await ev('km121Rate(state)'), b: await ev(TOT) };
  try { await t.click('#kmc04FarmUse', { timeout: 5000 }); await ev(() => document.querySelector('[data-kmc04farm]')?.scrollIntoView({ block: 'center' })); await t.waitForTimeout(150); if (!BASE) await t.screenshot({ path: path.join(out, `c04-ciftlik-karti-${W}.png`) }); await t.click('#km121Claim', { timeout: 5000 }); } catch (e) { f11.err = String(e).slice(0, 120); }
  await t.waitForTimeout(300); f11.gain = (await ev(TOT)) - f11.b; f11.cards = await ev('kmC04.san(state.xp404).inv.farm'); f11.done = await ev("document.querySelector('.km121done')?.textContent||''");
  ok('F11 arayüz: KULLAN işaretlenip EĞİTİMİ TOPLA → 120 dk ×2 (oran×240), kart 0', f11.box === true && f11.gain === f11.rate * 240 && f11.cards === 0 && !f11.err, f11);
  await ev('closeModal()'); await idle();

  // ---- F12 gerçek XP arenası koşusu, Büyük iksir ×2, ustalık sayacı ----
  await ev(() => { const x = kmC04.san(state.xp404); x.pot = { k: 'p20', until: Date.now() + 1800000 }; state.xp404 = x; state.bossLife = {}; save(false, null, true); }); // fikstür: iksir etkin, günlük hak tazelenir
  const mw0 = await ev('kmC04.san(state.xp404).mw.xparena[0]');
  const a1 = await xpRun('KM3132_XPA', 0);
  const mw1 = await ev('kmC04.san(state.xp404).mw.xparena[0]');
  ok('F12 gerçek XP arenası zaferi: ödül XP = ⌊temel×2⌋ (Büyük iksir), ustalık zafer sayacı +1 ve kayıtlı', a1?.st === 'won' && a1.reward?.xp === Math.floor(a1.prizeBase * 2) && mw1 === mw0 + 1, { a1, mw0, mw1 });
  const d1 = await xpRun('KM3132_XPD', 0);
  const mwd = await ev('kmC04.san(state.xp404).mw.xpdungeon[0]');
  ok('F12b gerçek XP zindanı (süre sonu ayakta): ödül XP = ⌊öldürme×birim×2⌋, zindan ustalığı +1', d1?.st === 'won' && d1.kills > 0 && d1.reward?.xp === Math.floor(d1.prizeBase * 2) && mwd === 1, { d1, mwd });

  // ---- F13 ustalık ödülü ----
  await ev(() => { const x = kmC04.san(state.xp404); x.mw.xpdungeon[0] = 3; x.mc = []; state.xp404 = x; save(false, null, true); }); // fikstür: 3 zafer
  const f13 = await ev(() => { const i0 = kmC04.san(state.xp404).inv; const r = { ready: kmC04.masteryReady().map(x => x.id), a: kmC04.mastery('xpdungeon', 0, 0) }; const i1 = kmC04.san(state.xp404).inv; r.d = i1.p15 - i0.p15; r.again = kmC04.mastery('xpdungeon', 0, 0).why; r.next = kmC04.mastery('xpdungeon', 0, 1).why; r.bad = kmC04.mastery('hack', 0, 0).why; return r; });
  ok('F13 ustalık: 3 zafer → +1 İksir bir kez; 10 zafer hedefi kilitli; geçersiz tür reddedilir', f13?.ready?.includes('xpdungeon:0:0') && f13.a?.ok && f13.d === 1 && f13.again === 'claimed' && f13.next === 'locked' && f13.bad === 'input', f13);

  // ---- F14 kalıcılık: yeniden yükleme ----
  const before = await ev(() => { save(false, null, true); return JSON.stringify(kmC04.san(state.xp404)); });
  await t.reload(); await boot();
  const after = await ev(() => JSON.stringify(kmC04.san(state.xp404)));
  ok('F14 yeniden yüklemede xp404 (envanter, iksir, kilometre taşı, ustalık) birebir', !!before && before === after && typeof before === 'string' && before.includes('"ms":[25]'), { before: String(before).slice(0, 200), after: String(after).slice(0, 200) });

  // ---- F15 arayüz ve görsel denetim ----
  const vis = async (name) => ev((name) => { const b = document.getElementById('modalBody'), root = document.documentElement; const small = [...b.querySelectorAll('.kmc04panel button,.kmc04 button,.kmc04shop button,.kmc04chk')].filter(x => x.offsetParent && (x.getBoundingClientRect().height < 44 || x.getBoundingClientRect().width < 44)).length;
    const over = root.scrollWidth > root.clientWidth + 1 || b.scrollWidth > b.clientWidth + 1; return { name, small, over, n: b.querySelectorAll('.kmc04card').length }; }, name);
  await ev(() => km3124Category('event', 0)); await t.waitForTimeout(200);
  const v1 = { card: await ev("!!document.querySelector('.kmc04panel [data-kmc04=card]')&&!!document.getElementById('kmc04Open')"), ...(await vis('etkinlik')) };
  await ev(() => document.querySelector('.kmc04panel')?.scrollIntoView({ block: 'start' })); await t.waitForTimeout(150); if (!BASE) await t.screenshot({ path: path.join(out, `c04-etkinlik-gunluk-${W}.png`) });
  try { await t.click('#kmc04Open', { timeout: 5000 }); } catch (e) { }
  await t.waitForTimeout(200); const v2 = { ui: await ev("!!document.querySelector('.kmc04[data-kmc04=ui]')"), pot: await ev("document.querySelector('[data-kmc04pot]')?.dataset.kmc04pot"), ...(await vis('gelisim')) };
  if (!BASE) await t.screenshot({ path: path.join(out, `c04-deneyim-gelisimi-${W}.png`) });
  await ev(() => { const x = kmC04.san(state.xp404); x.pot = { k: null, until: 0 }; x.inv.p15 = 1; state.xp404 = x; save(false, null, true); kmC04.ui(); });
  try { await t.click('[data-kmc04use="p15"]', { timeout: 5000 }); } catch (e) { }
  await t.waitForTimeout(200); const v2b = await ev("({pot:document.querySelector('[data-kmc04pot]')?.dataset.kmc04pot,inv:kmC04.san(state.xp404).inv.p15})");
  await ev(() => km196Rule('shop').go()); // gerçek menü yolu (km196Rule → kmC03ShopUI) await t.waitForTimeout(200);
  const v3 = { shop: await ev("document.querySelectorAll('[data-kmc04shop]').length"), ...(await vis('dukkan')) };
  await ev(() => document.querySelector('.kmc04shop')?.scrollIntoView({ block: 'start' })); await t.waitForTimeout(150); if (!BASE) await t.screenshot({ path: path.join(out, `c04-dukkan-deneyim-${W}.png`) });
  await ev(() => { closeModal(); km3132Detail(KM3132_XPD); }); await t.waitForTimeout(200);
  const v4 = { det: await ev("document.querySelectorAll('.kmc04panel [data-kmc04diff]').length"), ...(await vis('zindan')) };
  await ev(() => document.querySelector('.kmc04panel')?.scrollIntoView({ block: 'start' })); await t.waitForTimeout(150); if (!BASE) await t.screenshot({ path: path.join(out, `c04-xp-zindani-gelisim-${W}.png`) });
  await ev('closeModal()');
  ok('F15 arayüz: etkinlik kartı, Deneyim Gelişimi ekranı, KULLAN düğmesi iksiri başlatır, dükkanda 2 deneyim kalemi, XP zindanında 4 zorluk satırı; düğmeler ≥44 px, yatay taşma yok',
    v1.card && v2.ui && v2b?.pot === 'p15' && v2b.inv === 0 && v3.shop === 2 && v4.det === 4 && [v1, v2, v3, v4].every(v => v.small === 0 && !v.over), { v1, v2, v2b, v3, v4 });

  // ---- F16 RED TEAM: kayıt elle değiştirilip iksir süresi yıllarca ileri yazılırsa ----
  const f16 = await ev((TOT) => { const x = kmC04.san(state.xp404); x.pot = { k: 'p20', until: Date.now() + 10 * 365 * 86400000 }; state.xp404 = x; // fikstür: kurcalanmış kayıt
    const o = { act: kmC04.active(state) }; const b = eval(TOT); o.hunt = km3132Award(state, 500, 'hunt').xp; o.gain = eval(TOT) - b; x.pot = { k: null, until: 0 }; state.xp404 = x; save(false, null, true); return o; }, TOT);
  ok('F16 RED TEAM: 240 dk tavanını aşan iksir süresi geçersiz sayılır (av ×1)', f16?.act === null && f16.hunt === 500 && f16.gain === 500, f16);
  // ---- F17 yeni kahraman (applyClass) xp404'ü sıfırlar ----
  const f17 = await ev(() => { const had = !!state.xp404; closeModal(); applyClass(state.classId); return { had, after: state.xp404 }; });
  ok('F17 yeni oyun (applyClass) xp404 alanını sıfırlar', f17?.had === true && f17.after === null, f17);
  ok('F99 test boyunca sayfa hatası yok', errs.length === 0, errs.slice(0, 5));
  fs.writeFileSync(path.join(out, `sonuc-${W}.json`), JSON.stringify({ html: path.basename(html), W, base: BASE, gecti: R.filter(x => x.pass).length, kaldi: R.filter(x => !x.pass).length, R }, null, 1));
  console.log(`TOPLAM ${R.filter(x => x.pass).length}/${R.length} geçti`); await br.close();
})().catch(e => { console.error(e); process.exit(2); });
