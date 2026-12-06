-- Kırık Mühür — A0 çevrim içi temel, migration 0001 (api v1).
-- Hedef: Supabase PostgreSQL (auth.uid(), anon/authenticated rolleri). Yerelde
-- db/local/00_supabase_auth_stub.sql ile test edilir.
-- İlke: istemci hiçbir tabloya doğrudan yazamaz; tüm mutasyonlar aşağıdaki
-- SECURITY DEFINER RPC'lerinden, sahiplik kontrolü + idempotency makbuzu ile geçer.
-- Yıkıcı işlem yok: yalnız create. Geri dönüş: db/migrations/0001_foundation.down.sql (yalnız test ortamı).

begin;

create schema if not exists km_private;
revoke all on schema km_private from public;

-- ---------------------------------------------------------------- içerik / ayar
create table public.km_content_version (
  id text primary key,
  active boolean not null default false,
  created_at timestamptz not null default now()
);
create unique index km_content_version_one_active on public.km_content_version (active) where active;

-- Görev ödül tablosu. Değerler içerik sürümüne bağlı; sunucu kendi tablosundan okur,
-- istemcinin bildirdiği ödül miktarı hiçbir yerde kullanılmaz.
create table public.km_content_mission (
  content_version text not null references public.km_content_version(id),
  mission_id integer not null check (mission_id > 0),
  prev_mission integer check (prev_mission is null or prev_mission > 0),
  req_level integer not null default 1 check (req_level between 1 and 500),
  xp bigint not null default 0 check (xp between 0 and 100000000),
  gold bigint not null default 0 check (gold between 0 and 100000000),
  item_code text check (item_code is null or item_code ~ '^[a-z0-9_.-]{1,64}$'),
  primary key (content_version, mission_id)
);

-- Süreli içerik (XP Zindanı, XP Arenası ...). kill_cap_per_min: istemci öldürme iddiasının üst sınırı.
create table public.km_content_run (
  content_version text not null references public.km_content_version(id),
  code text not null check (code ~ '^[a-z0-9_]{1,32}$'),
  difficulty smallint not null check (difficulty between 1 and 4),
  req_level integer not null check (req_level between 1 and 500),
  daily_free smallint not null check (daily_free between 0 and 20),
  duration_s integer not null check (duration_s between 10 and 3600),
  xp_per_kill bigint not null check (xp_per_kill between 0 and 10000000),
  kill_cap_per_min integer not null check (kill_cap_per_min between 0 and 600),
  victory_gold bigint not null default 0 check (victory_gold >= 0),
  primary key (content_version, code, difficulty)
);

-- Sunucu ayarları (anahtar/değer). Değerler V26 TASLAK değerleridir; onay kaydı docs/ONAY_BEKLEYENLER.md.
create table km_private.config (
  key text primary key,
  value jsonb not null
);
insert into km_private.config(key, value) values
  ('level_cap', '{"first":20,"step":10,"base":10,"bank_levels":10,"max":500,"status":"V26_TASLAK"}'),
  ('bag_capacity', '{"slots":60,"status":"TEST_DEGERI"}'),
  ('profile_max_bytes', '{"value":32768}'),
  ('rate_limit', '{"window_s":60,"max_calls":60}');

-- Test saati: yalnız veritabanı sahibi yazabilir; üretimde satır olmamalı.
create table km_private.clock (
  id boolean primary key default true check (id),
  offset_s bigint not null default 0
);

-- ---------------------------------------------------------------- oyuncu verisi
create table public.km_account (
  user_id uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);

