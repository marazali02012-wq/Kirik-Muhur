// C02 — Peri boss kapısı ve Peri ganimet kademesi. İZOLE ADAY (C01 adayının üstüne).
// Peri aileleri (KM-B501/502/503) sunucu boss-v2 kataloğundan gelir; hepsi Sv500 ve bölge 7.
// Aşağıdaki Peri eşikleri ve kademe eşlemesi kullanıcı onayı bekleyen ADAY değerlerdir (O-C02-P1).
// Amaç: C01'in Peri 25/50/75/100 → K25–K28 kuşanma kademelerinin her birine bir boss kaynağı vermek.
// Boss ganimeti boss'a bağlıdır: üst Peri seviyesi düşük Peri bossundan üst kademe alamaz.
(function () {
  'use strict';
  if (typeof KMC01_PERI_TIERS === 'undefined') throw Error('C02: C01 Peri kademeleri yok');
  const RULES = Object.freeze({
    'KM-B501': Object.freeze({ peri: 1, tiers: Object.freeze([[1, 25]]) }),
    'KM-B502': Object.freeze({ peri: 25, tiers: Object.freeze([[25, 26], [50, 27]]) }),
    'KM-B503': Object.freeze({ peri: 75, tiers: Object.freeze([[75, 28]]) })
  });
  for (const id of Object.keys(RULES)) if (!KM27_FAM.some(f => f[0] === id && f[4] === 7)) throw Error('C02: Peri ailesi eksik ' + id);
  const periLv = w => km3165San(w || state).lv;
  const rule = def => (def && def.fam && RULES[def.fam]) || null;
  function tierFor(def, w) { const r = rule(def); if (!r) return 0; const p = periLv(w); let t = 0; for (const [need, tt] of r.tiers) if (p >= need) t = tt; return t; }

  // Kapı: Peri bölgesi zaten Peri>0 ister (km27RegLocked); boss bazında Peri eşiği eklenir.
  const baseLocked = km27Locked;
  km27Locked = function (def, w = state, now = Date.now()) { if (baseLocked.call(this, def, w, now)) return true; const r = rule(def); return !!(r && periLv(w) < r.peri); };

  // Ganimet: Peri bossunda düşen ekipman Peri kademesinde. Yıldız kuralı (C01, yalnız 2★) değişmez.
  const baseLoot = km27Loot;
  km27Loot = function (def, u) {
    const l = baseLoot.apply(this, arguments); const r = rule(def);
    if (!r || !l || !l.slot) return l;
    const t = tierFor(def, (typeof km388Run !== 'undefined' && km388Run && km388Run.snapshot) || state);
    if (!t) return Object.assign({}, l, { slot: null, tier: 0, rarity: 0, stars: 0, c02Peri: 'kilitli' });
    return Object.assign({}, l, { tier: t });
  };

  // Arayüz: Peri boss kartında Peri eşiği ve düşen kademe görünür.
  const baseMenu = km27Menu;
  km27Menu = function () {
    const out = baseMenu.apply(this, arguments);
    for (const el of document.querySelectorAll('[data-km27def]')) {
      const d = KM27_DEFS.find(x => x.id === el.dataset.km27def), r = rule(d); if (!r || el.querySelector('.kmC02peri')) continue;
      const t = tierFor(d), ok = periLv() >= r.peri, sm = el.querySelector('small'); if (!sm) continue;
      const s = document.createElement('span'); s.className = 'kmC02peri'; s.dataset.kmc02ok = ok ? '1' : '0';
      s.textContent = ' · Peri ' + r.peri + '+' + (ok ? ' · K' + t : ' · kilitli');
      sm.appendChild(s);
    }
    if (km27Tab === '3') b3Filter();
    return out;
  };

  // Kişisel Boss listesi: 27 boss tek listede uzun kaydırma istiyordu (/GÖRSEL-DENETİM). Bölge filtresi;
  // varsayılan oyuncunun açtığı en yüksek bölge. Hak/bilet/giriş kuralı değişmez, yalnız görünürlük.
  let b3Reg = 0;
  function b3Filter() {
    const body = document.getElementById('modalBody'); if (!body) return;
    const regs = KM27_REG.filter(R => !R.peri && KM27_DEFS.some(d => d.bz === '3' && d.region === R.n));
    const open = regs.filter(R => state.level >= R.min).map(R => R.n);
    if (!regs.some(R => R.n === b3Reg)) b3Reg = open.length ? open[open.length - 1] : regs[0].n;
    if (!document.getElementById('km-c02-css')) { const st = document.createElement('style'); st.id = 'km-c02-css';
      st.textContent = '.kmC02b3f{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:6px 0 8px}.kmC02b3f button{min-height:44px;font-size:12px;line-height:1.15;padding:4px 2px;border-radius:10px;border:1px solid #b48a4a;background:#f3e6c8;color:#4a2e14}.kmC02b3f button[aria-pressed="true"]{background:#c8913f;color:#fff;font-weight:700}.kmC02b3f button.lock{opacity:.55}.km27card[hidden]{display:none!important}';
      document.head.appendChild(st); }
    let bar = body.querySelector('.kmC02b3f');
    if (!bar) { bar = document.createElement('div'); bar.className = 'kmC02b3f'; bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', 'Kişisel boss bölgesi');
      const first = body.querySelector('article[data-km27def]'); if (!first) return; first.parentNode.insertBefore(bar, first);
      bar.innerHTML = regs.map(R => `<button type="button" data-kmc02b3="${R.n}" class="${state.level >= R.min ? '' : 'lock'}">${R.n}. bölge<br>Sv ${R.min}–${R.max}</button>`).join('');
      bar.addEventListener('click', e => { const b = e.target.closest('[data-kmc02b3]'); if (!b) return; b3Reg = +b.dataset.kmc02b3; b3Filter(); }); }
    for (const b of bar.querySelectorAll('[data-kmc02b3]')) b.setAttribute('aria-pressed', String(+b.dataset.kmc02b3 === b3Reg));
    for (const el of body.querySelectorAll('article[data-km27def]')) { const d = KM27_DEFS.find(x => x.id === el.dataset.km27def);
      el.hidden = !!(d && d.bz === '3' && d.region !== b3Reg); }
  }

  globalThis.KMC02_PERI_RULES = RULES; globalThis.kmC02PeriTier = tierFor;
})();
