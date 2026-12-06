// V26 — günlük seviye sınırı + XP bankası, sürekli dalga XP Zindanı, altınla Sınav Mührü: gerçek oyun (Chromium).
// Oyunun kendi fonksiyonları (km3132Award, km1106Lift, km388Start, km1106Buy, save/boot) ve gerçek düğmeler.
// Saat: Date.now kaydırılır (window.__qaS). Sentetik kısımlar: kayıttaki seviye/altın başlangıç değerleri ve
// düşman canını 1'e indirme (ölümcül vuruşu oyunun kendi otomatik savaşı yapar).
// usage: node test_v26.js <v26.html> <seed.json> <width> <outdir>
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
const bankMax = (lv) => { let s = 0; for (let l = lv; l < lv + 10; l++) s += 95 * l; return s; };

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

(async () => {
  const br = await chromium.launch({ executablePath: process.env.CHROME || '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });

  // ---------------------------------------------------------------- RED 1: seviye sınırı + banka + gün sınırı
  await session(br, S({ level: 19, xp: 0, cap106: null }), async (a) => {
    const { t } = a; await a.boot();
    const c0 = await t.evaluate('km1106Cap(state)');
    check('1.1 yeni gün karakteri: sınır Sv20', c0.cap === 20, c0);
    const r = await t.evaluate("(()=>{const r=km3132Award(state,1000000,'main');save(false,null,true);return {r,lv:state.level,xp:state.xp,cap:state.cap106}})()");
    check('1.2 Sv19→20, sınırda XP = 95·20−1, banka = 10 seviye (23275)', r.lv === 20 && r.xp === 1899 && r.cap.bank === bankMax(20), r);
    check('1.3 verilen XP yalnız sığan kadar (26979)', r.r.xp === 1805 + 1899 + bankMax(20), r.r);
    await a.reload(false);
    const p = await t.evaluate('({lv:state.level,xp:state.xp,cap:state.cap106})');
    check('1.4 yeniden açılış: banka ve doğum günü korunur', p.lv === 20 && p.cap.bank === bankMax(20) && p.cap.born === c0.born, p);
    // 23:59:59 TSİ (aynı gün) → açılmaz
    await a.setAbs(14 * 3600000 - 1000);
    const l5 = await t.evaluate('(()=>{const d=km3101Day(Date.now()),c=km1106Cap(state),lv0=state.level,r=km1106Lift();return {d,c,lv0,r,lv:state.level,h:new Date(Date.now()+3*3600000).toISOString()}})()');
    check('1.5 23:59:59 sınır açılmaz', l5.r === false && l5.lv === 20, l5);
    await a.setAbs(14 * 3600000 + 1000);
    const lift = await t.evaluate('(()=>{const ok=km1106Lift();return {ok,lv:state.level,xp:state.xp,cap:state.cap106,hp:state.player.hp,max:state.player.maxHp}})()');
    // Oyunun 15 sn'lik zamanlayıcısı açılışı bizden önce yapmış olabilir: ikisi de geçerli.
    check('1.6 00:00:01 sınır Sv30: banka seviyeye döner (Sv30, XP 1899, banka 0), can tam', lift.lv === 30 && lift.xp === 1899 && lift.cap.bank === 0 && lift.hp === lift.max, lift);
    const sv = await a.saved();
    check('1.7 açılan seviye diske yazıldı', sv.level === 30 && sv.cap106.bank === 0, { lv: sv.level, cap: sv.cap106 });
    // Saat 2 gün geri: seviye düşmez, yeni seviye açılmaz
    await a.shift(-2 * DAY);
    const back = await t.evaluate("(()=>{const before=state.level;km3132Award(state,100000,'main');return {before,lv:state.level,cap:km1106Cap(state).cap}})()");
    check('1.8 saat geri alınınca seviye düşmez/artmaz', back.lv === 30 && back.before === 30, back);
    await a.shift(2 * DAY + 7 * DAY);
    const jump = await t.evaluate('km1106Cap(state).cap');
    check('1.9 7 gün sonra sınır +70 (Sv100)', jump === 100, jump);
  });

  // ---------------------------------------------------------------- RED 1: eski kayıt göçü, 499→500, Peri
  await session(br, S({ level: 80, xp: 100, cap106: null }), async (a) => {
    const { t } = a; await a.boot();
    const c = await t.evaluate('({cap:km1106Cap(state),lv:state.level})');
    check('2.1 eski Sv80 kaydı: seviye korunur, sınır Sv80', c.lv === 80 && c.cap.cap === 80, c);
    const r = await t.evaluate("(()=>{km3132Award(state,500000,'main');return {lv:state.level,bank:state.cap106.bank}})()");
    check('2.2 Sv80 sınırda: XP bankaya', r.lv === 80 && r.bank === bankMax(80), r);
  });
  await session(br, S({ level: 499, xp: 0, cap106: { born: tday - 100, bank: 0 } }), async (a) => {
    const { t } = a; await a.boot();
    const r = await t.evaluate("(()=>{const x=km3132Award(state,10000000,'main');const y=km3132Award(state,1000,'main');return {x,y,lv:state.level,xp:state.xp,peri:km3165San(state)}})()");
    check('2.3 499→500, XP 0, dönüşümsüz Peri XP almaz', r.lv === 500 && r.xp === 0 && r.y.xp === 0 && r.peri.lv === 0, r);
  });

  // ---------------------------------------------------------------- RED 4: kurcalanmış kayıt
  await session(br, S({ level: 30, xp: 0, cap106: { born: tday + 50, bank: -5 } }), async (a) => {
    const { t } = a; await a.boot();
    const c = await t.evaluate('state.cap106');
    check('4.1 gelecekteki doğum günü/negatif banka reddedilir', c.born <= tday + 2 && c.bank === 0, c);
    const huge = await t.evaluate('km1106San({born:' + (tday - 3) + ',bank:1e12},{level:30})');
    check('4.2 aşırı banka tavana kırpılır', huge.bank === bankMax(30), huge);
    const frac = await t.evaluate('km1106San({born:1.5,bank:"9"},{level:30})');
    check('4.3 tam sayı olmayan alanlar reddedilir', Number.isSafeInteger(frac.born) && frac.born !== 1.5 && frac.bank === 0, frac);
  });

  // ---------------------------------------------------------------- RED 2: XP Zindanı dalgaları, devam, tek ödül
  const dsave = S({ level: 30, xp: 0, coins: 20000, autoBattle: false, cap106: { born: tday - 100, bank: 0 } });
  await session(br, dsave, async (a) => {
    const { t } = a; await a.boot();
    const acc0 = await t.evaluate("(()=>{const a=km3102Access(KM3132_XPD);return {left:a.remaining,allowed:a.allowed}})()");
    check('3.0 XP Zindanı açık, günde 2 hak', acc0.allowed && acc0.left === 2, acc0);
    const xp0 = await t.evaluate('({lv:state.level,xp:state.xp})');
    const ok = await t.evaluate('(async()=>!!(await km388Start(KM3132_XPD)))()');
    await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 });
    check('3.1 gerçek giriş', ok);
    const counts = [];
    for (let w = 1; w <= 5; w++) {
      const st = await t.evaluate("({w:km388Run.wave,n:state.enemies.length,k:km1106Kills(km388Run)})");
      counts.push(st);
      for (let i = 0; i < 120; i++) {
        const s = await t.evaluate("(()=>{if(!km388Run||km388Run.status!=='active')return 'end';state.paused=false;state.autoBattle=true;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return km388Run.wave})()");
        if (s === 'end' || s !== st.w) break; await t.waitForTimeout(250);
      }
    }
    const expectN = [2, 3, 4, 4, 4];
    check('3.2 dalga başına düşman min(4, dalga+1)', counts.every((c, i) => c.w === i + 1 && c.n === expectN[i]), counts);
    check('3.3 öldürme sayısı dalgalarla birikir (0,2,5,9,13)', counts.map((c) => c.k).join() === '0,2,5,9,13', counts);
    // Dalga 6 ortasında: bir düşman öldür, devam noktası yazılsın, sayfayı kapat
    await t.evaluate("(()=>{state.autoBattle=false;const e=state.enemies.find(x=>!x.dead);e.hp=1})()");
    await t.evaluate("(()=>{state.autoBattle=true})()");
    await t.waitForFunction("state.enemies.filter(e=>e.dead).length>=1", null, { timeout: 20000 });
    await t.evaluate("(()=>{state.autoBattle=false;for(const e of state.enemies)e.attack=0})()");
    await t.waitForTimeout(2600);
    const before = await t.evaluate("({k:km1106Kills(km388Run),w:km388Run.wave,left:km388Run.left})");
    // Diskteki devam noktasından beklenen öldürme: önceki dalgalar + bu dalgada ölü düşmanlar
    const live = (await a.saved()).entry1104.live;
    let expK = 0; for (let w = 1; w < live.wave; w++) expK += Math.min(4, w + 1); expK += live.en.filter((e) => e.dead || e.hp <= 0).length;
    await a.reload(true);
    let offer = 0; try { await t.waitForSelector('#km1105Go', { timeout: 12000 }); offer = 1; } catch (e) {}
    check('3.4 kapanış sonrası devam teklifi', offer === 1, before);
    await t.locator('#km1105Go').tap();
    await t.waitForFunction("km388Run?.status==='active'", null, { timeout: 30000 });
    const after = await t.evaluate("(()=>{state.autoBattle=false;return {k:km1106Kills(km388Run),w:km388Run.wave,left:km388Run.left}})()");
    const aliveSaved = live.en.filter((e) => !(e.dead || e.hp <= 0)).length;
    check('3.5 devam: kayıttaki dalga, önceki dalgaların öldürmeleri yeniden sayılmaz', after.w === live.wave && after.k >= expK && after.k - expK <= aliveSaved && expK === before.k, { before, after, expK, aliveSaved });
    const acc1 = await t.evaluate("km3102Access(KM3132_XPD).remaining");
    check('3.6 devam yeni hak harcamaz', acc1 === 1, acc1);
    // Süre bitsin, kahraman ayakta → zafer, öldürme kadar XP
    await t.evaluate("(()=>{state.autoBattle=false;for(const e of state.enemies)e.attack=0;km388Run.left=0.3})()");
    await t.waitForFunction("!km388Run||km388Run.status!=='active'", null, { timeout: 30000 });
    await t.waitForTimeout(1500);
    const rw = await t.evaluate("({s:km388Run&&km388Run.status,r:km388Run&&km388Run.reward&&JSON.parse(JSON.stringify(km388Run.reward)),per:km1106PerKill(KM3132_XPD,30,0)})");
    check('3.7 süre sonu ayakta = zafer, XP = öldürme × 253', rw.s === 'won' && rw.r.kills >= after.k && rw.r.xp === rw.r.kills * 253 && rw.per === 253, { rw, after });
    await t.evaluate('km388Panel()'); await t.waitForTimeout(300);
    await t.locator('#km388Exit, #km3132Exit').first().tap({ timeout: 8000 }); await t.waitForTimeout(800); await a.settle();
    const x1 = await t.evaluate('({lv:state.level,xp:state.xp})');
    await a.reload(true);
    const x2 = await t.evaluate("({lv:state.level,xp:state.xp,offer:!!$('km1105Go')})");
    check('3.8 ödül bir kez; yeniden açılış teklif yok, XP aynı', !x2.offer && x2.lv === x1.lv && x2.xp === x1.xp && (x1.lv > xp0.lv || x1.xp > xp0.xp), { x0: xp0, x1, x2 });
    await t.screenshot({ path: `${out}/zindan-sonrasi-${width}.jpg`, quality: 60 });
    // 2. hak: ölüm = 0 XP
    await t.evaluate('(async()=>!!(await km388Start(KM3132_XPD)))()');
    await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 });
    const pre = await t.evaluate('({lv:state.level,xp:state.xp})');
    await t.evaluate('(()=>{state.paused=false;state.player.hp=1;for(const e of state.enemies){e.attack=1e6;e.alert=99}})()');
    await t.waitForFunction("!km388Run||km388Run.status!=='active'", null, { timeout: 30000 });
    await t.waitForTimeout(800);
    const dead = await t.evaluate("({s:km388Run&&km388Run.status,lv:state.level,xp:state.xp,left:km3102Access(KM3132_XPD).remaining})");
    check('3.9 ölüm: 0 XP, hak harcanmış', dead.s === 'lost' && dead.lv === pre.lv && dead.xp === pre.xp && dead.left === 0, { pre, dead });
  });

  // ---------------------------------------------------------------- RED 2b: sınırda zindan zaferi (V25 regresyonunda bulundu)
  // Sv30, sınır Sv30 (oyun günü = tday+1, born = tday → 2. gün), banka dolu: kazanılan XP'nin yalnız sığan kısmı verilir ve sonuç "sınırda birikti" der.
  await session(br, S({ level: 30, xp: 0, autoBattle: false, cap106: { born: tday, bank: bankMax(30) } }), async (a) => {
    const { t } = a; await a.boot();
    await t.evaluate('(async()=>!!(await km388Start(KM3132_XPD)))()');
    await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 });
    for (let i = 0; i < 40; i++) {
      const k = await t.evaluate("(()=>{if(!km388Run||km388Run.status!=='active')return -1;state.paused=false;state.autoBattle=true;state.player.hp=state.player.maxHp;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return km1106Kills(km388Run)})()");
      if (k < 0 || k >= 12) break; await t.waitForTimeout(250);
    }
    await t.evaluate("(()=>{state.autoBattle=false;for(const e of state.enemies)e.attack=0;km388Run.left=0.3})()");
    await t.waitForFunction("!km388Run||km388Run.status!=='active'", null, { timeout: 30000 });
    await t.waitForTimeout(600);
    const r = await t.evaluate("({s:km388Run&&km388Run.status,r:km388Run&&JSON.parse(JSON.stringify(km388Run.reward||{}))})");
    await t.evaluate('km388Panel()'); await t.waitForTimeout(300);
    const txt = await t.evaluate("document.querySelector('#km388Panel, .km388panel, .km3126screen')?.innerText||document.body.innerText");
    await t.locator('#km388Exit, #km3132Exit').first().tap({ timeout: 8000 }); await t.waitForTimeout(800); await a.settle();
    const w = await t.evaluate("({lv:state.level,xp:state.xp,bank:state.cap106.bank})");
    check('3.10 sınırda zafer: verilen XP = 95·30−1, capped, sonuç "sınırda birikti", çıkışta Sv30 XP 2849 banka dolu',
      r.s === 'won' && r.r.kills * 253 > r.r.xp && r.r.xp === 95 * 30 - 1 && r.r.capped === true && /sınırda birikti/.test(txt) &&
      w.lv === 30 && w.xp === 95 * 30 - 1 && w.bank === bankMax(30),
      { r, w, txt: (txt || '').slice(0, 300) });
  });

  // ---------------------------------------------------------------- RED 3: altınla Sınav Mührü
  await session(br, S({ level: 30, coins: 5000, cap106: { born: tday - 100, bank: 0 } }), async (a) => {
    const { t } = a; await a.boot();
    await t.evaluate('km3132Detail(KM3132_XPD)'); await t.waitForTimeout(300);
    const btn = t.locator('#km1106Buy');
    const b0 = { n: await btn.count(), txt: await btn.innerText().catch(() => ''), box: await btn.boundingBox().catch(() => null),
      others: await t.evaluate("['km1103Enter','km1103Craft','km3132Enter'].map(id=>{const e=$(id);return e?[id,Math.round(e.getBoundingClientRect().height)]:[id,null]})") };
    check('5.1 ALTINLA AL düğmesi, fiyat Sv×40 = 1200, ≥44 px', b0.n === 1 && /1200 altın/.test(b0.txt) && b0.box && b0.box.height >= 44 && b0.others.every(([, h]) => h === null || h >= 44), b0);
    await t.screenshot({ path: `${out}/muhur-al-${width}.jpg`, quality: 60 });
    const c0 = await t.evaluate('({c:state.coins,j:km1103San(state.jade110)})');
    await btn.tap(); await t.waitForTimeout(400);
    const c1 = await t.evaluate('({c:state.coins,j:km1103San(state.jade110)})');
    check('5.2 1. alım: −1200 altın, +1 mühür', c0.c - c1.c === 1200 && c1.j.tick === c0.j.tick + 1 && c1.j.buy === 1, { c0, c1 });
    const b1 = await t.locator('#km1106Buy').innerText();
    check('5.3 2. fiyat ekranda Sv×80 = 2400', /2400 altın/.test(b1), b1);
    // çift dokunma: iki çağrı aynı anda
    const dbl = await t.evaluate('(()=>[km1106Buy(),km1106Buy()])()');
    const c2 = await t.evaluate('({c:state.coins,j:km1103San(state.jade110)})');
    check('5.4 çift istek: yalnız 2. alım geçer, 3. reddedilir (limit)', dbl[0].ok && dbl[0].price === 2400 && !dbl[1].ok && dbl[1].why === 'limit' && c1.c - c2.c === 2400 && c2.j.buy === 2, { dbl, c2 });
    await a.reload(false);
    const c3 = await t.evaluate('({c:state.coins,j:km1103San(state.jade110)})');
    check('5.5 alım kalıcı (yeniden açılış)', c3.c === c2.c && c3.j.buy === 2 && c3.j.tick === c2.j.tick, c3);
    await a.setAbs(14 * 3600000 + 1000);
    const nd = await t.evaluate('({j:km1103San(state.jade110),p:km1106Price(state)})');
    check('5.6 ertesi gün alım hakkı sıfırlanır, fiyat yeniden 1200', nd.j.buy === 0 && nd.p === 1200, nd);
  });
  await session(br, S({ level: 30, coins: 100, cap106: { born: tday - 100, bank: 0 } }), async (a) => {
    const { t } = a; await a.boot();
    const r = await t.evaluate('(()=>{const c=state.coins,r=km1106Buy();return {r,c,c2:state.coins}})()');
    check('5.7 yetersiz altın: red, bakiye aynı', !r.r.ok && r.r.why === 'gold' && r.c === r.c2, r);
  });

  await br.close();
  const pass = R.results.filter((x) => x.ok).length;
  R.summary = `${pass}/${R.results.length}`;
  check('sayfa hatası yok', R.errors.length === 0, R.errors.slice(0, 3));
  R.summary = `${R.results.filter((x) => x.ok).length}/${R.results.length}`;
  fs.writeFileSync(`${out}/sonuc-${width}.json`, JSON.stringify(R, null, 1));
  console.log('SONUC', width, R.summary);
  process.exit(R.results.every((x) => x.ok) ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(2); });