create table public.km_character (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.km_account(user_id) on delete cascade,
  slot smallint not null check (slot between 1 and 3),
  name text not null check (char_length(name) between 2 and 16 and name !~ '[<>&"''`\\]'),
  class text not null check (class in ('savasci','okcu','buyucu')),
  gender text not null check (gender in ('erkek','kadin')),
  level integer not null default 1 check (level between 1 and 500),
  xp bigint not null default 0 check (xp >= 0),
  bank_xp bigint not null default 0 check (bank_xp >= 0),
  peri_level integer not null default 0 check (peri_level between 0 and 100),
  born_day integer not null,               -- TSİ gün numarası, asla değiştirilmez
  content_version text not null references public.km_content_version(id),
  revision bigint not null default 1 check (revision >= 1),
  profile jsonb not null default '{}'::jsonb check (jsonb_typeof(profile) = 'object'),
  created_at timestamptz not null default now(),
  unique (user_id, slot)
);
create index km_character_user on public.km_character(user_id);

create table public.km_wallet (
  character_id uuid primary key references public.km_character(id) on delete cascade,
  gold bigint not null default 0 check (gold >= 0)
);

create table public.km_receipt (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.km_account(user_id) on delete cascade,
  character_id uuid references public.km_character(id) on delete cascade,
  op text not null,
  idem_key text not null check (idem_key ~ '^[A-Za-z0-9_.:-]{8,80}$'),
  args_hash text not null,
  once_key text,                          -- tek seferlik işlemler (ör. mission:5)
  result jsonb not null,
  created_at timestamptz not null default now(),
  unique (user_id, idem_key)
);
create unique index km_receipt_once on public.km_receipt(character_id, once_key) where once_key is not null;

create table public.km_ledger (
  id bigserial primary key,
  character_id uuid not null references public.km_character(id) on delete cascade,
  receipt_id uuid not null references public.km_receipt(id) on delete cascade,
  kind text not null check (kind in ('gold','xp','xp_bank','xp_clipped','item','entry')),
  delta bigint not null,
  balance_after bigint,
  note text,
  created_at timestamptz not null default now()
);
create index km_ledger_char on public.km_ledger(character_id, id);

create table public.km_item (
  id uuid primary key default gen_random_uuid(),
  character_id uuid not null references public.km_character(id) on delete cascade,
  code text not null check (code ~ '^[a-z0-9_.-]{1,64}$'),
  location text not null check (location in ('bag','equip','depot','mail')),
  receipt_id uuid references public.km_receipt(id),
  created_at timestamptz not null default now()
);
create index km_item_char on public.km_item(character_id, location);

create table public.km_daily_usage (
  character_id uuid not null references public.km_character(id) on delete cascade,
  day integer not null,
  content_code text not null,
  used smallint not null default 0 check (used >= 0),
  primary key (character_id, day, content_code)
);

create table public.km_run (
  id uuid primary key default gen_random_uuid(),
  character_id uuid not null references public.km_character(id) on delete cascade,
  content_version text not null,
  code text not null,
  difficulty smallint not null,
  seed bigint not null,
  day integer not null,
  start_level integer not null,
  status text not null check (status in ('active','victory','defeat','abandoned','expired')),
  started_at timestamptz not null,
  ends_at timestamptz not null,
  expires_at timestamptz not null,
  kills integer check (kills is null or kills >= 0),
  reserve_receipt uuid not null references public.km_receipt(id),
  finish_receipt uuid references public.km_receipt(id),
  foreign key (content_version, code, difficulty) references public.km_content_run(content_version, code, difficulty)
);
create unique index km_run_one_active on public.km_run(character_id) where status = 'active';

create table km_private.rate (
  user_id uuid not null,
  op text not null,
  window_start bigint not null,
  calls integer not null,
  primary key (user_id, op)
);

-- ---------------------------------------------------------------- yetkiler + RLS
-- Supabase varsayılan geniş yetkileri geri al; yalnız okuma ver.
revoke all on all tables in schema public from anon, authenticated;
revoke all on all sequences in schema public from anon, authenticated;
revoke all on all tables in schema km_private from public, anon, authenticated;

