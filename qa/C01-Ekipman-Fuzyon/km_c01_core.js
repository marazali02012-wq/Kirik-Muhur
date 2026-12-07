/* Kırık Mühür C01 — ekipman yıldız / renk / füzyon çekirdeği (izole aday, DOM yok).
 * Kaynak kurallar: docs/KFS_FUZYON_KURALLARI_2026-12-07.md (kullanıcı kararı 07.12.2026).
 *  - Doğrudan ödül yollarında (boss, kule, sandık, garanti) yıldız en çok 2★.
 *  - 3★ ve üstü yalnız füzyon. 5 kırmızı 2★ → 1 kırmızı 3★ (kesin).
 *  - Rün Taşı (pembe) ve prizmatik tarifler ONAY BEKLİYOR: katalogda var, üretime kapalı.
 *  - Renk, yıldız, kademe ayrı eksenler. Eski kayıtlar yazılarak göç ettirilmez; renk okunurken türetilir.
 * Bu dosya hem Node testlerinde hem yamalı HTML'de aynen kullanılır.
 */
(function (root) {
  'use strict';

  const DIRECT_STAR_CAP = 2;

  // Renk ekseni. İlk beşi mevcut KM332_RAR nadirlik renkleridir; üst üçü mevcut KM3164_STARS motor tablosundan.
  const COLORS = Object.freeze([
    Object.freeze({ id: 'beyaz', name: 'Beyaz', hex: '#c9ced6', rank: 1 }),
    Object.freeze({ id: 'yesil', name: 'Yeşil', hex: '#6fdc7a', rank: 2 }),
    Object.freeze({ id: 'mavi', name: 'Mavi', hex: '#6aa8ff', rank: 3 }),
    Object.freeze({ id: 'mor', name: 'Mor', hex: '#c38aff', rank: 4 }),
    Object.freeze({ id: 'turuncu', name: 'Turuncu', hex: '#ffb84a', rank: 5 }),
    Object.freeze({ id: 'kirmizi', name: 'Kırmızı', hex: '#ff5659', rank: 6 }),
    Object.freeze({ id: 'pembe', name: 'Pembe', hex: '#ff73ce', rank: 7 }),
    Object.freeze({ id: 'prizma', name: 'Prizmatik', hex: '#9ef5e7', rank: 8 })
  ]);
  const COLOR_BY_ID = Object.freeze(Object.fromEntries(COLORS.map(c => [c.id, c])));
  const RARITY_COLOR = Object.freeze([null, 'beyaz', 'yesil', 'mavi', 'mor', 'turuncu']);
  // Mevcut motor (KM3164_STARS): 1★ Altın, 2★ Kızıl, 3★ Kızıl, 4★ Pembe, 5★ Prizmatik.
  // UI tablosundaki "Turuncu 2★" bu motor tablosuyla çelişiyordu; renk artık bu türetmeden okunur.
  const LEGACY_STAR_COLOR = Object.freeze([null, 'turuncu', 'kirmizi', 'kirmizi', 'pembe', 'prizma']);

  function int(v) { return Number.isSafeInteger(v) ? v : (typeof v === 'string' && /^\d+$/.test(v) ? Number(v) : NaN); }
  function starsOf(d) {
    const n = int(d && d.stars);
    return d && d.rarity === 5 && Number.isInteger(n) && n >= 1 && n <= 5 ? n : 0;
  }
  function validColor(id) { return typeof id === 'string' && Object.prototype.hasOwnProperty.call(COLOR_BY_ID, id); }
  /** Renk: kayıtta açık ve geçerli renk varsa o, yoksa eski kurala göre türetilir (yazma yok). */
  function colorOf(d) {
    if (!d || typeof d !== 'object') return null;
    if (validColor(d.color)) return d.color;
    const s = starsOf(d);
    if (s) return LEGACY_STAR_COLOR[s];
    const r = int(d.rarity);
    return r >= 1 && r <= 5 ? RARITY_COLOR[r] : null;
  }
  function colorInfo(d) { const c = colorOf(d); return c ? COLOR_BY_ID[c] : null; }
  function qualityLabel(d) {
    const c = colorInfo(d), s = starsOf(d);
    if (!c) return '';
    return s ? c.name + ' ' + s + '★' : c.name;
  }

  // Mevcut motor KM3164_STARS: 2★ için kademe ≥ 4.
  const DIRECT_STAR_MIN_TIER = 4;
  /**
   * Doğrudan ödül (boss, kule, sandık, garanti) için yıldız kuralı (kullanıcı, 07.12.2026 ikinci karar):
   * yıldızlı ekipman yalnız 2★ düşer; 1★ ve 3–5★ düşmez. Yıldızlı zar 2★'a çevrilir (Kadim ve 2★ arzı korunur,
   * sim/EKONOMI_2YILDIZ.md); kademe 2★ için yasal değilse (K<4) yıldızsız Kadim olur. Kopya döner, kaynak değişmez.
   */
  function clampDirect(loot, source) {
    if (!loot || typeof loot !== 'object') return loot;
    const s = int(loot.stars);
    if (!Number.isInteger(s) || s === 0 || s === DIRECT_STAR_CAP) return loot;
    const to = int(loot.tier) >= DIRECT_STAR_MIN_TIER ? DIRECT_STAR_CAP : 0;
    return Object.assign({}, loot, { stars: to, c01Clamped: { from: s, to, source: String(source || '') } });
  }

  // Tarif kataloğu. Yalnız 'active' tarifler çalışır. Açık alanı (null) olan tarif active olamaz.
  const RECIPES = Object.freeze([
    Object.freeze({
      id: 'red2_red3', family: 'normal', status: 'active', title: 'Kırmızı 2★ → Kırmızı 3★',
      input: Object.freeze({ rarity: 5, color: 'kirmizi', stars: 2, count: 5, sameSlot: true, sameTier: true, sameWeaponClass: true }),
      output: Object.freeze({ rarity: 5, color: 'kirmizi', stars: 3 }),
      stone: null, successRate: 1,
      // Mevcut motor km3162Recipe(slot,tier,7): 3★ için kademe ≥ 5 (KM3164_STARS[3].tier) ve aynı yuva/kademe/sınıf.
      minTier: 5, engineRar: 7,
      basis: 'Kullanıcı kararı 07.12.2026; uyumluluk mevcut km3162Recipe/km3162Eligible (rar=7) ile aynı.'
    }),
    Object.freeze({
      id: 'red3_pink', family: 'normal', status: 'pending', title: 'Kırmızı 3★ + Rün Taşı → Pembe',
      input: Object.freeze({ rarity: 5, color: 'kirmizi', stars: 3, count: null, sameSlot: true, sameTier: true, sameWeaponClass: true }),
      output: Object.freeze({ rarity: 5, color: 'pembe', stars: null }),
      stone: Object.freeze({ kind: 'run_tasi', name: 'Rün Taşı', count: null }), successRate: null, minTier: null, minLevel: null,
      basis: 'Rün Taşı adı kesin; girdi sayısı, hedef yıldız, taş adedi, başarı oranı ve seviye koşulu onay bekliyor. 9×3★ kesin değil.'
    }),
    Object.freeze({
      id: 'pink_prism', family: 'normal', status: 'pending', title: 'Pembe → Prizmatik',
      input: Object.freeze({ rarity: 5, color: 'pembe', stars: null, count: null }),
      output: Object.freeze({ rarity: 5, color: 'prizma', stars: null }),
      stone: Object.freeze({ kind: 'prizma_runu', name: 'Prizma Rünü (öneri)', count: null }), successRate: null, minTier: null, minLevel: null,
      basis: 'Tasarım adayı; açık kaynakta kesin tarif yok.'
    }),
    Object.freeze({
      id: 'pet_red3_pink', family: 'pet', status: 'pending', title: 'Pet ekipmanı Kırmızı 3★ → Pembe',
      input: Object.freeze({ color: 'kirmizi', stars: 3, count: null }), output: Object.freeze({ color: 'pembe', stars: null }),
      stone: Object.freeze({ kind: 'canavar_runu', name: 'Canavar Rünü (öneri)', count: null }), successRate: null, minTier: null, minLevel: null,
      basis: 'Pet ekipmanı ayrı katalog; normal Rün Taşı tüketilmez.'
    }),
    Object.freeze({
      id: 'inner_red_pink', family: 'inner', status: 'pending', title: 'İç zırh Kırmızı → Pembe',
      input: Object.freeze({ color: 'kirmizi', stars: null, count: null }), output: Object.freeze({ color: 'pembe', stars: null }),
      stone: Object.freeze({ kind: 'ic_zirh_runu', name: 'İç Zırh Rünü (öneri)', count: null }), successRate: null, minTier: null, minLevel: null,
      basis: 'İç zırh ayrı katman; normal Rün Taşı tüketilmez.'
    })
  ]);
  const STONE_FAMILY = Object.freeze({ run_tasi: 'normal', prizma_runu: 'normal', canavar_runu: 'pet', ic_zirh_runu: 'inner' });

  function hasNull(o) {
    if (o === null || o === undefined) return true;
    if (typeof o !== 'object') return false;
    return Object.values(o).some(v => v === null || v === undefined || (typeof v === 'object' && v !== null && hasNull(v)));
  }
  /** Katalog doğrulayıcı. Hata listesi döner; boş liste = geçerli. */
  function validateCatalog(list) {
    const errs = [], ids = new Set();
    if (!Array.isArray(list)) return ['catalog:not-array'];
    for (const r of list) {
      if (!r || typeof r.id !== 'string') { errs.push('recipe:no-id'); continue; }
      if (ids.has(r.id)) errs.push(r.id + ':duplicate'); ids.add(r.id);
      if (!['active', 'pending'].includes(r.status)) errs.push(r.id + ':status');
      if (r.stone && STONE_FAMILY[r.stone.kind] !== r.family) errs.push(r.id + ':stone-family');
      if (r.status !== 'active') continue;
      if (hasNull(r.input) || hasNull(r.output) || (r.stone && hasNull(r.stone)) || !(r.successRate > 0 && r.successRate <= 1))
        errs.push(r.id + ':active-with-open-parameter');
      if (!(int(r.input.count) >= 2)) errs.push(r.id + ':count');
      if (!(int(r.output.stars) > int(r.input.stars)) && r.output.color === r.input.color) errs.push(r.id + ':no-progress');
      if (int(r.output.stars) > 5) errs.push(r.id + ':stars>5');
    }
    return errs;
  }
  function recipe(id) { return RECIPES.find(r => r.id === id) || null; }
  function isActive(r) { return !!r && r.status === 'active' && validateCatalog([r]).length === 0; }

  /**
   * Girdi doğrulama. ctx motor bağlayıcısıdır:
   *  item(id) → eşya | null; engineOk(id, slot, tier) → mevcut motor uygunluğu (çanta, tek kopya, kuşanılmamış, depo/posta değil, sınıf);
   *  equipped(id), inBag(id) (isteğe bağlı ayrıntılı kod için), level, stones(kind) → adet.
   */
  function checkInputs(rid, ids, ctx) {
    const r = recipe(rid);
    if (!r) return { ok: false, code: 'RECIPE' };
    if (!isActive(r)) return { ok: false, code: 'RECIPE_PENDING' };
    if (!Array.isArray(ids)) return { ok: false, code: 'INPUT' };
    if (new Set(ids).size !== ids.length) return { ok: false, code: 'DUPLICATE' };
    if (ids.length !== r.input.count) return { ok: false, code: 'COUNT', need: r.input.count, got: ids.length };
    const items = ids.map(id => ctx.item(id));
    if (items.some(d => !d)) return { ok: false, code: 'MISSING' };
    const first = items[0];
    for (let i = 0; i < items.length; i++) {
      const d = items[i], id = ids[i];
      if (ctx.equipped && ctx.equipped(id)) return { ok: false, code: 'EQUIPPED', id };
      if (ctx.inBag && !ctx.inBag(id)) return { ok: false, code: 'NOT_IN_BAG', id };
      if (d.rarity !== r.input.rarity) return { ok: false, code: 'RARITY', id };
      if (starsOf(d) !== r.input.stars) return { ok: false, code: 'STARS', id };
      if (colorOf(d) !== r.input.color) return { ok: false, code: 'COLOR', id };
      if (r.input.sameSlot && d.slot !== first.slot) return { ok: false, code: 'SLOT', id };
      if (r.input.sameTier && d.tier !== first.tier) return { ok: false, code: 'TIER', id };
      if (r.minTier && !(d.tier >= r.minTier)) return { ok: false, code: 'TIER_MIN', id };
      if (ctx.engineOk && !ctx.engineOk(id, first.slot, first.tier)) return { ok: false, code: 'ENGINE', id };
    }
    if (r.stone) {
      const have = ctx.stones ? ctx.stones(r.stone.kind) : 0;
      if (!(have >= r.stone.count)) return { ok: false, code: 'STONE' };
    }
    return { ok: true, recipe: r, slot: first.slot, tier: first.tier };
  }
  /** Taş türü doğrulama (pet/iç zırh taşı normal ekipmana kullanılmaz). */
  function stoneFits(rid, kind) { const r = recipe(rid); return !!(r && r.stone && r.stone.kind === kind && STONE_FAMILY[kind] === r.family); }

  /**
   * Füzyon işlemi (tek makbuz, geri alınabilir). io motor bağlayıcısı:
   *  snapshot() → geri yükleme nesnesi; restore(s); consume(ids); make(out) → uid; pay() → bool; save() → bool;
   *  now() → ms; stamp(uid, receipt).
   * guard: { busy:bool, tokens:Set } çift tıklama / tekrar gönderme koruması.
   */
  function fuse(rid, ids, ctx, io, guard, token) {
    if (guard.busy) return { ok: false, code: 'BUSY' };
    if (token && guard.tokens.has(token)) return { ok: false, code: 'REPLAY', receipt: guard.last || null };
    const chk = checkInputs(rid, ids, ctx);
    if (!chk.ok) return chk;
    guard.busy = true;
    const snap = io.snapshot();
    try {
      const r = chk.recipe;
      if (!io.pay()) throw Object.assign(Error('funds'), { code: 'FUNDS' });
      io.consume(ids.slice());
      const uid = io.make({ slot: chk.slot, tier: chk.tier, rarity: r.output.rarity, stars: r.output.stars, color: r.output.color });
      if (!uid) throw Object.assign(Error('make'), { code: 'MAKE' });
      const receipt = { id: 'c01-' + io.now().toString(36) + '-' + uid, recipe: r.id, at: io.now(), inputs: ids.slice(), output: uid };
      io.stamp(uid, receipt);
      if (!io.save()) throw Object.assign(Error('save'), { code: 'SAVE' });
      if (token) guard.tokens.add(token);
      guard.last = receipt;
      return { ok: true, receipt, uid };
    } catch (e) {
      io.restore(snap);
      return { ok: false, code: e.code || 'ERROR' };
    } finally {
      guard.busy = false;
    }
  }

  const api = Object.freeze({
    DIRECT_STAR_CAP, DIRECT_STAR_MIN_TIER, COLORS, COLOR_BY_ID, RECIPES, STONE_FAMILY,
    starsOf, colorOf, colorInfo, qualityLabel, validColor, clampDirect,
    validateCatalog, recipe, isActive, checkInputs, stoneFits, fuse
  });
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.KMC01 = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
