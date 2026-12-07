/* Kırık Mühür C01 — V30a motor bağlayıcısı (izole aday). km_c01_core.js'den SONRA yüklenir.
 * Mevcut fonksiyonlar silinmez; aynı adla sarılır (projede kullanılan desen).
 * Kayıt anahtarı eklenmez/değiştirilmez: renk ve makbuz, zaten kaydedilen state.gear eşya nesnesinin içinde tutulur.
 */
(function () {
  'use strict';
  const C = globalThis.KMC01;
  if (!C) throw Error('KMC01 core yok');
  const audit = globalThis.kmC01Audit = [];
  const guard = { busy: false, tokens: new Set(), last: null };

  // ---- 1) Doğrudan ödül yollarında yıldız sınırı (boss B1/B2/B3, kule katı, kule günlük) ----
  function clamp(loot, source) {
    const r = C.clampDirect(loot, source);
    if (r && r.c01Clamped) { audit.push(Object.assign({ at: Date.now() }, r.c01Clamped)); const o = Object.assign({}, r); delete o.c01Clamped; return o; }
    return r;
  }
  const base27Loot = km27Loot;
  km27Loot = function (def, u) { return clamp(base27Loot.apply(this, arguments), 'boss:b' + (def && def.bz)); };
  const base3107Loot = km3107Loot;
  km3107Loot = function (def) { return clamp(base3107Loot.apply(this, arguments), 'run:' + (def && (def.kind || def.bz))); };
  const baseDaily = km3163DailyGear;
  km3163DailyGear = function () { const r = baseDaily.apply(this, arguments); return r ? clamp(r, 'tower-daily') : r; };

  // ---- 2) Onaysız tarifler: eski menüde 3★→4★ (rar 8) ve 4★→5★ (rar 9) kapalı ----
  const baseRecipe = km3162Recipe;
  km3162Recipe = function (slot, tier, rar) {
    const r = baseRecipe.apply(this, arguments);
    if (r && rar >= 8) { r.locked = true; r.c01Pending = true; }
    return r;
  };
  const baseFuse = km3162Fuse;
  km3162Fuse = function (slot, tier, rar, ids) {
    if (rar >= 8) return null;
    if (rar === 7) { const x = kmC01Fuse(ids, null); if (x.ok) { syncUI(); notify('Füzyon tamamlandı: ' + itemdefs[x.uid].name); } else kmC01Notify(x); return x.ok ? x.uid : null; }
    return baseFuse.apply(this, arguments);
  };

  // ---- 3) Renk ekseni: görüntü türetilir, eski kayıt yazılmaz ----
  const baseQuality = km3164Quality, baseColor = km3164Color, baseAttr = kmGearStarAttr;
  km3164Quality = function (d) { return C.starsOf(d) ? C.qualityLabel(d) : baseQuality(d); };
  km3164Color = function (d) { return C.starsOf(d) ? C.colorInfo(d).hex : baseColor(d); };
  kmGearStarAttr = function (d) { const a = baseAttr(d); return a ? a + ' data-km-c="' + C.colorOf(d) + '"' : a; };

  // Kayıttan okunurken renk ve makbuz alanları korunur (yalnız geçerli değerler).
  const baseRegister = km332Register;
  km332Register = function (g) {
    baseRegister.apply(this, arguments);
    if (!g || typeof g !== 'object') return;
    for (const [uid, v] of Object.entries(g)) {
      const d = state.gear[uid];
      if (!d || !v || typeof v !== 'object') continue;
      const derived = C.colorOf(Object.assign({}, d, { color: undefined }));
      const outOk = C.RECIPES.some(r => C.isActive(r) && r.output.color === v.color && r.output.stars === C.starsOf(d));
      if (C.validColor(v.color) && C.starsOf(d) && (v.color === derived || outOk)) d.color = v.color;
      const c = v.c01;
      if (c && typeof c === 'object' && typeof c.r === 'string' && /^c01-[a-z0-9-]{1,60}$/.test(c.r))
        d.c01 = { r: c.r, recipe: String(c.recipe || '').replace(/[^a-z0-9_]/g, '').slice(0, 24), at: Number.isSafeInteger(c.at) ? c.at : 0, n: Number.isSafeInteger(c.n) ? c.n : 0 };
    }
  };

  // ---- 4) Füzyon işlemi (mevcut cüzdan, kimlik ve kayıt fonksiyonları ile) ----
  function ctxFor() {
    return {
      item: id => (typeof id === 'string' && state.gear && state.gear[id] && itemdefs[id] === state.gear[id]) ? itemdefs[id] : null,
      equipped: id => km332Equipped(id),
      inBag: id => state.inv.filter(x => x === id).length === 1,
      engineOk: (id, slot, tier) => km3162Eligible(id, slot, tier, 7),
      stones: () => 0
    };
  }
  function kmC01Fuse(ids, token) {
    if (!km3134Can()) return { ok: false, code: 'BUSY_GAME' };
    if (!km3162Open()) return { ok: false, code: 'LOCKED' };
    const first = Array.isArray(ids) && typeof ids[0] === 'string' && state.gear && state.gear[ids[0]];
    const er = first && km3162Recipe(first.slot, first.tier, 7);
    if (first && (!er || er.locked)) return { ok: false, code: 'LEVEL' };
    let plan = null, next = null;
    const io = {
      snapshot: () => ({ inv: state.inv.slice(), gear: Object.assign({}, state.gear), seq: state.gearSeq, coins: state.coins, dust: state.materials }),
      restore: s => {
        for (const id of Object.keys(state.gear)) if (!s.gear[id]) delete itemdefs[id];
        state.inv = s.inv; state.gear = s.gear; state.gearSeq = s.seq; state.coins = s.coins; state.materials = s.dust;
        for (const [id, d] of Object.entries(s.gear)) itemdefs[id] = d;
      },
      pay: () => {
        if (!er || !km209Funds(state, er.gold, er.dust)) return false;
        plan = km213WalletPlan(state, 'fusion', er.gold, er.dust); next = km238FusionSeq(state);
        return !!plan && next !== null && km213WalletApply(state, plan);
      },
      consume: list => { for (const id of list) { state.inv.splice(state.inv.indexOf(id), 1); delete state.gear[id]; delete itemdefs[id]; } },
      make: o => { state.gearSeq = next - 1; const uid = km332Make(o.slot, o.tier, o.rarity, o.stars); if (C.starsOf(itemdefs[uid]) !== o.stars) return null; itemdefs[uid].color = o.color; state.inv.push(uid); return uid; },
      stamp: (uid, r) => { itemdefs[uid].c01 = { r: r.id, recipe: r.recipe, at: r.at, n: r.inputs.length }; },
      save: () => !!save(false, null, true),
      now: () => Date.now()
    };
    return C.fuse('red2_red3', ids, ctxFor(), io, guard, token);
  }
  const MSG = { COUNT: 'Tam 5 kırmızı 2★ eşya seç', DUPLICATE: 'Aynı eşya iki kez seçilemez', STARS: 'Yalnız 2★ eşya', COLOR: 'Yalnız kırmızı eşya', SLOT: 'Aynı yuva gerekli', TIER: 'Aynı kademe gerekli', TIER_MIN: 'Kademe 5+ gerekli', ENGINE: 'Eşya kullanılamaz (kuşanılmış/güçlendirilmiş/depoda/sınıf dışı)', EQUIPPED: 'Kuşanılmış eşya kullanılamaz', NOT_IN_BAG: 'Eşya çantada değil', MISSING: 'Eşya bulunamadı', RECIPE_PENDING: 'Tarif onay bekliyor', FUNDS: 'Altın veya ruh tozu yetersiz', SAVE: 'Kayıt doğrulanamadı • füzyon iptal', BUSY: 'İşlem sürüyor', REPLAY: 'Bu füzyon zaten yapıldı', LEVEL: 'Seviye şartı eksik', LOCKED: 'Sv12 ve 10. ana görev gerekli', BUSY_GAME: 'Şu an füzyon yapılamaz' };
  function kmC01Notify(x) { if (!x.ok) notify(MSG[x.code] || ('Füzyon reddedildi: ' + x.code)); }

  // ---- 5) Ayrı Yıldız Füzyonu ekranı ----
  const SLOTS = KM332_SLOT_ORDER;
  const ui = { recipe: 'red2_red3', slot: null, tier: null, sel: [], last: null, token: null };
  function eligible(slot, tier) { return state.inv.filter(id => { const d = ctxFor().item(id); return !!d && C.starsOf(d) === 2 && C.colorOf(d) === 'kirmizi' && d.slot === slot && d.tier === tier && km3162Eligible(id, slot, tier, 7); }); }
  function groups() {
    const m = new Map();
    for (const id of state.inv) { const d = ctxFor().item(id); if (!d || C.starsOf(d) !== 2 || C.colorOf(d) !== 'kirmizi' || !km3162Eligible(id, d.slot, d.tier, 7)) continue; const k = d.slot + ':' + d.tier; m.set(k, (m.get(k) || 0) + 1); }
    return m;
  }
  function esc(s) { return km364Escape(s); }
  function card(d) { return `<span class="km3162icon" ${kmGearStarAttr(d)} style="--rare:${km3164Color(d)};position:relative">${km357Icon(d)}${C.starsOf(d) ? `<b class="km3164stars">${kmGearPips(d)}</b>` : ''}</span>`; }
  function pendingCard(r) {
    const q = v => v === null || v === undefined ? '<i>onay bekliyor</i>' : esc(String(v));
    return `<div class="kmC01pending"><b>🔒 ${esc(r.title)}</b><dl>
      <dt>Girdi</dt><dd>${q(r.input.count)} × ${esc(C.COLOR_BY_ID[r.input.color]?.name || '')} ${r.input.stars ? r.input.stars + '★' : q(null)}</dd>
      <dt>Hedef</dt><dd>${esc(C.COLOR_BY_ID[r.output.color]?.name || '')} ${r.output.stars ? r.output.stars + '★' : q(null)}</dd>
      <dt>Taş</dt><dd>${r.stone ? esc(r.stone.name) + ' × ' + q(r.stone.count) : '—'}</dd>
      <dt>Başarı</dt><dd>${r.successRate === null ? q(null) : '%' + Math.round(r.successRate * 100)}</dd>
      <dt>Koşul</dt><dd>${q(r.minLevel === undefined ? null : r.minLevel)}</dd></dl>
      <small>Bu tarif kullanıcı onayı olmadan üretime açılmaz.</small></div>`;
  }
  function kmC01UI() {
    if (!km3134Can()) return;
    const body = $('modalBody'), el = $('modal');
    const g = groups();
    if (!ui.slot || !g.has(ui.slot + ':' + ui.tier)) {
      // Önce 5+ eşyası olan (füzyona hazır) grup, sonra yuva sırası, sonra yüksek kademe.
      const firstKey = [...g.keys()].sort((a, b) => (g.get(b) >= 5) - (g.get(a) >= 5) || SLOTS.indexOf(a.split(':')[0]) - SLOTS.indexOf(b.split(':')[0]) || (+b.split(':')[1]) - (+a.split(':')[1]))[0];
      if (firstKey) { ui.slot = firstKey.split(':')[0]; ui.tier = +firstKey.split(':')[1]; } else if (!ui.slot) { ui.slot = 'weapon'; ui.tier = Math.max(5, km3163Tier(state.level)); }
    }
    const r = C.recipe(ui.recipe), active = C.isActive(r);
    const er = km3162Recipe(ui.slot, ui.tier, 7), pool = eligible(ui.slot, ui.tier), open = km3162Open() && er && !er.locked;
    ui.sel = ui.sel.filter((id, i, a) => pool.includes(id) && a.indexOf(id) === i).slice(0, 5);
    const funds = er && km209Funds(state, er.gold, er.dust);
    const ready = active && open && ui.sel.length === 5 && funds && !guard.busy;
    const out = er ? Object.assign({}, er.output, { color: 'kirmizi' }) : null;
    state.paused = true; km395Release(); km3128Direct = null;
    el.classList.remove('hidden', 'km364open', 'km3106open', 'rewardVisible');
    body.classList.remove('km364', 'km3106body', 'worldpanel', 'rewardPanel', 'km3141skills'); el.onclick = null;
    const last = ui.last && state.inv.includes(ui.last.uid) && itemdefs[ui.last.uid];
    const tiers = [...new Set([...g.keys()].filter(k => k.startsWith(ui.slot + ':')).map(k => +k.split(':')[1]))].sort((a, b) => a - b);
    if (!tiers.includes(ui.tier)) tiers.push(ui.tier);
    body.innerHTML = `<section class="km3162 kmC01" data-kmc01="screen"><div class="km3146head"><h1>YILDIZ FÜZYONU</h1><button class="outlined" id="kmC01Close" aria-label="Oyuna dön">×</button></div>
<nav class="km3162nav"><button id="kmC01Back">‹ Donanım füzyonu</button><button id="kmC01Bag">Çanta</button></nav>
<div class="kmC01tabs" role="tablist">${C.RECIPES.filter(x => x.family === 'normal').map(x => `<button role="tab" data-kmc01r="${x.id}" aria-selected="${x.id === ui.recipe}" class="${C.isActive(x) ? '' : 'locked'}">${C.isActive(x) ? '' : '🔒 '}${esc(x.title.replace(' + Rün Taşı', ''))}</button>`).join('')}</div>
${!active ? pendingCard(r) : `${!km3162Open() ? '<p class="km3162warn">Sv12 ve 10. ana görev tamamlanmalı.</p>' : er && er.locked ? `<p class="km3162warn">${er.c01Peri ? 'Peri ' + er.c01Peri + ' gerekli.' : 'K5+ · Seçilen eşya için Sv' + er.output.req + ' gerekli.'}</p>` : ''}
<div class="km3162slots kmC01slots">${SLOTS.map(k => { const n = [...g.entries()].filter(([key]) => key.startsWith(k + ':')).reduce((a, [, v]) => a + v, 0); return `<button data-kmc01slot="${k}" aria-pressed="${k === ui.slot}">${KM332_SLOTS[k].n}<small>${n}</small></button>`; }).join('')}</div>
<label class="kmC01tier">Kademe<select id="kmC01Tier">${tiers.map(t => `<option value="${t}" ${t === ui.tier ? 'selected' : ''}>K${t} · Sv${km3163Req(t)} · ${KM332_TIER[t]} (${g.get(ui.slot + ':' + t) || 0})</option>`).join('')}</select></label>
<div class="km3162altar">${out ? card(out) : ''}<b>${out ? esc(out.name) + ' · ' + C.qualityLabel(out) : ''}</b><small>${out ? `ATK +${out.atk} · DEF +${out.def} · Sv${out.req}` : ''}</small></div><div class="km3162stem"></div>
<div class="km3162inputs" style="--count:5">${[0, 1, 2, 3, 4].map(i => { const d = itemdefs[ui.sel[i]]; return `<button data-kmc01rm="${i}" ${d ? '' : 'disabled'} aria-label="${d ? 'Malzemeyi çıkar' : 'Boş yuva'}">${d ? card(d) : '<span class="km3162empty">+</span>'}</button>`; }).join('')}</div>
<div class="km3162cost"><b>Kırmızı 2★ ${ui.sel.length}/5</b><span>${ready ? 'Başarı: %100' : !open ? 'Kilitli' : ui.sel.length < 5 ? 'Malzeme eksik' : 'Kaynak eksik'}</span><small>Altın ${state.coins}/${er ? er.gold : 0} · Ruh tozu ${state.materials}/${er ? er.dust : 0}</small></div>
<div class="km3162actions"><button id="kmC01Quick" ${open && pool.length ? '' : 'disabled'}>Hızlı ekle</button><button class="primary" id="kmC01Do" ${ready ? '' : 'disabled'}>Füzyon yap</button></div>
${last ? `<div class="km3162result kmC01receipt" data-kmc01receipt="${esc(ui.last.receipt.id)}">${card(last)}<span><b>Makbuz</b> ${esc(ui.last.receipt.id)}<br><small>5 × Kırmızı 2★ tüketildi → ${esc(last.name)} · ${C.qualityLabel(last)}</small></span></div>` : ''}
<div class="km3162stock"><b>Uygun kırmızı 2★ · ${pool.length}</b><div>${pool.map(id => `<button data-kmc01pick="${id}" aria-pressed="${ui.sel.includes(id)}" ${open ? '' : 'disabled'} title="${esc(itemdefs[id].name)}">${card(itemdefs[id])}<small>${ui.sel.includes(id) ? '✓' : '+'}</small></button>`).join('') || '<small>Uygun eşya yok. Boss ganimetinden kırmızı 2★ gelir.</small>'}</div></div>
<p class="km3162hint">5 adet aynı yuva, aynı kademe, kırmızı 2★ Kadim ekipman → 1 kırmızı 3★. Kuşanılmış, depodaki, postadaki ve güçlendirilmiş eşyalar kullanılmaz. 3★ ve üstü yalnız füzyonla.</p>`}</section>`;
    const rerender = () => { const y = body.scrollTop; kmC01UI(); body.scrollTop = y; };
    $('kmC01Close').onclick = closeModal; $('kmC01Back').onclick = () => km3162UI(); $('kmC01Bag').onclick = () => km3124Category('gear', 0);
    body.querySelectorAll('[data-kmc01r]').forEach(b => b.onclick = () => { ui.recipe = b.dataset.kmc01r; ui.sel = []; rerender(); });
    if (!active) return;
    body.querySelectorAll('[data-kmc01slot]').forEach(b => b.onclick = () => { ui.slot = b.dataset.kmc01slot; const t = [...g.keys()].filter(k => k.startsWith(ui.slot + ':')).map(k => +k.split(':')[1]); ui.tier = t.length ? Math.max(...t) : ui.tier; ui.sel = []; rerender(); });
    $('kmC01Tier').onchange = e => { ui.tier = +e.target.value; ui.sel = []; rerender(); };
    $('kmC01Quick').onclick = () => { ui.sel = eligible(ui.slot, ui.tier).slice(0, 5); rerender(); };
    body.querySelectorAll('[data-kmc01pick]').forEach(b => b.onclick = () => { const id = b.dataset.kmc01pick; if (ui.sel.includes(id)) ui.sel = ui.sel.filter(x => x !== id); else if (ui.sel.length < 5) ui.sel.push(id); rerender(); });
    body.querySelectorAll('[data-kmc01rm]').forEach(b => b.onclick = () => { ui.sel.splice(+b.dataset.kmc01rm, 1); rerender(); });
    $('kmC01Do').onclick = () => {
      if (!ui.token) ui.token = 'u' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
      const x = kmC01Fuse(ui.sel.slice(), ui.token);
      if (x.ok) { ui.last = x; ui.sel = []; ui.token = null; syncUI(); notify('Füzyon tamamlandı: ' + itemdefs[x.uid].name); }
      else { kmC01Notify(x); if (x.code !== 'BUSY' && x.code !== 'REPLAY') ui.token = null; }
      rerender();
    };
  }
  // Eski füzyon ekranına ayrı menü girişi; onaysız tarif seçildiyse doğru uyarı.
  const baseUI = km3162UI;
  km3162UI = function () {
    const r = baseUI.apply(this, arguments);
    const nav = document.querySelector('#modalBody .km3162nav');
    if (nav && !document.getElementById('kmC01Open')) { const b = document.createElement('button'); b.id = 'kmC01Open'; b.textContent = '★ Yıldız füzyonu'; b.onclick = () => kmC01UI(); nav.appendChild(b); }
    if (typeof km3162Rarity === 'number' && km3162Rarity >= 8) {
      const w = document.querySelector('#modalBody .km3162warn');
      const msg = 'Rün Taşı / prizmatik tarifi onay bekliyor · üretime kapalı';
      if (w) w.textContent = msg; else { const p = document.createElement('p'); p.className = 'km3162warn'; p.textContent = msg; nav && nav.after(p); }
    }
    return r;
  };

  // ---- 6) Peri100 ekipman devamlılığı (ADAY) ----
  // Sv500/K24 sonrası Peri kademeleri. Adlar yer tutucu (kesin ad onay bekler: O-C01-P1). Eşikler belgedeki aday Peri içerik eşikleri (PR02: Peri 25/50/75/100);
  // stat mevcut km3163Base formülünün devamı. Normal seviye kademesi (km3163Tier) K24'te kalır.
  const PERI_TIERS = Object.freeze([
    Object.freeze({ t: 25, peri: 25, name: 'Peri 25' }), Object.freeze({ t: 26, peri: 50, name: 'Peri 50' }),
    Object.freeze({ t: 27, peri: 75, name: 'Peri 75' }), Object.freeze({ t: 28, peri: 100, name: 'Peri 100' })]);
  const NORMAL_MAX = KM332_TIER.length - 1;
  if (NORMAL_MAX !== 24) throw Error('C01 Peri: beklenmeyen kademe sayısı ' + NORMAL_MAX);
  for (const x of PERI_TIERS) { KM332_TIER.push(x.name); KM3163_REQ.push(500); }
  function periNeed(t) { const x = PERI_TIERS.find(p => p.t === t); return x ? x.peri : 0; }
  function periLv(w) { return km3165San(w || state).lv; }
  const base3163Tier = km3163Tier;
  km3163Tier = function (l) { return Math.min(NORMAL_MAX, base3163Tier(l)); };
  /** Karaktere uygun en yüksek ekipman kademesi: Sv kademesi, Sv500 sonrası Peri kademesi. */
  function kmC01GearTierFor(w) { w = w || state; const t = km3163Tier(Number(w.level) || 1); if (t < NORMAL_MAX || (Number(w.level) || 0) < 500) return t; const p = periLv(w); return PERI_TIERS.reduce((a, x) => p >= x.peri ? x.t : a, NORMAL_MAX); }
  const base381 = km381Allowed;
  km381Allowed = function (id, cls, level, inv) { if (!base381.apply(this, arguments)) return false; const d = itemdefs[id]; return !(d && d.tier > NORMAL_MAX && periLv(state) < periNeed(d.tier)); };
  const baseEquip = km332Equip;
  km332Equip = function (id) { const d = itemdefs[id]; if (d && d.tier > NORMAL_MAX && state.equipment[d.slot] !== id && periLv(state) < periNeed(d.tier)) { notify('Peri ' + periNeed(d.tier) + ' gerekir'); return false; } return baseEquip.apply(this, arguments); };
  const baseRecipe2 = km3162Recipe;
  km3162Recipe = function (slot, tier) { const r = baseRecipe2.apply(this, arguments); if (r && tier > NORMAL_MAX && periLv(state) < periNeed(tier)) { r.locked = true; r.c01Peri = periNeed(tier); } return r; };
  globalThis.KMC01_PERI_TIERS = PERI_TIERS; globalThis.kmC01GearTierFor = kmC01GearTierFor; globalThis.kmC01PeriNeed = periNeed;
  globalThis.kmC01UI = kmC01UI; globalThis.kmC01Fuse = kmC01Fuse; globalThis.kmC01Guard = guard;
})();