alter table public.km_content_version enable row level security;
alter table public.km_content_mission enable row level security;
alter table public.km_content_run enable row level security;
alter table public.km_account enable row level security;
alter table public.km_character enable row level security;
alter table public.km_wallet enable row level security;
alter table public.km_receipt enable row level security;
alter table public.km_ledger enable row level security;
alter table public.km_item enable row level security;
alter table public.km_daily_usage enable row level security;
alter table public.km_run enable row level security;

grant select on public.km_content_version, public.km_content_mission, public.km_content_run to authenticated;
grant select on public.km_account, public.km_character, public.km_wallet, public.km_receipt,
  public.km_ledger, public.km_item, public.km_daily_usage, public.km_run to authenticated;

create policy content_read on public.km_content_version for select to authenticated using (true);
create policy content_read on public.km_content_mission for select to authenticated using (true);
create policy content_read on public.km_content_run for select to authenticated using (true);
create policy own_read on public.km_account for select to authenticated using (user_id = (select auth.uid()));
create policy own_read on public.km_character for select to authenticated using (user_id = (select auth.uid()));
create policy own_read on public.km_receipt for select to authenticated using (user_id = (select auth.uid()));
create policy own_read on public.km_wallet for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_ledger for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_item for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_daily_usage for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_run for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));

-- ---------------------------------------------------------------- özel yardımcılar
create or replace function km_private.now() returns timestamptz
language sql stable security definer set search_path = '' as $$
  select now() + make_interval(secs => coalesce((select offset_s from km_private.clock where id), 0))
$$;

-- İstemcideki km3101Day ile aynı: TSİ (UTC+3) gün numarası.
create or replace function km_private.day(p_ts timestamptz) returns integer
language sql immutable set search_path = '' as $$
  select floor((extract(epoch from p_ts) + 3 * 3600) / 86400)::integer
$$;

create or replace function km_private.cfg(p_key text) returns jsonb
language sql stable security definer set search_path = '' as $$
  select value from km_private.config where key = p_key
$$;

create or replace function km_private.uid() returns uuid
language plpgsql stable security definer set search_path = '' as $$
declare v uuid := auth.uid();
begin
  if v is null then raise exception 'KM_AUTH: oturum yok' using errcode = '28000'; end if;
  return v;
end $$;

create or replace function km_private.rate_check(p_uid uuid, p_op text) returns void
language plpgsql security definer set search_path = '' as $$
declare
  c jsonb := km_private.cfg('rate_limit');
  w bigint := floor(extract(epoch from km_private.now()) / (c->>'window_s')::int);
  n integer;
begin
  insert into km_private.rate as r (user_id, op, window_start, calls) values (p_uid, p_op, w, 1)
  on conflict (user_id, op) do update
    set calls = case when r.window_start = w then r.calls + 1 else 1 end, window_start = w
  returning calls into n;
  if n > (c->>'max_calls')::int then
    raise exception 'KM_RATE: çok fazla istek' using errcode = 'P0429';
  end if;
end $$;

-- Sahiplik + satır kilidi. Bütün karakter mutasyonları bu kilidin altında sıralanır.
create or replace function km_private.lock_character(p_uid uuid, p_character uuid)
returns public.km_character
language plpgsql security definer set search_path = '' as $$
declare r public.km_character;
begin
  select * into r from public.km_character where id = p_character and user_id = p_uid for update;
  if not found then raise exception 'KM_FORBIDDEN: karakter yok ya da size ait değil' using errcode = '42501'; end if;
  return r;
end $$;

-- Daha önce aynı idempotency anahtarıyla işlem yapıldıysa aynı makbuzu döndürür.
create or replace function km_private.replay(p_uid uuid, p_idem text, p_op text, p_args_hash text)
returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare r public.km_receipt;
begin
  if p_idem is null or p_idem !~ '^[A-Za-z0-9_.:-]{8,80}$' then
    raise exception 'KM_INPUT: geçersiz idempotency anahtarı' using errcode = '22023';
  end if;
  select * into r from public.km_receipt where user_id = p_uid and idem_key = p_idem;
  if not found then return null; end if;
  if r.op <> p_op or r.args_hash <> p_args_hash then
    raise exception 'KM_IDEM_CONFLICT: anahtar başka bir işlemde kullanılmış' using errcode = '22023';
  end if;
  return r.result || jsonb_build_object('replayed', true);
