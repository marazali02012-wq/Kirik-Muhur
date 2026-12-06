// Kırık Mühür — çevrim içi istemci adaptörü (API v1). Oyun HTML'ine henüz BAĞLANMADI (N16).
// Varsayılan: kapalı. Açık değilse hiçbir ağ çağrısı yapılmaz; yerel oyun aynen çalışır.
// Yetkili değerler (XP, seviye, altın, eşya, hak) yalnız sunucu yanıtından gelir; istemci ödül miktarı göndermez.
// Gizli anahtar yok: yalnız Supabase "publishable" anahtarı + kullanıcının kendi erişim belirteci.
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.KMOnline = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const PENDING_KEY = 'kirikMuhurOnlinePendingV1'; // oyun kayıt anahtarlarından ayrı
  const MUTATING = new Set(['km_create_character', 'km_claim_mission', 'km_run_reserve', 'km_run_finish', 'km_peri_ascend', 'km_import_commit', 'km_seal_buy', 'km_run_reserve_ticket']);

  function uuid() {
    if (typeof crypto !== 'undefined' && crypto.randomUUID) return crypto.randomUUID();
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
      const r = (Math.random() * 16) | 0; return (c === 'x' ? r : (r & 3) | 8).toString(16);
    });
  }
  function memStore() { const m = new Map(); return { getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, String(v)) }; }

  function create(opts) {
    const o = Object.assign({ enabled: false, timeoutMs: 8000, retries: 2, storage: null, fetch: null }, opts || {});
    const store = o.storage || (typeof localStorage !== 'undefined' ? localStorage : memStore());
    const doFetch = o.fetch || (typeof fetch !== 'undefined' ? fetch.bind(globalThis) : null);
    let status = 'offline'; // offline | online | unknown (sonucu bilinmeyen işlem var → çevrim içi ödül dondurulur)

    const pending = () => { try { return JSON.parse(store.getItem(PENDING_KEY) || '{}'); } catch (e) { return {}; } };
    const savePending = (p) => store.setItem(PENDING_KEY, JSON.stringify(p));

    async function raw(fn, args) {
      if (!o.enabled) throw Object.assign(new Error('KM_OFFLINE: çevrim içi kapalı'), { code: 'KM_OFFLINE' });
      const token = await o.getAccessToken();
      if (!token) throw Object.assign(new Error('KM_AUTH: oturum yok'), { code: 'KM_AUTH', definitive: false });
      const ctl = typeof AbortController !== 'undefined' ? new AbortController() : null;
      const timer = ctl && setTimeout(() => ctl.abort(), o.timeoutMs);
      try {
        const res = await doFetch(`${o.url}/rest/v1/rpc/${fn}`, {
          method: 'POST', signal: ctl && ctl.signal,
          headers: { 'content-type': 'application/json', apikey: o.publishableKey, authorization: `Bearer ${token}` },
          body: JSON.stringify(args),
        });
        let body;
        try { body = await res.json(); } catch (cause) {
          throw Object.assign(new Error(`KM_HTTP: okunamayan yanıt (${res.status})`), { code: 'KM_HTTP', definitive: false, cause });
        }
        if (!res.ok) {
          const msg = (body && typeof body.message === 'string' && body.message) || `HTTP ${res.status}`;
          const domain = msg.match(/^KM_[A-Z_]+/);
          // Gateway, timeout, rate limit and auth errors do not prove a previous request failed.
          const definitive = !!domain && res.status >= 400 && res.status < 500 && ![401, 403, 408, 409, 425, 429].includes(res.status);
          throw Object.assign(new Error(msg), { code: domain ? domain[0] : 'KM_HTTP', definitive, httpStatus: res.status });
        }
        if (MUTATING.has(fn) && (!body || typeof body !== 'object')) {
          throw Object.assign(new Error('KM_HTTP: geçersiz işlem yanıtı'), { code: 'KM_HTTP', definitive: false });
        }
        return body;
      } finally { if (timer) clearTimeout(timer); }
    }

    // Mutasyon: aynı mantıksal işlem için tek idempotency anahtarı; ağ hatasında aynı anahtarla tekrar.
    async function call(fn, args) {
      if (!MUTATING.has(fn)) return raw(fn, args);
      if (!o.enabled) throw Object.assign(new Error('KM_OFFLINE: çevrim içi kapalı'), { code: 'KM_OFFLINE' });
      const p = pending();
      const p_idem = args.p_idem || `${fn}.${uuid()}`;
      p[p_idem] = { fn, args: Object.assign({}, args, { p_idem }), at: Date.now() };
      savePending(p);
      status = 'unknown';
      let lastErr;
      for (let i = 0; i <= o.retries; i++) {
        try {
          const r = await raw(fn, p[p_idem].args);
          const q = pending(); delete q[p_idem]; savePending(q);
          status = Object.keys(q).length ? 'unknown' : 'online';
          return r;
        } catch (e) {
          lastErr = e;
          if (e.definitive) { const q = pending(); delete q[p_idem]; savePending(q); status = Object.keys(q).length ? 'unknown' : 'online'; throw e; } // sunucu kesin reddetti
        }
      }
      status = 'unknown';
      throw Object.assign(new Error('KM_UNKNOWN: işlem sonucu bilinmiyor; makbuz sorgulanacak'), { code: 'KM_UNKNOWN', idem: p_idem, cause: lastErr });
    }

    // N11: sonucu bilinmeyen işlemleri makbuzla çöz. Sunucu kaydetmediyse aynı anahtarla yeniden gönder.
    async function resolvePending() {
      const out = [];
      if (Object.keys(pending()).length) status = 'unknown';
      for (const [k, v] of Object.entries(pending())) {
        const r = await raw('km_receipt_lookup', { p_idem: k });
        if (r && r.ok) { out.push({ idem: k, result: r }); }
        else { try { out.push({ idem: k, result: await raw(v.fn, v.args) }); } catch (e) { if (!e.definitive) throw e; out.push({ idem: k, error: e.code }); } }
        const q = pending(); delete q[k]; savePending(q);
      }
      status = Object.keys(pending()).length ? 'unknown' : 'online';
      return out;
    }

    let sessionEpoch = null;

    // Koşu izleyici: öldürme olayları ({w,i,t}) oyun içinde biriktirilir, ara kayıtla gerçek zamanda gönderilir.
    // Sunucu olayları sırayla doğrular ve kabul ettiği sayıyı döndürür; gönderilemeyen olaylar bir sonraki
    // gönderime kalır. Bağlantı belirsizse sunucu durumundan (kills) devam edilir → aynı olay iki kez sayılmaz.
    function runTracker(runId) {
      const events = []; let acked = 0; let unsure = false; let rejected = null;
      async function sync() {
        if (unsure) { const st = await raw('km_run_state', { p_run: runId }); acked = Math.min(events.length, st.kills); unsure = false; }
      }
      return {
        push(e) { events.push({ w: e.w, i: e.i, t: Math.max(0, Math.round(e.t)) }); },
        get acked() { return acked; },
        get rejected() { return rejected; },
        async flush() {
          await sync();
          const batch = events.slice(acked, acked + 400);
          if (!batch.length) return { accepted: 0 };
          try {
            const r = await raw('km_run_checkpoint', { p_run: runId, p_events: batch });
            acked += r.accepted; if (r.rejected_reason) { rejected = r.rejected_reason; events.length = acked; }
            return r;
          } catch (e) { if (!e.definitive) unsure = true; throw e; }
        },
        async finish(outcome) {
          await sync();
          return call('km_run_finish', { p_run: runId, p_outcome: outcome, p_events: events.slice(acked, acked + 400) });
        },
      };
    }

    return {
      get status() { return status; },
      get enabled() { return o.enabled; },
      rewardsFrozen: () => status !== 'online',
      serverTime: () => raw('km_server_time', {}),
      createCharacter: (slot, name, cls, gender) => call('km_create_character', { p_slot: slot, p_name: name, p_class: cls, p_gender: gender }),
      claimMission: (characterId, missionId) => call('km_claim_mission', { p_character: characterId, p_mission: missionId }),
      runReserve: (characterId, code, difficulty) => call('km_run_reserve', { p_character: characterId, p_code: code, p_difficulty: difficulty }),
      runFinish: (runId, outcome, events) => call('km_run_finish', { p_run: runId, p_outcome: outcome, p_events: events || [] }),
      runCheckpoint: (runId, events) => raw('km_run_checkpoint', { p_run: runId, p_events: events }),
      runState: (runId) => raw('km_run_state', { p_run: runId }),
      runTracker,
      sealBuy: (characterId) => call('km_seal_buy', { p_character: characterId }),
      runReserveTicket: (characterId, code, difficulty) => call('km_run_reserve_ticket', { p_character: characterId, p_code: code, p_difficulty: difficulty }),
      periAscend: (characterId) => call('km_peri_ascend', { p_character: characterId }),
      importPreview: (save) => raw('km_import_preview', { p_save: save }),
      importCommit: (slot, save) => call('km_import_commit', { p_slot: slot, p_save: save }),
      async sessionOpen(deviceId) { const r = await raw('km_session_open', { p_device: deviceId }); sessionEpoch = r.epoch; return r; },
      get sessionEpoch() { return sessionEpoch; },
      saveProfile: (characterId, expectedRevision, profile) => raw('km_save_profile', { p_character: characterId, p_expected_revision: expectedRevision, p_profile: profile, p_session_epoch: sessionEpoch }),
      resolvePending,
      pendingCount: () => Object.keys(pending()).length,
    };
  }
  return { create, PENDING_KEY, version: '1.2' };
});
