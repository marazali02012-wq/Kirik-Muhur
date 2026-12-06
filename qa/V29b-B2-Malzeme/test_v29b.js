// V29b — B2 Gelişim Zindanı gerçek malzemeleri (Geliştirme Taşı, Kanat Özü, Evrim Özü, Mücevher): gerçek oyun (Chromium).
// Oyunun kendi fonksiyonları (km27Loot, km388Start, km332Enhance, km3134Change, km334PetUp, save/boot).
// Sentetik kısımlar: kayıttaki başlangıç değerleri, boss canını 1'e indirme, zarı km27Rand ile sabitleme (yalnız 5.x).
// usage: node test_v29b.js <v29b.html> <seed.json> <width> <outdir>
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
  const lv60 = { level: 60, xp: 0, coins: 200000, materials: 500, autoBattle: false, cap106: { born: tday - 100, bank: 0, v: 29 } };
  const X = { 'KM-B020': ['upgrade_stone', 'pet_evo'], 'KM-B035': ['upgrade_stone', 'gem'], 'KM-B050': ['upgrade_stone', 'wing_essence'], 'KM-B065': ['upgrade_stone', 'mount_evo'], 'KM-B080': ['gem', 'pet_evo'], 'KM-B100': ['upgrade_stone', 'wing_essence'], 'KM-B125': ['gem', 'mount_evo'], 'KM-B150': ['wing_essence', 'pet_evo'] };

  // ---------------------------------------------------------------- 1: ganimet kuralı (oyunun km27Loot'u, 20 000 zar)
  await session(br, S(lv60), async (a) => {
    const { t } = a; await a.boot();
    const tab = await t.evaluate('JSON.parse(JSON.stringify(KM29_B2X))');
    check('1.0 aile havuzu = sunucu km_boss_catalog.b2_extras', JSON.stringify(tab) === JSON.stringify(X), tab);
    const d = await t.evaluate(`(()=>{const u=Math.random;const o={};
      for(const z of ['1','2','3']){const defs=KM27_DEFS.filter(d=>d.bz===z);let n=0,m=0,bad=0,dustX=0;const per={};
        for(const def of defs)for(let i=0;i<2500;i++){const r=km27Loot(def,u);n++;const ms=r.mats||[];m+=ms.length;
          for(const k of ms){per[k]=(per[k]||0)+1;if(z!=='2'||!(KM29_B2X[def.fam]||[]).includes(k))bad++;}
          const lv=def.level,L=KM27_LOOT[z];if(r.dust!==L.mb+Math.floor(lv/50)*L.m50)dustX++;}
        o[z]={n,m,bad,dustX,per,ex:KM27_LOOT[z].ex}}return o})()`);
    check('1.1 B1/B3 malzeme vermez; B2 yalnız kendi ailesinin türlerini verir', d['1'].m === 0 && d['3'].m === 0 && d['2'].bad === 0 && d['2'].m > 0, d);
    const rate = d['2'].m / (d['2'].n * 2);
    check('1.2 B2 zar oranı ≈ ex (%' + d['2'].ex + ') ±1,5 puan (40 000 zar, Math.random)', Math.abs(rate * 100 - d['2'].ex) < 1.5, { rate, ex: d['2'].ex });
    check('1.3 ruh tozu artık ek zar içermez (taban + Sv/50 kademesi)', d['1'].dustX === 0 && d['2'].dustX === 0 && d['3'].dustX === 0, d);
    check('1.4 beş tür de düşer', ['upgrade_stone', 'wing_essence', 'pet_evo', 'mount_evo', 'gem'].every((k) => d['2'].per[k] > 0), d['2'].per);
  });

  // ---------------------------------------------------------------- 2: gerçek B2 zaferi → çantaya malzeme, zafer ekranı, kayıt
  await session(br, S(lv60), async (a) => {
    const { t } = a; await a.boot();
    await t.evaluate("km27Menu('2')"); await t.waitForTimeout(250);
    const bag0 = await t.evaluate("($('km28Bag')||$('km29Bag')||{}).textContent||''");
    check('2.0 B2 menüsünde çanta satırı (0 adet)', /Geliştirme Taşı 0/.test(bag0) && /Kanat Özü 0/.test(bag0), bag0);
    await t.screenshot({ path: `${out}/b2-menu-${width}.jpg`, quality: 60 });
    await t.evaluate('closeModal()');
    const adm = await t.evaluate("km27Admit('2',1)"); check('2.1 B2 girişi', adm.ok, adm);
    await t.evaluate('window.__r=km27Rand;km27Rand=()=>0.01');   // sentetik: her zar başarılı (yalnız bu savaş)
    const m0 = await t.evaluate('({m:JSON.parse(JSON.stringify(km29MatSan(state.mat29))),dust:state.materials})');
    const ok = await t.evaluate("(async()=>!!(await km388Start(KM3102_BOSSES.find(d=>d.id==='bz2_b050'))))()");
    await t.waitForFunction("km388Run?.status==='active'&&state.enemies.length>0", null, { timeout: 30000 });
    for (let i = 0; i < 160; i++) {
      const s = await t.evaluate("(()=>{if(!km388Run||km388Run.status!=='active')return km388Run?km388Run.status:'none';state.paused=false;state.autoBattle=true;state.player.hp=state.player.maxHp;for(const e of state.enemies)if(!e.dead)e.hp=Math.min(e.hp,1);return 'active'})()");
      if (s !== 'active') break; await t.waitForTimeout(250);
    }
    await t.waitForTimeout(800);
    const rw = await t.evaluate('({st:km388Run&&km388Run.status,rw:km388Run&&JSON.parse(JSON.stringify(km388Run.reward||{}))})');
    await t.evaluate('km388Panel()'); await t.waitForTimeout(400);
    const txt = await t.evaluate('document.body.innerText');
    await t.screenshot({ path: `${out}/b2-zafer-${width}.jpg`, quality: 60 });
    await t.evaluate('km27Rand=window.__r');
    await a.settle(); for (let i = 0; i < 30 && await t.evaluate('!!km388Run'); i++) { await t.evaluate('(()=>{try{closeModal()}catch(e){};const b=document.querySelector("#km388Leave,#km388Exit,#km3107Ok");if(b)b.click()})()'); await t.waitForTimeout(250); }
    const m1 = await t.evaluate('({m:km29MatSan(state.mat29),dust:state.materials})');
    check('2.2 Sv50 B2 (KM-B050) zafer: Geliştirme Taşı +1, Kanat Özü +1', ok && rw.st === 'won' && JSON.stringify(rw.rw.mats) === JSON.stringify(['upgrade_stone', 'wing_essence'])
      && m1.m.upgrade_stone === m0.m.upgrade_stone + 1 && m1.m.wing_essence === m0.m.wing_essence + 1, { rw, m0, m1 });
    check('2.3 zafer ekranında malzeme adları', /Geliştirme Taşı/.test(txt) && /Kanat Özü/.test(txt), txt.slice(0, 300));
    await t.evaluate('save(false,null,true)');
    const disk = await a.saved();
    check('2.4 diskte mat29', disk.mat29 && disk.mat29.upgrade_stone === m1.m.upgrade_stone && disk.mat29.wing_essence === m1.m.wing_essence, disk.mat29);
    await a.reload(false);
    const m2 = await t.evaluate('km29MatSan(state.mat29)');
    check('2.5 yeniden açılış: malzeme korunur', m2.upgrade_stone === m1.m.upgrade_stone && m2.wing_essence === m1.m.wing_essence, m2);
  });

  // ---------------------------------------------------------------- 3: kullanım — ekipman, kanat, Ruh Tilkisi/binek, mücevher
  const useSave = S({ ...lv60, mat29: { upgrade_stone: 1, wing_essence: 1, pet_evo: 1, mount_evo: 1 }, look134: { wings: { feather: 1 } }, petOpen: true, petLv: 1, mountOpen: true, mountLv: 1 });
  await session(br, useSave, async (a) => {
    const { t } = a; await a.boot();
    const f = await t.evaluate(`(()=>{const slot=KM332_SLOT_ORDER.find(k=>state.equipment[k]&&km218ForgePlan(state.equipment[k]));if(!slot)return {slot:null};
      km325RewardQueue.length=0;const p1=km218ForgePlan(state.equipment[slot]),m0=state.materials,s0=km29MatSan(state.mat29).upgrade_stone,l0=km335Lv(slot);
      const r1=km332Enhance(state.equipment[slot]);km325RewardQueue.length=0;const m1=state.materials,s1=km29MatSan(state.mat29).upgrade_stone;
      const p2=km218ForgePlan(state.equipment[slot]);const r2=km332Enhance(state.equipment[slot]);km325RewardQueue.length=0;
      return {slot,p1:{dust:p1.dust,stones:p1.stones},p2:{dust:p2.dust,stones:p2.stones},m0,m1,m2:state.materials,s0,s1,l0,l2:km335Lv(slot),r1:!!r1,r2:!!r2}})()`);
    check('3.1 ekipman: taş varken adım tozsuz (taş −1; ilk yükseltmenin yan görev tozu ayrı), taş bitince toz ödenir', f.slot && f.r1 && f.r2 && f.p1.stones === 1 && f.p1.dust === 0 && f.m1 >= f.m0 && f.s1 === f.s0 - 1
      && f.p2.stones === 0 && f.p2.dust > 0 && f.m1 - f.m2 === f.p2.dust && f.l2 === f.l0 + 2, f);
    const w = await t.evaluate(`(()=>{const d0=state.materials,c0=state.coins,e0=km29MatSan(state.mat29).wing_essence;const r1=km3134Change('wing','up','feather');
      const d1=state.materials,e1=km29MatSan(state.mat29).wing_essence;const r2=km3134Change('wing','up','feather');
      return {r1,r2,d0,d1,d2:state.materials,c0,c2:state.coins,e0,e1,lv:km3134San(state.look134).wings.feather}})()`);
    check('3.2 kanat: öz varken 1→2 tozsuz (öz −1), 2→3 toz 10 ödenir; altın her adımda', w.r1 && w.r2 && w.d1 === w.d0 && w.e1 === w.e0 - 1 && w.d0 - w.d2 === 10 && w.c0 - w.c2 === 60 + 120 && w.lv === 3, w);
    const p = await t.evaluate(`(()=>{const o={};for(const k of ['pet','mount']){const key=k==='pet'?'petLv':'mountLv',mk=k==='pet'?'pet_evo':'mount_evo';
      const d0=state.materials,e0=km29MatSan(state.mat29)[mk],can=km334CanUp(k),r1=km334PetUp(k),d1=state.materials,e1=km29MatSan(state.mat29)[mk];
      const r2=km334PetUp(k);o[k]={can,r1,r2,d0,d1,d2:state.materials,e0,e1,lv:state[key]};}return o})()`);
    check('3.3 Ruh Tilkisi/binek: evrim özü adımı tozsuz öder, sonraki adım toz (2·Sv)', ['pet', 'mount'].every((k) => { const x = p[k]; return x.can && x.r1 && x.r2 && x.d1 === x.d0 && x.e1 === x.e0 - 1 && x.d1 - x.d2 === 4 && x.lv === 3; }), p);
    const g = await t.evaluate(`(()=>{const b0=JSON.stringify(km3133San(state.gem133).bag);let s=3;const u=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};
      const got=km29MatGrant(state,['gem','gem','gem'],u);const bag=km3133San(state.gem133).bag;return {b0,got,bag}})()`);
    const nGem = Object.values(g.bag).reduce((x, y) => x + y, 0) - Object.values(JSON.parse(g.b0)).reduce((x, y) => x + y, 0);
    check('3.4 mücevher: taş çantasına 3 adet 1. seviye', nGem === 3 && g.got.every((id) => /^(atk|def|hp)1$/.test(id)), g);
    await t.evaluate("km27Menu('2')"); await t.waitForTimeout(250);
    const bag = await t.evaluate("($('km29Bag')||{}).textContent||''");
    check('3.5 çanta satırı güncel (taş 0, öz 0)', /Geliştirme Taşı 0/.test(bag) && /Kanat Özü 0/.test(bag), bag);
  });

  // ---------------------------------------------------------------- 4: kurcalanmış kayıt
  await session(br, S({ ...lv60, mat29: { upgrade_stone: -5, wing_essence: 1e9, pet_evo: '7', mount_evo: 2.5, hack: 99 } }), async (a) => {
    const { t } = a; await a.boot();
    const m = await t.evaluate('JSON.parse(JSON.stringify(state.mat29))');
    check('4.1 negatif/kesirli → 0, sayısal metin sayıya (oyunun diğer San kuralı gibi), aşırı → 9999, bilinmeyen alan atılır', m.upgrade_stone === 0 && m.wing_essence === 9999 && m.pet_evo === 7 && m.mount_evo === 0 && !('hack' in m), m);
  });
  await session(br, S({ ...lv60, mat29: undefined }), async (a) => {
    const { t } = a; await a.boot();
    const m = await t.evaluate('JSON.parse(JSON.stringify(km29MatSan(state.mat29)))');
    check('4.2 eski (V27/V29) kayıt: mat29 yok → tümü 0, açılış hatasız', Object.values(m).every((x) => x === 0), m);
  });

  await br.close();
  check('sayfa hatası yok', R.errors.length === 0, R.errors.slice(0, 3));
  R.summary = `${R.results.filter((x) => x.ok).length}/${R.results.length}`;
  fs.writeFileSync(`${out}/sonuc-${width}.json`, JSON.stringify(R, null, 1));
  console.log('SONUC', width, R.summary);
  process.exit(R.results.every((x) => x.ok) ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(2); });
