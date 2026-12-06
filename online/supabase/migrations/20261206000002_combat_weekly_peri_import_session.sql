-- Kırık Mühür — migration 0002 (API v1.1)
-- 1) Sunucu savaş doğrulaması: öldürme SAYISI kabul edilmez. İstemci tek tek öldürme olayı ({w,i,t}) gönderir;
--    sunucu dalga/düşman/can bilgisini kendi formülünden üretir, sıra/zaman/en kısa öldürme süresini doğrular.
-- 2) Pazartesi (TSİ) haftalık hak sınırı.  3) Peri 1–100.  4) Çevrim dışı kayıt aktarımı (dry-run + tek seferlik).
-- 5) Tek yazıcı oturum devri (iki cihaz).  Sınıf/cinsiyet kimlikleri oyunla aynı yapılır (guardian/scout/weaver, m/f).
-- Yıkıcı işlem yok; yalnız test verisindeki eski sınıf adları oyun kimliklerine çevrilir.

begin;

-- ------------------------------------------------------------------ oyun kimlikleri
alter table public.km_character drop constraint km_character_class_check;
alter table public.km_character drop constraint km_character_gender_check;
update public.km_character set class = case class when 'savasci' then 'guardian' when 'okcu' then 'scout' when 'buyucu' then 'weaver' else class end,
  gender = case gender when 'erkek' then 'm' when 'kadin' then 'f' else gender end;
alter table public.km_character add constraint km_character_class_check check (class in ('guardian','scout','weaver'));
alter table public.km_character add constraint km_character_gender_check check (gender in ('m','f'));

alter table public.km_character add column peri_xp bigint not null default 0 check (peri_xp >= 0);
alter table public.km_account add column imported_at timestamptz, add column import_receipt uuid references public.km_receipt(id);

-- ------------------------------------------------------------------ içerik: tür + kurallar + haftalık
alter table public.km_content_run add column kind text not null default 'legacy' check (kind in ('legacy','xpdungeon','xparena')),
  add column weekly_free smallint check (weekly_free is null or weekly_free between 0 and 50),
  add column rules jsonb not null default '{}'::jsonb check (jsonb_typeof(rules) = 'object');

insert into km_private.config(key, value) values
  -- Oyundaki formüller (V25 km3132Spawn, V26 km1106*). Değişirse içerik sürümüyle birlikte değişir.
  ('xpdungeon', '{"hp_base":55,"hp_wave":19,"hp_lv":13,"max_per_wave":4,"xp_num":0.8,"xp_den":9,"source":"V25 km3132Spawn + V26 km1106PerKill"}'),
  ('xparena',   '{"hp_base":135,"hp_lv":33,"prize_factor":0.45,"source":"V25 km3132Spawn/km3132Prize"}'),
  ('class_attack', '{"guardian":18,"scout":16,"weaver":15,"per_level":3,"per_peri":4,"source":"V25 classes/baseStats/km3165Bonus"}'),
  -- Hasar tavanı. gear_mult ve min_wave_ms ölçümle kalibre edilmeli (X18): TASLAK.
  ('combat_ceiling', '{"gear_mult":3.0,"dmg_per_s_mult":4.0,"crit_mul":1.5,"aoe":6,"tol_ms":1500,"intra_tol_ms":100,"spawn_gap_ms":300,"min_wave_ms":1500,"status":"TASLAK"}'),
  ('peri', '{"need_base":47500,"need_step":950,"max":100,"source":"V25 km3165Need"}'),
  ('import', '{"gold_per_level":3000,"max_level":500,"status":"TASLAK_POLITIKA"}')
on conflict (key) do update set value = excluded.value;

-- ------------------------------------------------------------------ koşu doğrulama durumu
alter table public.km_run
  add column cur_wave integer not null default 1,
  add column wave_start_ms integer not null default 0,
  add column wave_mask integer not null default 0,
  add column last_t integer not null default 0,
  add column anomalies integer not null default 0,
  add column dps_ceiling numeric,
  add column events jsonb not null default '[]'::jsonb;

create table public.km_weekly_usage (
  character_id uuid not null references public.km_character(id) on delete cascade,
  week integer not null,
  content_code text not null,
  used smallint not null default 0 check (used >= 0),
  primary key (character_id, week, content_code)
);
alter table public.km_weekly_usage enable row level security;
revoke all on public.km_weekly_usage from anon, authenticated;
grant select on public.km_weekly_usage to authenticated;
create policy own_read on public.km_weekly_usage for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));

-- Tek yazıcı oturumu: hesap başına bir etkin cihaz. Yeni cihaz devralınca eski cihazın profil yazımı reddedilir.
create table public.km_online_session (
  user_id uuid primary key references public.km_account(user_id) on delete cascade,
  device_id text not null check (device_id ~ '^[A-Za-z0-9_.:-]{8,80}$'),
  epoch bigint not null check (epoch >= 1),
  opened_at timestamptz not null
);
alter table public.km_online_session enable row level security;
revoke all on public.km_online_session from anon, authenticated;
grant select on public.km_online_session to authenticated;
create policy own_read on public.km_online_session for select to authenticated using (user_id = (select auth.uid()));