end $$;

create or replace function km_private.level_need(p_level integer) returns bigint
language sql immutable set search_path = '' as $$ select 95::bigint * p_level $$;

create or replace function km_private.bank_max(p_level integer) returns bigint
language sql stable security definer set search_path = '' as $$
  select coalesce(sum(95::bigint * l), 0)
  from generate_series(p_level, least(499, p_level + ((km_private.cfg('level_cap')->>'bank_levels')::int) - 1)) l
$$;

create or replace function km_private.level_cap(p_born integer, p_today integer) returns integer
language sql stable security definer set search_path = '' as $$
  select least((c->>'max')::int, (c->>'base')::int + (c->>'step')::int * greatest(1, p_today - p_born + 1))
  from (select km_private.cfg('level_cap') c) x
$$;

-- V26 taslak modelinin sunucu karşılığı. Seviye düşmez; sınırda XP bankaya, banka doluysa kırpılır.
create or replace function km_private.apply_xp(p_char uuid, p_add bigint, p_receipt uuid)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  ch public.km_character;
  today integer := km_private.day(km_private.now());
  cap integer;
  pool bigint;
  old_level integer;
  bank bigint := 0;
  clipped bigint := 0;
  maxl integer := (km_private.cfg('level_cap')->>'max')::int;
begin
  if p_add < 0 then raise exception 'KM_INPUT: negatif XP' using errcode = '22023'; end if;
  select * into ch from public.km_character where id = p_char for update;
  cap := km_private.level_cap(ch.born_day, today);
  old_level := ch.level;
  pool := ch.xp + ch.bank_xp + p_add;
  while ch.level < maxl and ch.level < cap and pool >= km_private.level_need(ch.level) loop
    pool := pool - km_private.level_need(ch.level);
    ch.level := ch.level + 1;
  end loop;
  if ch.level >= maxl then
    clipped := pool; pool := 0;   -- Peri ilerlemesi henüz sunucuda yok: kırpılan XP defterde görünür.
  elsif pool >= km_private.level_need(ch.level) then
    bank := pool - (km_private.level_need(ch.level) - 1);
    pool := km_private.level_need(ch.level) - 1;
    if bank > km_private.bank_max(ch.level) then
      clipped := bank - km_private.bank_max(ch.level);
      bank := km_private.bank_max(ch.level);
    end if;
  end if;
  update public.km_character set level = ch.level, xp = pool, bank_xp = bank, revision = revision + 1
   where id = p_char;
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
  return jsonb_build_object('level', ch.level, 'xp', pool, 'bank_xp', bank, 'cap', cap,
    'levels_gained', ch.level - old_level, 'clipped', clipped);
end $$;

create or replace function km_private.add_gold(p_char uuid, p_delta bigint, p_receipt uuid, p_note text)
returns bigint
language plpgsql security definer set search_path = '' as $$
declare bal bigint;
begin
  update public.km_wallet set gold = gold + p_delta where character_id = p_char returning gold into bal;
  -- check (gold >= 0) negatif bakiyeyi transaction düzeyinde reddeder.
  insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note)
    values (p_char, p_receipt, 'gold', p_delta, bal, p_note);
  return bal;
end $$;

create or replace function km_private.grant_item(p_char uuid, p_code text, p_receipt uuid)
returns text
language plpgsql security definer set search_path = '' as $$
declare n integer; loc text;
begin
  select count(*) into n from public.km_item where character_id = p_char and location = 'bag';
  loc := case when n >= (km_private.cfg('bag_capacity')->>'slots')::int then 'mail' else 'bag' end;
  insert into public.km_item(character_id, code, location, receipt_id) values (p_char, p_code, loc, p_receipt);
  insert into public.km_ledger(character_id, receipt_id, kind, delta, note) values (p_char, p_receipt, 'item', 1, p_code || '@' || loc);
  return loc;
