// V27 — Boss Zindanları B1/B2/B3: gerçek oyun (Chromium), oyunun kendi fonksiyonları ve düğmeleri.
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

  // Savaş: boss canı 1'e indirilir, ölümcül vuruşu oyunun kendi otomatik savaşı yapar (sentetik kısım: can).
  const fight = async (a, id) => {
    const { t } = a;
    const ok = await t.evaluate(`(async()=>!!(await km388Start(KM3102_BOSSES.find(d=>d.id===${JSON.stringify(id)}))))()`);
    if (!ok) return { ok: false };
    await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 });
    for (let i = 0; i < 160; i++) {
      const s = await t.evaluate("(()=>{if(!km388Run||km388Run.status!=='active')return km388Run?km388Run.status:'none';state.paused=false;state.autoBattle=true;state.player.hp=state.player.maxHp;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return 'active'})()");
      if (s !== 'active') break; await t.waitForTimeout(250);
    }
    const r = await t.evaluate('({st:km388Run&&km388Run.status,rw:km388Run&&km388Run.reward,id:km388Run&&km388Run.def.id})');
    await a.settle(); await t.evaluate('(()=>{try{if(km388Run&&km388Run.status!=="active")km388Exit&&km388Exit()}catch(e){}})()').catch(() => {});
    for (let i = 0; i < 40 && await t.evaluate('!!km388Run'); i++) { await t.evaluate('(()=>{try{closeModal()}catch(e){};const b=document.querySelector("#km388Leave,#km388Exit,#km3107Ok");if(b)b.click()})()'); await t.waitForTimeout(250); }
    return { ok: true, ...r, run: await t.evaluate('!!km388Run') };
  };
  const lv60 = { level: 60, xp: 0, coins: 5000, materials: 100, autoBattle: false, cap106: { born: tday - 100, bank: 0 } };

  // ---------------------------------------------------------------- 1: menü, sekmeler, bölgeler
  await session(br, S(lv60), async (a) => {
    const { t } = a; await a.boot();
    await t.evaluate("km3106Menu('dungeon')"); await t.waitForTimeout(300);
    const hub = t.locator('#km27Hub'); check('1.1 zindan merkezinde BOSS ZİNDANLARI kartı', await hub.count() === 1);
    await hub.tap(); await t.waitForTimeout(300);
    const m = await t.evaluate("(()=>({tabs:[...document.querySelectorAll('[data-km27tab]')].map(b=>[b.textContent,Math.round(b.getBoundingClientRect().height)]),regs:[...document.querySelectorAll('[data-km27reg]')].map(b=>[+b.dataset.km27reg,b.disabled,b.textContent]),ow:document.documentElement.scrollWidth<=innerWidth+1,btn:[...document.querySelectorAll('#modalBody button')].filter(b=>b.offsetParent&&!b.closest('.km3106head')).map(b=>Math.round(b.getBoundingClientRect().height))}))()");
    check('1.2 üç sekme (EKİPMAN/GELİŞİM/KİŞİSEL) ≥44 px', m.tabs.map((x) => x[0]).join() === 'EKİPMAN,GELİŞİM,KİŞİSEL' && m.tabs.every((x) => x[1] >= 44), m.tabs);
    check('1.3 Sv60: 1–2 açık; 3–7 kapalı (seviye/Peri)', m.regs.length === 7 && !m.regs[0][1] && !m.regs[1][1] && m.regs.slice(2).every((x) => x[1]), m.regs);
    check('1.4 yatay taşma yok, görünür düğmeler ≥44 px', m.ow && m.btn.every((h) => h >= 44), m);
    await t.screenshot({ path: `${out}/b1-bolge-${width}.jpg`, quality: 60 });
    const txt = await t.evaluate("$('modalBody').innerText");
    check('1.5 ücret metni: 1. bölge Ücretsiz, 2. bölge 550 altın', /Ücretsiz/.test(txt) && /550 altın/.test(txt), txt.slice(0, 400));
    const e3 = await t.evaluate("(()=>{const c0=state.coins;state.level=200;return {a:km27Admit('1',3),c0,c:state.coins}})()");
    check('1.6 boss olmayan bölge (3) para almaz', !e3.a.ok && e3.a.why === 'empty' && e3.c === e3.c0, e3);
    await t.evaluate("state.level=60");
  });

  // ---------------------------------------------------------------- 2: B1 ücret, aynı bölgeye dönüş, savaş, ganimet, yeniden doğma, kart
  await session(br, S(lv60), async (a) => {
    const { t } = a; await a.boot();
    const pre = await fight(a, 'bz1_b080');
    check('2.1 açık giriş olmadan B1 bossu başlamaz', !pre.ok, pre);
    await t.evaluate("km27Menu('1')"); await t.waitForTimeout(200);
    const c0 = await t.evaluate('state.coins');
    await t.locator('[data-km27reg="2"]').tap(); await t.waitForTimeout(300);
    const s1 = await t.evaluate('({c:state.coins,s:state.bz27.b1})');
    check('2.2 2. bölge girişi −550 altın, açık giriş kaydı', s1.c === c0 - 550 && s1.s && s1.s.reg === 2 && s1.s.fee === 550, s1);
    const rows = await t.evaluate("[...document.querySelectorAll('[data-km27def]')].map(e=>e.dataset.km27def)");
    check('2.3 bölge 2: beş boss (Sv65/80/100/125/150)', rows.join() === 'bz1_b065,bz1_b080,bz1_b100,bz1_b125,bz1_b150', rows);
    const again = await t.evaluate("(()=>({r:km27Admit('1',2),c:state.coins}))()");
    check('2.4 aynı bölgeye dönüş ücretsiz', again.r.ok && again.r.again && again.c === s1.c, again);
    const cf = await t.evaluate("km27Admit('1',1)");
    check('2.5 başka bölge açıkken çakışma', !cf.ok && cf.why === 'conflict' && cf.reg === 2, cf);
    const w = await t.evaluate('({c:state.coins,m:state.materials,inv:state.inv.length})');
    const f = await fight(a, 'bz1_b050');
    check('2.6 başka bölgenin bossu (Sv50, bölge 1) kapalı', !f.ok, f);
    const g = await fight(a, 'bz1_b065');
    const w2 = await t.evaluate('({c:state.coins,m:state.materials,inv:state.inv.length,log:state.bz27.log})');
    check('2.7 Sv65 zafer: +65 altın, +2 toz (1+1·1), günlük satırı', g.st === 'won' && w2.c - w.c === 65 && w2.m - w.m === 2 && w2.log.length === 1 && w2.log[0].z === '1', { g, w, w2 });
    check('2.8 ekipman düştüyse envantere girdi (R kademesi = km3163Tier(65))', !g.rw.item || (w2.inv === w.inv + 1), { rw: g.rw, w, w2 });
    const cd = await t.evaluate("km3101Status(KM3102_BOSSES.find(d=>d.id==='bz1_b065'),state.bossLife).cooldown");
    check('2.9 yeniden doğma 900 sn', cd > 880 && cd <= 900, cd);
    const g2 = await fight(a, 'bz1_b065'); check('2.10 bekleme sırasında aynı boss başlamaz', !g2.ok, g2);
    await t.evaluate('(()=>{const w=km3103Wallet(state);w.cards=1;state.bossWallet=w;save(false,null,true)})()');
    await t.evaluate("km27Menu('1')"); await t.waitForTimeout(200);
    const kb = t.locator('[data-km27card="bz1_b065"]'); check('2.11 KART düğmesi görünür', await kb.count() === 1);
    await t.screenshot({ path: `${out}/b1-acik-${width}.jpg`, quality: 60 });
    await kb.tap(); await t.waitForTimeout(300);
    const k = await t.evaluate("({cd:km3101Status(KM3102_BOSSES.find(d=>d.id==='bz1_b065'),state.bossLife).cooldown,cards:km3103Wallet(state).cards})");
    check('2.12 kart: boss hemen hazır, kart −1', k.cd === 0 && k.cards === 0, k);
    await a.reload(false);
    const p = await t.evaluate('({s:state.bz27,c:state.coins})');
    check('2.13 yeniden açılış: açık giriş + ganimet günlüğü korunur', p.s.b1 && p.s.b1.reg === 2 && p.s.log.length === 1 && p.c === w2.c, p);
    await a.shift(31 * 60000);
    const idle = await t.evaluate("({s:km27Ses('1'),r:km27Admit('1',2),c:state.coins})");
    check('2.14 30 dk hareketsizlik: giriş kapanır, yeni giriş yeni ücret', idle.s === null && idle.r.ok && !idle.r.again && idle.c === p.c - 550, idle);
    await t.evaluate("km27Menu('1')"); await t.waitForTimeout(200); await t.locator('#km27Leave').tap(); await t.waitForTimeout(200);
    const lv = await t.evaluate("({s:state.bz27.b1,r:km27Admit('1',2),c:state.coins})");
    check('2.15 bilinçli çıkış sonrası giriş yeni ücret', lv.r.ok && !lv.r.again && lv.c === idle.c - 550, lv);
  });
  await session(br, S({ ...lv60, coins: 300 }), async (a) => {
    const { t } = a; await a.boot();
    const r = await t.evaluate("(()=>{state.coins=300;return {r:km27Admit('1',2),c:state.coins,s:state.bz27&&state.bz27.b1}})()");
    check('2.16 yetersiz altın: red, bakiye ve kayıt aynı', !r.r.ok && r.r.why === 'gold' && r.c === 300 && !r.s, r);
    const r1 = await t.evaluate("(()=>({r:km27Admit('1',1),c:state.coins}))()");
    check('2.17 1. bölge ücretsiz', r1.r.ok && r1.r.fee === 0 && r1.c === 300, r1);
  });

  // ---------------------------------------------------------------- 3: B2 günlük hak, B1'den ayrı
  await session(br, S(lv60), async (a) => {
    const { t } = a; await a.boot();
    await t.evaluate("km27Menu('2')"); await t.waitForTimeout(200);
    const t0 = await t.evaluate("$('km27B2Left').textContent"); check('3.1 Gelişim hakkı 2/2 (VIP0)', t0 === '2/2', t0);
    const seq = await t.evaluate("(()=>{const c0=state.coins,o=[];o.push(km27Admit('2',1));km27Leave('2');o.push(km27Admit('2',2));km27Leave('2');o.push(km27Admit('2',1));return {o,left:km27B2Left(),c0,c:state.coins,b1:state.bz27.b1}})()");
    check('3.2 iki giriş, üçüncüsü red; altın harcanmaz; B1 etkilenmez', seq.o[0].ok && seq.o[1].ok && !seq.o[2].ok && seq.o[2].why === 'rights' && seq.left === 0 && seq.c === seq.c0 && !seq.b1, seq);
    await t.evaluate("km27Leave('2')"); await t.evaluate("km27Admit('1',1)");
    await t.evaluate("(()=>{const z=state.bz27;z.b2d.used=1;state.bz27=z;})()");
    const e = await t.evaluate("km27Admit('2',1)"); check('3.3 kalan 1 hakla giriş', e.ok, e);
    const m0 = await t.evaluate('state.materials');
    const g = await fight(a, 'bz2_b050');
    const m1 = await t.evaluate('({m:state.materials,log:state.bz27.log.at(-1)})');
    check('3.4 B2 Sv50 zafer: toz ≥ 2+1 (taban) ve ≤ taban+ek', g.st === 'won' && m1.m - m0 >= 4 && m1.m - m0 <= 4 + 2 * 2 && m1.log.z === '2', { g, m0, m1 });
    const cd = await t.evaluate("km3101Status(KM3102_BOSSES.find(d=>d.id==='bz2_b050'),state.bossLife).cooldown");
    check('3.5 Sv50 yeniden doğma 600 sn, B1 sayacından ayrı', cd > 580 && cd <= 600 && (await t.evaluate("km3101Status(KM3102_BOSSES.find(d=>d.id==='bz1_b050'),state.bossLife).cooldown")) === 0, cd);
    // B207: B2 malzemesi (ruh tozu) gerçek yükseltmede harcanır
    const up = await t.evaluate("(()=>{state.coins=Math.max(state.coins,100000);const slot=KM332_SLOT_ORDER.find(k=>state.equipment[k]&&km218ForgePlan(state.equipment[k]));if(!slot)return {slot:null};km332Enhance(state.equipment[slot]);km325RewardQueue.length=0;const plan=km218ForgePlan(state.equipment[slot]),m0=state.materials,l0=km335Lv(slot);const r=km332Enhance(state.equipment[slot]);return {slot,cost:plan&&plan.wallet.dust,m0,m1:state.materials,l0,l1:km335Lv(slot),ok:!!r}})()");
    check('3.7 B2 tozu yükseltmede harcanır (toz plan kadar azalır, yuva seviyesi +1; ilk yükseltmenin yan görev ödülü ayrı)', up.slot && up.ok && up.cost > 0 && up.m0 - up.m1 === up.cost && up.l1 === up.l0 + 1, up);
    await a.setAbs(14 * 3600000 + 1000);
    const nd = await t.evaluate('km27B2Left()'); check('3.6 ertesi gün hak 2', nd === 2, nd);
  });

  // ---------------------------------------------------------------- 4: B3 kişisel ortak hak, bilet 4, 2 hak
  await session(br, S({ ...lv60, bossWallet: undefined, bossLife: undefined }), async (a) => {
    const { t } = a; await a.boot();
    const w0 = await t.evaluate('({w:km3103Wallet(state),p:km3101Status(KM388_DUNGEON,state.bossLife)})');
    check('4.1 yeni oyuncu: günlük bilet 4, kişisel hak 2', w0.w.tickets === 4 && w0.p.remaining === 2, w0);
    await t.evaluate("km3106Menu('boss','individual')"); await t.waitForTimeout(300);
    const txt = await t.evaluate("$('modalBody').innerText");
    check('4.1b eski kişisel boss ekranı yeni kuralı yazar (2 hak, günlük 4 bilet)', /Günlük 2 hak/.test(txt) && !/Günlük 3 hak/.test(txt) && /günlük 4, en çok 6/.test(txt), txt.slice(0, 500));
    await t.evaluate("km27Menu('3')"); await t.waitForTimeout(200);
    await t.screenshot({ path: `${out}/b3-${width}.jpg`, quality: 60 });
    const rows = await t.evaluate("[...document.querySelectorAll('[data-km27go]')].map(b=>[b.dataset.km27go,b.disabled])");
    check('4.2 Mühür Denemesi + Sv≤60 kişisel bosslar açık, üstü kapalı', rows[0][0] === 'seal_trial' && rows.filter((r) => !r[1]).map((r) => r[0]).join() === 'seal_trial,bz3_b020,bz3_b035,bz3_b050', rows);
    const g = await fight(a, 'bz3_b035');
    const w1 = await t.evaluate('({w:km3103Wallet(state),p:km3101Status(KM388_DUNGEON,state.bossLife),k:Object.keys(state.bossLife)})');
    check('4.3 B3 zafer: 2 bilet, ortak havuz seal_trial 1 hak düştü', g.st === 'won' && w1.w.tickets === 2 && w1.p.remaining === 1 && !w1.k.includes('bz3_b035'), { g, w1 });
    const g2 = await fight(a, 'seal_trial');
    const w2 = await t.evaluate('({w:km3103Wallet(state),p:km3101Status(KM388_DUNGEON,state.bossLife)})');
    check('4.4 Mühür Denemesi aynı havuzdan: hak 0, bilet 0', g2.st === 'won' && w2.p.remaining === 0 && w2.w.tickets === 0, { g2, w2 });
    const g3 = await fight(a, 'bz3_b020'); check('4.5 hak bitince kişisel boss başlamaz', !g3.ok, g3);
    await a.setAbs(14 * 3600000 + 1000);
    const nd = await t.evaluate('({w:km3103Wallet(state),p:km3101Status(KM388_DUNGEON,state.bossLife)})');
    check('4.6 ertesi gün: bilet 4, hak 2', nd.w.tickets === 4 && nd.p.remaining === 2, nd);
  });
  await session(br, S({ ...lv60, bossWallet: { day: tday - 1, tickets: 6, cards: 0, lastAt: 0, giftDay: -1 } }), async (a) => {
    const { t } = a; await a.boot();
    const w = await t.evaluate('km3103Wallet(state)');
    check('4.7 kazanılmış bilet silinmez: eski 6 bilet yeni günde 6 kalır', w.tickets === 6, w);
    const cal = await t.evaluate("(()=>{const r0=km205Rows().find(r=>r.id==='seal_trial');const l=km3101San(state.bossLife);l.seal_trial={...km3101Status(KM388_DUNGEON,state.bossLife).row,used:2};state.bossLife=l;const r1=km205Rows().find(r=>r.id==='seal_trial');return {r0:{g:r0.group,t:r0.text},r1:{g:r1.group,t:r1.text}}})()");
    check('4.8 takvim: Hak 2/2 · Bilet 6 (x/4 yok); hak bitince 6 biletle bile etkin değil', cal.r0.g === 'active' && /Hak 2\/2 · Bilet 6/.test(cal.r0.t) && !/\/4/.test(cal.r0.t) && cal.r1.g === 'done' && /Hak 0\/2/.test(cal.r1.t), cal);
  });

  // ---------------------------------------------------------------- 5: kayıt güvenliği, ganimet dağılımı
  await session(br, S(lv60), async (a) => {
    const { t } = a; await a.boot();
    // Yükleme yolu km27San'dan geçer: kurcalanmış alan aynı işlevle temizlenir (tam kayıt kurcalaması oyunun kayıt doğrulamasında ayrıca durur).
    const z = await t.evaluate("(()=>{state.bz27=km27San({b1:{reg:9,at:-1,last:'x'},b2:{reg:1,at:5,last:2},b2d:{day:1e9,used:-5},log:[{b:'<img src=x onerror=window.__x=1>',g:-4,s:99}]});save(false,null,true);return state.bz27})()");
    check('5.1 kurcalanmış bz27: geçersiz giriş silinir, eksi/aşırı değerler kırpılır', z.b1 === null && z.b2 === null && z.b2d.used === 0 && z.log[0].g === 0 && z.log[0].s === 5, z);
    await t.evaluate("km27Menu('1')"); await t.waitForTimeout(300);
    const html = await t.evaluate("({img:!!$('modalBody').querySelector('img[src=x]'),x:window.__x||0})");
    check('5.2 günlükteki metin HTML olarak işlenmez', !html.img && !html.x, html);
    const d = await t.evaluate(`(()=>{let s=1;const u=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};const o={};for(const z of ['1','2','3']){const def=KM27_DEFS.find(d=>d.bz===z&&d.level===150);let g=0,r5=0,st=0;for(let i=0;i<20000;i++){const r=km27Loot(def,u);if(r.slot)g++;if(r.rarity===5){r5++;st+=r.stars>0}}o[z]={g:g/200,r5:r5/200}}return o})()`);
    check('5.3 ekipman oranı ≈ %30/%40/%70 (20000 deneme, ±2)', Math.abs(d['1'].g - 30) < 2 && Math.abs(d['2'].g - 40) < 2 && Math.abs(d['3'].g - 70) < 2, d);
    const ill = await t.evaluate("(()=>{const def=KM27_DEFS.find(d=>d.bz==='3'&&d.level===20);let bad=0;for(let i=0;i<5000;i++){const r=km27Loot(def,Math.random);if(r.stars>0&&km3163Tier(20)<3)bad++}return bad})()");
    check('5.4 yasal olmayan yıldız çıkmaz (düşük kademe)', ill === 0, ill);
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