-- ------------------------------------------------------------------ yardımcılar
-- Pazartesi başlangıçlı hafta. Gün 0 = 1970-01-01 Perşembe; gün 4 = ilk Pazartesi.
create or replace function km_private.week(p_day integer) returns integer
language sql immutable set search_path = '' as $$ select floor((p_day + 3) / 7.0)::integer $$;

create or replace function km_private.base_attack(p_class text, p_level integer, p_peri integer) returns numeric
language sql stable security definer set search_path = '' as $$
  select ((c->>p_class)::numeric + (p_level - 1) * (c->>'per_level')::numeric + p_peri * (c->>'per_peri')::numeric)
  from (select km_private.cfg('class_attack') c) x
$$;

create or replace function km_private.dps_ceiling(p_class text, p_level integer, p_peri integer) returns numeric
language sql stable security definer set search_path = '' as $$
  select km_private.base_attack(p_class, p_level, p_peri) * (c->>'gear_mult')::numeric * (c->>'dmg_per_s_mult')::numeric * (c->>'crit_mul')::numeric
  from (select km_private.cfg('combat_ceiling') c) x
$$;

-- Dalga w: düşman sayısı ve tek düşman canı (sunucu formülü).
create or replace function km_private.wave_spec(p_kind text, p_rules jsonb, p_wave integer, p_level integer, out cnt integer, out hp bigint)
language plpgsql stable security definer set search_path = '' as $$
declare d jsonb; a jsonb; m numeric := coalesce((p_rules->>'hp_mul')::numeric, 1);
begin
  if p_kind = 'xpdungeon' then
    d := km_private.cfg('xpdungeon');
    cnt := least((d->>'max_per_wave')::int, p_wave + 1);
    hp := round(((d->>'hp_base')::numeric + p_wave * (d->>'hp_wave')::numeric + p_level * (d->>'hp_lv')::numeric) * m);
  elsif p_kind = 'xparena' then
    a := km_private.cfg('xparena');
    cnt := case when p_wave = 1 then 1 else 0 end;
    hp := round(((a->>'hp_base')::numeric + p_level * (a->>'hp_lv')::numeric) * m);
  else
    cnt := 0; hp := 0;
  end if;
end $$;

-- Oyundaki km1106Tier: XP değeri bir üst zorluğun açılış seviyesiyle sınırlanır.
create or replace function km_private.tier_level(p_rules jsonb, p_level integer) returns integer
language sql immutable set search_path = '' as $$
  select case when p_rules ? 'tier_lv' then least(p_level, (p_rules->>'tier_lv')::int) else p_level end
$$;

-- Olayları sırayla doğrular; ilk geçersiz olayda durur (geri kalan reddedilir). Koşu satırını günceller.
-- Döner: kabul edilen olay sayısı, ret sebebi (yoksa null).
create or replace function km_private.ingest(p_run uuid, p_events jsonb, p_elapsed_ms integer, out accepted integer, out reason text)
language plpgsql security definer set search_path = '' as $$
declare
  r public.km_run; c public.km_content_run; cc jsonb := km_private.cfg('combat_ceiling');
  e jsonb; w integer; i integer; t integer; spec record; full_mask integer; dur_ms integer;
  min_ms integer; tol integer := (cc->>'tol_ms')::int; itol integer := (cc->>'intra_tol_ms')::int; gap integer := (cc->>'spawn_gap_ms')::int;
  min_wave integer := (cc->>'min_wave_ms')::int; dps numeric;