end $$;

-- ---------------------------------------------------------------- RPC (istemci API v1)
create or replace function public.km_create_character(p_slot integer, p_name text, p_class text, p_gender text, p_idem text)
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
  insert into public.km_character(user_id, slot, name, class, gender, born_day, content_version)
    values (uid, p_slot, p_name, p_class, p_gender, km_private.day(km_private.now()), cv)
    returning id into cid;
  insert into public.km_wallet(character_id) values (cid);
  res := jsonb_build_object('ok', true, 'receipt', rid, 'character_id', cid, 'revision', 1);
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, cid, 'create_character', p_idem, h, res);
  return res;
exception when unique_violation then
  raise exception 'KM_CONFLICT: bu yuva dolu' using errcode = '23505';
end $$;

create or replace function public.km_claim_mission(p_character uuid, p_mission integer, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid();
  h text := md5(concat_ws('|', p_character, p_mission));
  prev jsonb; ch public.km_character; m public.km_content_mission;
  rid uuid := gen_random_uuid(); xpres jsonb; gold bigint; loc text; res jsonb;
begin
  perform km_private.rate_check(uid, 'claim_mission');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'claim_mission', h);
  if prev is not null then return prev; end if;
  select * into m from public.km_content_mission where content_version = ch.content_version and mission_id = p_mission;
  if not found then raise exception 'KM_INPUT: görev yok' using errcode = '22023'; end if;
  if ch.level < m.req_level then raise exception 'KM_LOCKED: seviye yetersiz (%)', m.req_level using errcode = 'P0403'; end if;
  if m.prev_mission is not null and not exists (
      select 1 from public.km_receipt where character_id = ch.id and once_key = 'mission:' || m.prev_mission) then
    raise exception 'KM_LOCKED: önceki görev teslim edilmemiş' using errcode = 'P0403';
  end if;
  if exists (select 1 from public.km_receipt where character_id = ch.id and once_key = 'mission:' || p_mission) then
    raise exception 'KM_ALREADY: görev ödülü zaten alındı' using errcode = 'P0409';
  end if;
  -- Makbuz önce yazılır (ledger FK); sonuç alanı en sonda güncellenir. Hata olursa tümü geri alınır.
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, once_key, result)
    values (rid, uid, ch.id, 'claim_mission', p_idem, h, 'mission:' || p_mission, '{}'::jsonb);
  xpres := km_private.apply_xp(ch.id, m.xp, rid);
  gold := km_private.add_gold(ch.id, m.gold, rid, 'mission:' || p_mission);
  if m.item_code is not null then loc := km_private.grant_item(ch.id, m.item_code, rid); end if;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'mission', p_mission, 'xp_added', m.xp, 'gold_added', m.gold,
    'gold', gold, 'item', m.item_code, 'item_location', loc,
    'revision', (select revision from public.km_character where id = ch.id)) || jsonb_build_object('progress', xpres);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