begin
  accepted := 0; reason := null;
  select * into r from public.km_run where id = p_run for update;
  select * into c from public.km_content_run where content_version = r.content_version and code = r.code and difficulty = r.difficulty;
  dur_ms := c.duration_s * 1000; dps := r.dps_ceiling;
  if p_events is null or jsonb_typeof(p_events) <> 'array' then reason := 'format'; return; end if;
  if jsonb_array_length(p_events) > 400 then reason := 'too_many'; return; end if;
  for e in select value from jsonb_array_elements(p_events) loop
    if jsonb_typeof(e) <> 'object' or jsonb_typeof(e->'w') <> 'number' or jsonb_typeof(e->'i') <> 'number' or jsonb_typeof(e->'t') <> 'number' then
      reason := 'format'; exit; end if;
    w := (e->>'w')::numeric::int; i := (e->>'i')::numeric::int; t := (e->>'t')::numeric::int;
    if (e->>'w')::numeric <> w or (e->>'i')::numeric <> i or (e->>'t')::numeric <> t then reason := 'format'; exit; end if;
    if t < r.last_t then reason := 'time_order'; exit; end if;
    if t > dur_ms + tol then reason := 'after_end'; exit; end if;
    if t > p_elapsed_ms + tol then reason := 'future'; exit; end if;           -- gerçek zamandan ileri olay
    if w <> r.cur_wave then reason := 'wave_order'; exit; end if;               -- önce mevcut dalga bitmeli
    select * into spec from km_private.wave_spec(c.kind, c.rules, w, r.start_level);
    if i < 0 or i >= spec.cnt then reason := 'no_such_enemy'; exit; end if;
    if (r.wave_mask & (1 << i)) <> 0 then reason := 'duplicate'; exit; end if;
    min_ms := ceil(spec.hp * 1000.0 / dps)::int;
    if t < r.wave_start_ms + min_ms - itol then reason := 'too_fast'; exit; end if;
    full_mask := (1 << spec.cnt) - 1;
    if (r.wave_mask | (1 << i)) = full_mask and t < r.wave_start_ms + min_wave - itol then reason := 'too_fast_wave'; exit; end if;
    r.wave_mask := r.wave_mask | (1 << i);
    r.last_t := t;
    accepted := accepted + 1;
    if r.wave_mask = full_mask then
      r.cur_wave := r.cur_wave + 1; r.wave_mask := 0; r.wave_start_ms := t + gap;
    end if;
    r.events := r.events || jsonb_build_array(jsonb_build_object('w', w, 'i', i, 't', t));
  end loop;
  update public.km_run set cur_wave = r.cur_wave, wave_mask = r.wave_mask, wave_start_ms = r.wave_start_ms,
    last_t = r.last_t, events = r.events, kills = jsonb_array_length(r.events),
    anomalies = anomalies + case when reason is null then 0 else 1 end
  where id = p_run;
end $$;

-- Peri dahil XP uygulama (0001'deki sürümün yerini alır). Peri günlük sınırdan etkilenmez (oyunda da öyle).
create or replace function km_private.apply_xp(p_char uuid, p_add bigint, p_receipt uuid)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  ch public.km_character;
  today integer := km_private.day(km_private.now());
  cap integer; pool bigint; old_level integer; old_peri integer; bank bigint := 0; clipped bigint := 0;
  maxl integer := (km_private.cfg('level_cap')->>'max')::int;
  pc jsonb := km_private.cfg('peri'); need bigint;
begin
  if p_add < 0 then raise exception 'KM_INPUT: negatif XP' using errcode = '22023'; end if;
  select * into ch from public.km_character where id = p_char for update;
  cap := km_private.level_cap(ch.born_day, today);
  old_level := ch.level; old_peri := ch.peri_level;
  if ch.level >= maxl then
    -- Peri: dönüşüm yapılmadıysa (peri 0) ya da 100'de XP kırpılır.
    if ch.peri_level between 1 and (pc->>'max')::int - 1 then
      pool := ch.peri_xp + p_add;
      loop
        need := (pc->>'need_base')::bigint + (ch.peri_level - 1) * (pc->>'need_step')::bigint;
        exit when ch.peri_level >= (pc->>'max')::int or pool < need;
        pool := pool - need; ch.peri_level := ch.peri_level + 1;
      end loop;
      if ch.peri_level >= (pc->>'max')::int then clipped := pool; pool := 0; end if;
    else
      pool := 0; clipped := p_add;
    end if;
    update public.km_character set peri_level = ch.peri_level, peri_xp = pool, revision = revision + 1 where id = p_char;
    insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note)
      values (p_char, p_receipt, 'xp', p_add - clipped, pool, 'peri');
    if clipped > 0 then
      insert into public.km_ledger(character_id, receipt_id, kind, delta, note)
        values (p_char, p_receipt, 'xp_clipped', clipped, case when old_peri = 0 then 'peri dönüşümü yapılmadı' else 'peri tavanı' end);
    end if;
    return jsonb_build_object('level', ch.level, 'peri_level', ch.peri_level, 'peri_xp', pool, 'xp', 0, 'bank_xp', ch.bank_xp,
      'cap', cap, 'levels_gained', 0, 'peri_gained', ch.peri_level - old_peri, 'clipped', clipped);
  end if;
  pool := ch.xp + ch.bank_xp + p_add;
  while ch.level < maxl and ch.level < cap and pool >= km_private.level_need(ch.level) loop
    pool := pool - km_private.level_need(ch.level);
    ch.level := ch.level + 1;
  end loop;
  if ch.level >= maxl then
    clipped := pool; pool := 0;   -- 500'e ulaşınca fazlası Peri'ye geçmez: Peri dönüşümü ayrı, açık bir işlemdir.
  elsif pool >= km_private.level_need(ch.level) then
    bank := pool - (km_private.level_need(ch.level) - 1);
    pool := km_private.level_need(ch.level) - 1;
    if bank > km_private.bank_max(ch.level) then
      clipped := bank - km_private.bank_max(ch.level);
      bank := km_private.bank_max(ch.level);
    end if;
  end if;
  update public.km_character set level = ch.level, xp = pool, bank_xp = bank, revision = revision + 1 where id = p_char;
  insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after)
    values (p_char, p_receipt, 'xp', p_add, pool);
  if bank <> ch.bank_xp then
    insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after)
      values (p_char, p_receipt, 'xp_bank', bank - ch.bank_xp, bank);
  end if;
  if clipped > 0 then
    insert into public.km_ledger(character_id, receipt_id, kind, delta, note)
      values (p_char, p_receipt, 'xp_clipped', clipped, 'günlük sınır bankası dolu ya da tavan');
  end if;
  return jsonb_build_object('level', ch.level, 'peri_level', ch.peri_level, 'xp', pool, 'bank_xp', bank, 'cap', cap,
    'levels_gained', ch.level - old_level, 'peri_gained', 0, 'clipped', clipped);