create or replace function public.km_run_reserve(p_character uuid, p_code text, p_difficulty integer, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid();
  h text := md5(concat_ws('|', p_character, p_code, p_difficulty));
  prev jsonb; ch public.km_character; c public.km_content_run; t timestamptz := km_private.now();
  today integer := km_private.day(km_private.now()); v_used integer; rid uuid := gen_random_uuid(); run_id uuid; res jsonb;
  s bigint := (floor(random() * 2147483647))::bigint;
begin
  perform km_private.rate_check(uid, 'run_reserve');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'run_reserve', h);
  if prev is not null then return prev; end if;
  select * into c from public.km_content_run where content_version = ch.content_version and code = p_code and difficulty = p_difficulty;
  if not found then raise exception 'KM_INPUT: içerik yok' using errcode = '22023'; end if;
  if ch.level < c.req_level then raise exception 'KM_LOCKED: seviye yetersiz (%)', c.req_level using errcode = 'P0403'; end if;
  -- Süresi geçmiş aktif koşuyu kapat (ödülsüz).
  update public.km_run set status = 'expired' where character_id = ch.id and status = 'active' and expires_at < t;
  if exists (select 1 from public.km_run where character_id = ch.id and status = 'active') then
    raise exception 'KM_CONFLICT: devam eden koşu var' using errcode = 'P0409';
  end if;
  insert into public.km_daily_usage(character_id, day, content_code, used) values (ch.id, today, p_code, 0)
    on conflict do nothing;
  select u.used into v_used from public.km_daily_usage u where character_id = ch.id and day = today and content_code = p_code for update;
  if v_used >= c.daily_free then raise exception 'KM_NO_ENTRY: günlük hak bitti' using errcode = 'P0402'; end if;
  update public.km_daily_usage set used = used + 1 where character_id = ch.id and day = today and content_code = p_code;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, ch.id, 'run_reserve', p_idem, h, '{}'::jsonb);
  insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note)
    values (ch.id, rid, 'entry', -1, c.daily_free - v_used - 1, p_code);
  insert into public.km_run(character_id, content_version, code, difficulty, seed, day, start_level, status,
      started_at, ends_at, expires_at, reserve_receipt)
    values (ch.id, ch.content_version, p_code, p_difficulty, s, today, ch.level, 'active',
      t, t + make_interval(secs => c.duration_s), t + make_interval(secs => c.duration_s + 120), rid)
    returning id into run_id;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'run_id', run_id, 'seed', s, 'content_version', ch.content_version,
    'duration_s', c.duration_s, 'started_at', t, 'ends_at', t + make_interval(secs => c.duration_s),
    'entries_left', c.daily_free - v_used - 1);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

-- Sonuç: 'victory' yalnız süre dolduktan sonra (ayakta kalma). defeat/abandoned = 0 ödül.
-- Öldürme sayısı istemci iddiasıdır: kill_cap_per_min * geçen dakika ile sınırlanır (tam otorite değil; açık risk).
create or replace function public.km_run_finish(p_run uuid, p_outcome text, p_kills integer, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid();
  h text := md5(concat_ws('|', p_run, p_outcome, p_kills));
  prev jsonb; r public.km_run; ch public.km_character; c public.km_content_run; t timestamptz := km_private.now();
  rid uuid := gen_random_uuid(); v_kills integer := 0; xp bigint := 0; gold bigint := 0; xpres jsonb; res jsonb;
  elapsed numeric;
begin
  perform km_private.rate_check(uid, 'run_finish');
  if p_outcome not in ('victory','defeat','abandoned') then raise exception 'KM_INPUT: geçersiz sonuç' using errcode = '22023'; end if;
  if p_kills is null or p_kills < 0 or p_kills > 100000 then raise exception 'KM_INPUT: geçersiz öldürme' using errcode = '22023'; end if;
  select * into r from public.km_run where id = p_run;
  if not found then raise exception 'KM_FORBIDDEN: koşu yok ya da size ait değil' using errcode = '42501'; end if;
  ch := km_private.lock_character(uid, r.character_id);
  prev := km_private.replay(uid, p_idem, 'run_finish', h);
  if prev is not null then return prev; end if;
  select * into r from public.km_run where id = p_run for update;
  if r.status <> 'active' then raise exception 'KM_ALREADY: koşu kapanmış (%)', r.status using errcode = 'P0409'; end if;
  if t > r.expires_at then
    update public.km_run set status = 'expired' where id = r.id;
    raise exception 'KM_EXPIRED: koşunun süresi geçti' using errcode = 'P0410';
  end if;
  if p_outcome = 'victory' and t < r.ends_at - interval '3 seconds' then
    raise exception 'KM_EARLY: süre dolmadan zafer bildirilemez' using errcode = 'P0403';
  end if;
  select * into c from public.km_content_run where content_version = r.content_version and code = r.code and difficulty = r.difficulty;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, ch.id, 'run_finish', p_idem, h, '{}'::jsonb);
  if p_outcome = 'victory' then
    elapsed := least(extract(epoch from (t - r.started_at)), c.duration_s);
    v_kills := least(p_kills, floor(c.kill_cap_per_min * elapsed / 60)::int);
    xp := v_kills * c.xp_per_kill;
    gold := c.victory_gold;
    xpres := km_private.apply_xp(ch.id, xp, rid);
    perform km_private.add_gold(ch.id, gold, rid, 'run:' || r.code);
  end if;
  update public.km_run set status = p_outcome, kills = v_kills, finish_receipt = rid where id = r.id;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'run_id', r.id, 'outcome', p_outcome,
    'kills_claimed', p_kills, 'kills_accepted', v_kills, 'xp_added', xp, 'gold_added', gold, 'progress', xpres,
    'revision', (select revision from public.km_character where id = ch.id));
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