end $$;

-- ------------------------------------------------------------------ RPC: karakter (oyun kimlikleri)
drop function public.km_create_character(integer, text, text, text, text);
create function public.km_create_character(p_slot integer, p_name text, p_class text, p_gender text, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid();
  h text := md5(concat_ws('|', p_slot, p_name, p_class, p_gender));
  prev jsonb; rid uuid := gen_random_uuid(); cid uuid; cv text; res jsonb;
begin
  perform km_private.rate_check(uid, 'create_character');
  insert into public.km_account(user_id) values (uid) on conflict do nothing;
  perform 1 from public.km_account where user_id = uid for update;
  prev := km_private.replay(uid, p_idem, 'create_character', h);
  if prev is not null then return prev; end if;
  select id into cv from public.km_content_version where active;
  if cv is null then raise exception 'KM_CONTENT: etkin içerik sürümü yok' using errcode = 'P0001'; end if;
  begin
    insert into public.km_character(user_id, slot, name, class, gender, born_day, content_version)
      values (uid, p_slot, p_name, p_class, p_gender, km_private.day(km_private.now()), cv)
      returning id into cid;
  exception when unique_violation then
    raise exception 'KM_CONFLICT: bu yuva dolu' using errcode = '23505';
  end;
  insert into public.km_wallet(character_id) values (cid);
  res := jsonb_build_object('ok', true, 'receipt', rid, 'character_id', cid, 'revision', 1);
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, cid, 'create_character', p_idem, h, res);
  return res;
end $$;

-- ------------------------------------------------------------------ RPC: koşu (rezervasyon + olay + bitiş)
drop function public.km_run_reserve(uuid, text, integer, text);
create function public.km_run_reserve(p_character uuid, p_code text, p_difficulty integer, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid();
  h text := md5(concat_ws('|', p_character, p_code, p_difficulty));
  prev jsonb; ch public.km_character; c public.km_content_run; t timestamptz := km_private.now();
  today integer := km_private.day(km_private.now()); wk integer; v_used integer; v_wused integer;
  rid uuid := gen_random_uuid(); run_id uuid; res jsonb; s bigint := (floor(random() * 2147483647))::bigint;
begin
  perform km_private.rate_check(uid, 'run_reserve');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'run_reserve', h);
  if prev is not null then return prev; end if;
  wk := km_private.week(today);
  select * into c from public.km_content_run where content_version = ch.content_version and code = p_code and difficulty = p_difficulty;
  if not found or c.kind not in ('xpdungeon','xparena') then raise exception 'KM_INPUT: içerik yok' using errcode = '22023'; end if;
  if ch.level < c.req_level then raise exception 'KM_LOCKED: seviye yetersiz (%)', c.req_level using errcode = 'P0403'; end if;
  update public.km_run set status = 'expired' where character_id = ch.id and status = 'active' and expires_at < t;
  if exists (select 1 from public.km_run where character_id = ch.id and status = 'active') then
    raise exception 'KM_CONFLICT: devam eden koşu var' using errcode = 'P0409';
  end if;
  insert into public.km_daily_usage(character_id, day, content_code, used) values (ch.id, today, p_code, 0) on conflict do nothing;
  select u.used into v_used from public.km_daily_usage u where character_id = ch.id and day = today and content_code = p_code for update;
  if v_used >= c.daily_free then raise exception 'KM_NO_ENTRY: günlük hak bitti' using errcode = 'P0402'; end if;
  if c.weekly_free is not null then
    insert into public.km_weekly_usage(character_id, week, content_code, used) values (ch.id, wk, p_code, 0) on conflict do nothing;
    select u.used into v_wused from public.km_weekly_usage u where character_id = ch.id and week = wk and content_code = p_code for update;
    if v_wused >= c.weekly_free then raise exception 'KM_NO_ENTRY: haftalık hak bitti' using errcode = 'P0402'; end if;
    update public.km_weekly_usage set used = used + 1 where character_id = ch.id and week = wk and content_code = p_code;
  end if;
  update public.km_daily_usage set used = used + 1 where character_id = ch.id and day = today and content_code = p_code;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, ch.id, 'run_reserve', p_idem, h, '{}'::jsonb);
  insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note)
    values (ch.id, rid, 'entry', -1, c.daily_free - v_used - 1, p_code);
  insert into public.km_run(character_id, content_version, code, difficulty, seed, day, start_level, status,
      started_at, ends_at, expires_at, reserve_receipt, dps_ceiling)
    values (ch.id, ch.content_version, p_code, p_difficulty, s, today, ch.level, 'active',
      t, t + make_interval(secs => c.duration_s), t + make_interval(secs => c.duration_s + 120), rid,
      km_private.dps_ceiling(ch.class, ch.level, ch.peri_level))
    returning id into run_id;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'run_id', run_id, 'seed', s, 'content_version', ch.content_version,
    'kind', c.kind, 'duration_s', c.duration_s, 'started_at', t, 'ends_at', t + make_interval(secs => c.duration_s),
    'entries_left', c.daily_free - v_used - 1,
    'weekly_left', case when c.weekly_free is null then null else c.weekly_free - v_wused - 1 end);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

create or replace function km_private.run_for_owner(p_uid uuid, p_run uuid) returns public.km_run
language plpgsql security definer set search_path = '' as $$
declare r public.km_run;
begin
  select * into r from public.km_run where id = p_run;
  if not found then raise exception 'KM_FORBIDDEN: koşu yok ya da size ait değil' using errcode = '42501'; end if;
  perform km_private.lock_character(p_uid, r.character_id);
  select * into r from public.km_run where id = p_run for update;
  return r;
end $$;

-- Ara kayıt (V25 "kaldığın yerden devam"): olaylar gerçek zamanda, parça parça gönderilir.
create function public.km_run_checkpoint(p_run uuid, p_events jsonb)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); r public.km_run; t timestamptz := km_private.now(); ing record; el integer;
begin
  perform km_private.rate_check(uid, 'run_checkpoint');
  r := km_private.run_for_owner(uid, p_run);
  if r.status <> 'active' then raise exception 'KM_ALREADY: koşu kapanmış (%)', r.status using errcode = 'P0409'; end if;
  if t > r.expires_at then raise exception 'KM_EXPIRED: koşunun süresi geçti' using errcode = 'P0410'; end if;
  el := floor(extract(epoch from (t - r.started_at)) * 1000)::int;
  select * into ing from km_private.ingest(r.id, p_events, el);
  select * into r from public.km_run where id = p_run;
  return jsonb_build_object('ok', true, 'accepted', ing.accepted, 'rejected_reason', ing.reason, 'kills', r.kills,
    'wave', r.cur_wave, 'wave_mask', r.wave_mask, 'last_t', r.last_t, 'elapsed_ms', el);
end $$;

-- Devam için sunucudaki doğrulanmış durum.
create function public.km_run_state(p_run uuid)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); r public.km_run; t timestamptz := km_private.now();
begin
  r := km_private.run_for_owner(uid, p_run);
  return jsonb_build_object('run_id', r.id, 'status', r.status, 'code', r.code, 'difficulty', r.difficulty, 'seed', r.seed,
    'start_level', r.start_level, 'wave', r.cur_wave, 'wave_mask', r.wave_mask, 'kills', coalesce(r.kills, 0),
    'last_t', r.last_t, 'elapsed_ms', floor(extract(epoch from (t - r.started_at)) * 1000)::int,
    'remaining_ms', greatest(0, floor(extract(epoch from (r.ends_at - t)) * 1000)::int));
end $$;