-- Yetkisiz profil verisi (ayarlar, görünüm). XP/seviye/altın/eşya buraya yazılamaz.
create or replace function public.km_save_profile(p_character uuid, p_expected_revision bigint, p_profile jsonb)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); ch public.km_character; k text;
begin
  perform km_private.rate_check(uid, 'save_profile');
  if p_profile is null or jsonb_typeof(p_profile) <> 'object' then raise exception 'KM_INPUT: profil nesne olmalı' using errcode = '22023'; end if;
  if octet_length(p_profile::text) > (km_private.cfg('profile_max_bytes')->>'value')::int then
    raise exception 'KM_INPUT: profil çok büyük' using errcode = '22023';
  end if;
  for k in select jsonb_object_keys(p_profile) loop
    if lower(k) in ('xp','level','gold','items','wallet','bank_xp','peri_level','born_day') then
      raise exception 'KM_INPUT: yetkili alan profilde yazılamaz (%)', k using errcode = '22023';
    end if;
  end loop;
  ch := km_private.lock_character(uid, p_character);
  if ch.revision <> p_expected_revision then
    return jsonb_build_object('ok', false, 'error', 'KM_STALE', 'revision', ch.revision);
  end if;
  update public.km_character set profile = p_profile, revision = revision + 1 where id = ch.id;
  return jsonb_build_object('ok', true, 'revision', ch.revision + 1);
end $$;

-- Sonucu bilinmeyen isteği makbuzla sorgula (N11).
create or replace function public.km_receipt_lookup(p_idem text)
returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce((select result from public.km_receipt where user_id = km_private.uid() and idem_key = p_idem),
                  jsonb_build_object('ok', false, 'error', 'KM_UNKNOWN'))
$$;

create or replace function public.km_server_time()
returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('now', km_private.now(), 'day', km_private.day(km_private.now()), 'api', 1)
$$;

-- Fonksiyon yetkileri: önce herkesten al, sonra yalnız authenticated'a API'yi ver.
revoke all on all functions in schema km_private from public, anon, authenticated;
revoke all on function public.km_create_character(integer, text, text, text, text),
  public.km_claim_mission(uuid, integer, text), public.km_run_reserve(uuid, text, integer, text),
  public.km_run_finish(uuid, text, integer, text), public.km_save_profile(uuid, bigint, jsonb),
  public.km_receipt_lookup(text), public.km_server_time() from public, anon;
grant execute on function public.km_create_character(integer, text, text, text, text),
  public.km_claim_mission(uuid, integer, text), public.km_run_reserve(uuid, text, integer, text),
  public.km_run_finish(uuid, text, integer, text), public.km_save_profile(uuid, bigint, jsonb),
  public.km_receipt_lookup(text), public.km_server_time() to authenticated;

commit;