drop function public.km_run_finish(uuid, text, integer, text);
create function public.km_run_finish(p_run uuid, p_outcome text, p_events jsonb, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid();
  h text := md5(concat_ws('|', p_run, p_outcome, coalesce(p_events, '[]'::jsonb)::text));
  prev jsonb; r public.km_run; ch public.km_character; c public.km_content_run; t timestamptz := km_private.now();
  rid uuid := gen_random_uuid(); xp bigint := 0; gold bigint := 0; xpres jsonb; res jsonb; ing record; el integer;
  tier integer; v_kills integer; won boolean := false; v_reason text;
begin
  perform km_private.rate_check(uid, 'run_finish');
  if p_outcome not in ('victory','defeat','abandoned') then raise exception 'KM_INPUT: geçersiz sonuç' using errcode = '22023'; end if;
  r := km_private.run_for_owner(uid, p_run);
  prev := km_private.replay(uid, p_idem, 'run_finish', h);
  if prev is not null then return prev; end if;
  if r.status <> 'active' then raise exception 'KM_ALREADY: koşu kapanmış (%)', r.status using errcode = 'P0409'; end if;
  if t > r.expires_at then
    update public.km_run set status = 'expired' where id = r.id;
    raise exception 'KM_EXPIRED: koşunun süresi geçti' using errcode = 'P0410';
  end if;
  select * into ch from public.km_character where id = r.character_id;
  select * into c from public.km_content_run where content_version = r.content_version and code = r.code and difficulty = r.difficulty;
  el := floor(extract(epoch from (t - r.started_at)) * 1000)::int;
  if p_outcome = 'victory' and p_events is not null then
    select * into ing from km_private.ingest(r.id, p_events, el);
    v_reason := ing.reason;
  end if;
  select * into r from public.km_run where id = p_run;
  v_kills := coalesce(r.kills, 0);
  tier := km_private.tier_level(c.rules, r.start_level);
  if p_outcome = 'victory' then
    if c.kind = 'xpdungeon' then
      -- V26: süre bitince ayakta kalan, doğrulanmış öldürme kadar XP alır.
      if t < r.ends_at - interval '3 seconds' then
        raise exception 'KM_EARLY: süre dolmadan zafer bildirilemez' using errcode = 'P0403';
      end if;
      won := true;
      -- Önce çarp, sonra böl: NUMERIC ara yuvarlaması (ör. 3·95·0,8/9·1,5 = 37,99…) olmasın.
      xp := v_kills * greatest(1, floor(tier * 95 * (km_private.cfg('xpdungeon')->>'xp_num')::numeric
              * coalesce((c.rules->>'xp_mul')::numeric, 1) / (km_private.cfg('xpdungeon')->>'xp_den')::numeric))::bigint;
    else
      -- XP Arenası: tek rakip; zafer yalnız rakibin doğrulanmış ölümüyle.
      won := v_kills >= 1;
      if not won then raise exception 'KM_NOT_WON: rakibin ölümü doğrulanmadı' using errcode = 'P0403'; end if;
      xp := greatest(1, floor(tier * 95 * (km_private.cfg('xparena')->>'prize_factor')::numeric
              * coalesce((c.rules->>'xp_mul')::numeric, 1)))::bigint;
    end if;
    gold := c.victory_gold;
  end if;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, ch.id, 'run_finish', p_idem, h, '{}'::jsonb);
  if won then
    xpres := km_private.apply_xp(ch.id, xp, rid);
    perform km_private.add_gold(ch.id, gold, rid, 'run:' || r.code);
  end if;
  update public.km_run set status = p_outcome, finish_receipt = rid where id = r.id;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'run_id', r.id, 'outcome', p_outcome, 'kills', v_kills,
    'rejected_reason', v_reason, 'anomalies', r.anomalies, 'xp_added', xp, 'gold_added', gold, 'progress', xpres,
    'revision', (select revision from public.km_character where id = ch.id));
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

-- ------------------------------------------------------------------ RPC: Peri dönüşümü
create function public.km_peri_ascend(p_character uuid, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(p_character::text); prev jsonb; ch public.km_character; rid uuid := gen_random_uuid(); res jsonb;
begin
  perform km_private.rate_check(uid, 'peri_ascend');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'peri_ascend', h);
  if prev is not null then return prev; end if;
  if ch.level < 500 then raise exception 'KM_LOCKED: Peri için Sv 500 gerekir' using errcode = 'P0403'; end if;
  if ch.peri_level > 0 then raise exception 'KM_ALREADY: Peri dönüşümü yapılmış' using errcode = 'P0409'; end if;
  update public.km_character set peri_level = 1, peri_xp = 0, revision = revision + 1 where id = ch.id;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'peri_level', 1);
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, once_key, result)
    values (rid, uid, ch.id, 'peri_ascend', p_idem, h, 'peri_ascend', res);
  return res;
end $$;

-- ------------------------------------------------------------------ RPC: çevrim dışı kayıt aktarımı (N07)
-- Politika (TASLAK, onay bekliyor): seviye/Peri/hikâye ilerlemesi taşınır; altın seviye başına tavanla kırpılır
-- (fazlası defterde 'import_unverified' notuyla görünür, verilmez); eşyalar sunucu kataloğu olmadığı için taşınmaz.
-- Yerel kayıt asla silinmez/değiştirilmez. Hesap başına bir kez.
create or replace function km_private.import_plan(p_save jsonb) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  cfg jsonb := km_private.cfg('import'); issues jsonb := '[]'::jsonb; lv integer; xp bigint; cls text; gen text; nm text;
  mi integer; gold bigint; gold_cap bigint; peri integer := 0; perixp bigint := 0; ok boolean := true;
begin
  if p_save is null or jsonb_typeof(p_save) <> 'object' then
    return jsonb_build_object('ok', false, 'issues', jsonb_build_array('kayıt nesne değil'));
  end if;
  if octet_length(p_save::text) > 2000000 then return jsonb_build_object('ok', false, 'issues', jsonb_build_array('kayıt çok büyük')); end if;
  cls := p_save->>'classId';
  if cls is null or cls not in ('guardian','scout','weaver') then ok := false; issues := issues || to_jsonb('geçersiz sınıf'::text); end if;
  gen := case when p_save->>'gender' = 'f' then 'f' else 'm' end;
  nm := coalesce(nullif(regexp_replace(coalesce(p_save->>'heroName', ''), '[<>&"''`\\]', '', 'g'), ''), 'Kahraman');
  nm := left(nm, 16); if char_length(nm) < 2 then nm := 'Kahraman'; end if;
  if jsonb_typeof(p_save->'level') <> 'number' or (p_save->>'level')::numeric <> floor((p_save->>'level')::numeric)
     or (p_save->>'level')::numeric < 1 or (p_save->>'level')::numeric > (cfg->>'max_level')::int then
    ok := false; issues := issues || to_jsonb('geçersiz seviye'::text); lv := 1;
  else lv := (p_save->>'level')::int; end if;
  xp := case when jsonb_typeof(p_save->'xp') = 'number' and (p_save->>'xp')::numeric >= 0 then floor((p_save->>'xp')::numeric)::bigint else 0 end;
  if lv < 500 and xp >= 95::bigint * lv then xp := 95::bigint * lv - 1; issues := issues || to_jsonb('XP seviye eşiğinde kırpıldı'::text); end if;
  if lv >= 500 then xp := 0; end if;
  mi := case when jsonb_typeof(p_save->'missionIndex') = 'number' then greatest(0, least(10000, floor((p_save->>'missionIndex')::numeric)::int)) else 0 end;
  gold := case when jsonb_typeof(p_save->'coins') = 'number' and (p_save->>'coins')::numeric >= 0 then floor(least((p_save->>'coins')::numeric, 9e15))::bigint else 0 end;
  gold_cap := lv::bigint * (cfg->>'gold_per_level')::bigint;
  if gold > gold_cap then issues := issues || to_jsonb(format('altın %s → %s (doğrulanamayan kısım verilmez)', gold, gold_cap)); end if;
  if lv = 500 and jsonb_typeof(p_save->'peri165') = 'object' and jsonb_typeof(p_save->'peri165'->'lv') = 'number' then
    peri := greatest(0, least(100, floor((p_save->'peri165'->>'lv')::numeric)::int));
    perixp := case when peri between 1 and 99 and jsonb_typeof(p_save->'peri165'->'xp') = 'number'
      then greatest(0, least(floor((p_save->'peri165'->>'xp')::numeric)::bigint, 47500 + (peri - 1) * 950 - 1)) else 0 end;
  end if;
  if jsonb_typeof(p_save->'inv') = 'array' and jsonb_array_length(p_save->'inv') > 0 then
    issues := issues || to_jsonb(format('%s eşya taşınmadı (sunucu eşya kataloğu henüz yok)', jsonb_array_length(p_save->'inv')));
  end if;
  return jsonb_build_object('ok', ok, 'issues', issues, 'source_version', p_save->>'saveVersion',
    'target', jsonb_build_object('class', cls, 'gender', gen, 'name', nm, 'level', lv, 'xp', xp, 'peri_level', peri, 'peri_xp', perixp,
      'mission_index', mi, 'gold', least(gold, gold_cap), 'gold_unverified', greatest(0, gold - gold_cap)));
end $$;

create function public.km_import_preview(p_save jsonb)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); done timestamptz;
begin
  perform km_private.rate_check(uid, 'import_preview');
  select imported_at into done from public.km_account where user_id = uid;
  return km_private.import_plan(p_save) || jsonb_build_object('dry_run', true, 'already_imported', done is not null);
end $$;

create function public.km_import_commit(p_slot integer, p_save jsonb, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_slot, coalesce(p_save, 'null'::jsonb)::text));
  prev jsonb; plan jsonb; tg jsonb; acc public.km_account; cv text; cid uuid; rid uuid := gen_random_uuid(); res jsonb;
  today integer := km_private.day(km_private.now()); born integer; lc jsonb := km_private.cfg('level_cap'); m integer;
begin
  perform km_private.rate_check(uid, 'import_commit');
  insert into public.km_account(user_id) values (uid) on conflict do nothing;
  select * into acc from public.km_account where user_id = uid for update;
  prev := km_private.replay(uid, p_idem, 'import_commit', h);
  if prev is not null then return prev; end if;
  if acc.imported_at is not null then raise exception 'KM_ALREADY: bu hesaba aktarım yapılmış' using errcode = 'P0409'; end if;
  plan := km_private.import_plan(p_save);
  if not (plan->>'ok')::boolean then raise exception 'KM_INPUT: kayıt doğrulanamadı %', plan->'issues' using errcode = '22023'; end if;
  tg := plan->'target';
  select id into cv from public.km_content_version where active;
  -- V26 eski kayıt kuralı: mevcut seviye her zaman bugünkü sınırın içinde kalacak doğum günü.
  born := today - greatest(0, ceil(((tg->>'level')::int - (lc->>'first')::int) / (lc->>'step')::numeric)::int);
  begin
    insert into public.km_character(user_id, slot, name, class, gender, level, xp, peri_level, peri_xp, born_day, content_version)
      values (uid, p_slot, tg->>'name', tg->>'class', tg->>'gender', (tg->>'level')::int, (tg->>'xp')::bigint,
              (tg->>'peri_level')::int, (tg->>'peri_xp')::bigint, born, cv)
      returning id into cid;
  exception when unique_violation then
    raise exception 'KM_CONFLICT: bu yuva dolu' using errcode = '23505';
  end;
  insert into public.km_wallet(character_id) values (cid);
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, once_key, result)
    values (rid, uid, cid, 'import_commit', p_idem, h, 'import', '{}'::jsonb);
  perform km_private.add_gold(cid, (tg->>'gold')::bigint, rid, 'import');
  if (tg->>'gold_unverified')::bigint > 0 then
    insert into public.km_ledger(character_id, receipt_id, kind, delta, note)
      values (cid, rid, 'gold', 0, 'import_unverified:' || (tg->>'gold_unverified'));
  end if;
  -- Hikâye ilerlemesi: missionIndex'ten küçük görevler ödülsüz "teslim edildi" sayılır (çift ödül olmasın).
  for m in select mission_id from public.km_content_mission where content_version = cv and mission_id <= (tg->>'mission_index')::int loop
    insert into public.km_receipt(user_id, character_id, op, idem_key, args_hash, once_key, result)
      values (uid, cid, 'import_mission', 'imp.' || rid::text || '.' || m, h, 'mission:' || m, jsonb_build_object('imported', true));
  end loop;
  update public.km_account set imported_at = km_private.now(), import_receipt = rid where user_id = uid;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'character_id', cid) || plan;
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

-- ------------------------------------------------------------------ RPC: tek yazıcı oturum (iki cihaz)
create function public.km_session_open(p_device text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); ep bigint; prev_dev text;
begin
  perform km_private.rate_check(uid, 'session_open');
  if p_device is null or p_device !~ '^[A-Za-z0-9_.:-]{8,80}$' then raise exception 'KM_INPUT: geçersiz cihaz kimliği' using errcode = '22023'; end if;
  insert into public.km_account(user_id) values (uid) on conflict do nothing;
  select device_id into prev_dev from public.km_online_session where user_id = uid for update;
  insert into public.km_online_session as s (user_id, device_id, epoch, opened_at) values (uid, p_device, 1, km_private.now())
    on conflict (user_id) do update set device_id = excluded.device_id, epoch = s.epoch + 1, opened_at = excluded.opened_at
    returning epoch into ep;
  return jsonb_build_object('ok', true, 'epoch', ep, 'took_over_from', case when prev_dev is distinct from p_device then prev_dev end);
end $$;

drop function public.km_save_profile(uuid, bigint, jsonb);
create function public.km_save_profile(p_character uuid, p_expected_revision bigint, p_profile jsonb, p_session_epoch bigint)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); ch public.km_character; k text; ep bigint;
begin
  perform km_private.rate_check(uid, 'save_profile');
  if p_profile is null or jsonb_typeof(p_profile) <> 'object' then raise exception 'KM_INPUT: profil nesne olmalı' using errcode = '22023'; end if;
  if octet_length(p_profile::text) > (km_private.cfg('profile_max_bytes')->>'value')::int then
    raise exception 'KM_INPUT: profil çok büyük' using errcode = '22023';
  end if;
  for k in select jsonb_object_keys(p_profile) loop
    if lower(k) in ('xp','level','gold','coins','items','inv','wallet','bank_xp','peri_level','peri_xp','born_day','peri165') then
      raise exception 'KM_INPUT: yetkili alan profilde yazılamaz (%)', k using errcode = '22023';
    end if;
  end loop;
  ch := km_private.lock_character(uid, p_character);
  select epoch into ep from public.km_online_session where user_id = uid;
  if ep is null or ep <> p_session_epoch then
    return jsonb_build_object('ok', false, 'error', 'KM_SESSION', 'epoch', ep);
  end if;
  if ch.revision <> p_expected_revision then
    return jsonb_build_object('ok', false, 'error', 'KM_STALE', 'revision', ch.revision);
  end if;
  update public.km_character set profile = p_profile, revision = revision + 1 where id = ch.id;
  return jsonb_build_object('ok', true, 'revision', ch.revision + 1);
end $$;

create or replace function public.km_server_time()
returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('now', km_private.now(), 'day', km_private.day(km_private.now()),
    'week', km_private.week(km_private.day(km_private.now())), 'api', '1.1')
$$;

-- ------------------------------------------------------------------ yetkiler
revoke all on all functions in schema km_private from public, anon, authenticated;
revoke all on function public.km_create_character(integer, text, text, text, text), public.km_run_reserve(uuid, text, integer, text),
  public.km_run_checkpoint(uuid, jsonb), public.km_run_state(uuid), public.km_run_finish(uuid, text, jsonb, text),
  public.km_peri_ascend(uuid, text), public.km_import_preview(jsonb), public.km_import_commit(integer, jsonb, text),
  public.km_session_open(text), public.km_save_profile(uuid, bigint, jsonb, bigint), public.km_server_time() from public, anon;
grant execute on function public.km_create_character(integer, text, text, text, text), public.km_run_reserve(uuid, text, integer, text),
  public.km_run_checkpoint(uuid, jsonb), public.km_run_state(uuid), public.km_run_finish(uuid, text, jsonb, text),
  public.km_peri_ascend(uuid, text), public.km_import_preview(jsonb), public.km_import_commit(integer, jsonb, text),
  public.km_session_open(text), public.km_save_profile(uuid, bigint, jsonb, bigint), public.km_server_time() to authenticated;

commit;
