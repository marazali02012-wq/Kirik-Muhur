-- Kırık Mühür — migration 0003 (API v1.2): Sınav Mührü (V26 X07) sunucu yetkili.
-- Oyundaki kurallar (V26 km1106Buy / V25 KM1103): altınla günde en çok 2 alım, fiyat Sv×40 sonra Sv×80;
-- mühür tavanı 99; biletle XP Zindanı girişi yalnız günlük ücretsiz haklar bitince, günde en çok 2.
-- Ayrıca oyundaki km3165CanXP: Sv500'de Peri dönüşümü yapılmadan (ya da Peri 100'de) XP içeriği kapalı.
begin;

alter table public.km_character add column seal_tickets integer not null default 0 check (seal_tickets between 0 and 99);

insert into km_private.config(key, value) values
  ('exam_seal', '{"buy_per_day":2,"price_mul":[40,80],"cap":99,"ticket_entries_per_day":2,"for_code":"xp_zindan","source":"V26 KM1106 + V25 KM1103","status":"V26_TASLAK"}')
on conflict (key) do update set value = excluded.value;

create or replace function km_private.xp_content_open(ch public.km_character) returns boolean
language sql immutable set search_path = '' as $$
  select ch.level < 500 or ch.peri_level between 1 and 99
$$;

create function public.km_seal_buy(p_character uuid, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid(); h text := md5(p_character::text); prev jsonb; ch public.km_character;
  cfg jsonb := km_private.cfg('exam_seal'); today integer := km_private.day(km_private.now()); n integer;
  price bigint; bal bigint; rid uuid := gen_random_uuid(); res jsonb;
begin
  perform km_private.rate_check(uid, 'seal_buy');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'seal_buy', h);
  if prev is not null then return prev; end if;
  insert into public.km_daily_usage(character_id, day, content_code, used) values (ch.id, today, 'seal_buy', 0) on conflict do nothing;
  select used into n from public.km_daily_usage where character_id = ch.id and day = today and content_code = 'seal_buy' for update;
  if n >= (cfg->>'buy_per_day')::int then raise exception 'KM_LIMIT: bugünkü altın alımı doldu' using errcode = 'P0402'; end if;
  if ch.seal_tickets >= (cfg->>'cap')::int then raise exception 'KM_LIMIT: Sınav Mührü tavanı dolu' using errcode = 'P0402'; end if;
  price := ch.level::bigint * (cfg->'price_mul'->>n)::bigint;
  if (select gold from public.km_wallet where character_id = ch.id) < price then
    raise exception 'KM_GOLD: altın yetmiyor (% gerekir)', price using errcode = 'P0402';
  end if;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, ch.id, 'seal_buy', p_idem, h, '{}'::jsonb);
  bal := km_private.add_gold(ch.id, -price, rid, 'seal_buy');
  update public.km_daily_usage set used = used + 1 where character_id = ch.id and day = today and content_code = 'seal_buy';
  update public.km_character set seal_tickets = seal_tickets + 1, revision = revision + 1 where id = ch.id;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'price', price, 'gold', bal, 'seal_tickets', ch.seal_tickets + 1,
    'buys_today', n + 1, 'next_price', case when n + 1 < (cfg->>'buy_per_day')::int then ch.level::bigint * (cfg->'price_mul'->>(n + 1))::bigint end);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

-- Biletle giriş: ücretsiz hak bitmişse 1 mühür harcar. Koşu kuralları normal girişle aynı.
create function public.km_run_reserve_ticket(p_character uuid, p_code text, p_difficulty integer, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid(); h text := md5(concat_ws('|', 'ticket', p_character, p_code, p_difficulty)); prev jsonb;
  ch public.km_character; c public.km_content_run; cfg jsonb := km_private.cfg('exam_seal'); t timestamptz := km_private.now();
  today integer := km_private.day(km_private.now()); free_used integer; tk integer; rid uuid := gen_random_uuid(); run_id uuid; res jsonb;
  s bigint := (floor(random() * 2147483647))::bigint;
begin
  perform km_private.rate_check(uid, 'run_reserve');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'run_reserve_ticket', h);
  if prev is not null then return prev; end if;
  if p_code <> cfg->>'for_code' then raise exception 'KM_INPUT: bu içerik biletle açılmaz' using errcode = '22023'; end if;
  select * into c from public.km_content_run where content_version = ch.content_version and code = p_code and difficulty = p_difficulty;
  if not found then raise exception 'KM_INPUT: içerik yok' using errcode = '22023'; end if;
  if ch.level < c.req_level or not km_private.xp_content_open(ch) then raise exception 'KM_LOCKED: içerik kilitli' using errcode = 'P0403'; end if;
  update public.km_run set status = 'expired' where character_id = ch.id and status = 'active' and expires_at < t;
  if exists (select 1 from public.km_run where character_id = ch.id and status = 'active') then
    raise exception 'KM_CONFLICT: devam eden koşu var' using errcode = 'P0409';
  end if;
  select coalesce((select used from public.km_daily_usage where character_id = ch.id and day = today and content_code = p_code), 0) into free_used;
  if free_used < c.daily_free then raise exception 'KM_FREE_LEFT: önce günlük hakları kullan' using errcode = 'P0409'; end if;
  insert into public.km_daily_usage(character_id, day, content_code, used) values (ch.id, today, p_code || ':ticket', 0) on conflict do nothing;
  select used into tk from public.km_daily_usage where character_id = ch.id and day = today and content_code = p_code || ':ticket' for update;
  if tk >= (cfg->>'ticket_entries_per_day')::int then raise exception 'KM_NO_ENTRY: bugünkü bilet girişi doldu' using errcode = 'P0402'; end if;
  if ch.seal_tickets < 1 then raise exception 'KM_NO_TICKET: Sınav Mührü yok' using errcode = 'P0402'; end if;
  update public.km_daily_usage set used = used + 1 where character_id = ch.id and day = today and content_code = p_code || ':ticket';
  update public.km_character set seal_tickets = seal_tickets - 1, revision = revision + 1 where id = ch.id;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, ch.id, 'run_reserve_ticket', p_idem, h, '{}'::jsonb);
  insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note)
    values (ch.id, rid, 'entry', -1, ch.seal_tickets - 1, 'seal_ticket:' || p_code);
  insert into public.km_run(character_id, content_version, code, difficulty, seed, day, start_level, status,
      started_at, ends_at, expires_at, reserve_receipt, dps_ceiling)
    values (ch.id, ch.content_version, p_code, p_difficulty, s, today, ch.level, 'active',
      t, t + make_interval(secs => c.duration_s), t + make_interval(secs => c.duration_s + 120), rid,
      km_private.dps_ceiling(ch.class, ch.level, ch.peri_level))
    returning id into run_id;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'run_id', run_id, 'seed', s, 'kind', c.kind, 'duration_s', c.duration_s,
    'started_at', t, 'ends_at', t + make_interval(secs => c.duration_s), 'seal_tickets', ch.seal_tickets - 1,
    'ticket_entries_left', (cfg->>'ticket_entries_per_day')::int - tk - 1);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

-- Normal girişe Peri/500 kilidi (oyundaki km3165CanXP) eklenir: tek satırlık ön kontrol sarmalayıcısı yerine
-- doğrudan içerik kilidi tablosu yok; bu yüzden ön kontrol fonksiyonu.
create or replace function km_private.assert_xp_open(p_uid uuid, p_character uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare ch public.km_character;
begin
  select * into ch from public.km_character where id = p_character and user_id = p_uid;
  if found and not km_private.xp_content_open(ch) then
    raise exception 'KM_LOCKED: Sv500: XP içeriği için Peri dönüşümü gerekir' using errcode = 'P0403';
  end if;
end $$;

alter function public.km_run_reserve(uuid, text, integer, text) rename to km_run_reserve_base;
revoke all on function public.km_run_reserve_base(uuid, text, integer, text) from public, anon, authenticated;
alter function public.km_run_reserve_base(uuid, text, integer, text) set schema km_private;
create function public.km_run_reserve(p_character uuid, p_code text, p_difficulty integer, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
begin
  perform km_private.assert_xp_open(km_private.uid(), p_character);
  return km_private.km_run_reserve_base(p_character, p_code, p_difficulty, p_idem);
end $$;

revoke all on all functions in schema km_private from public, anon, authenticated;
revoke all on function public.km_seal_buy(uuid, text), public.km_run_reserve_ticket(uuid, text, integer, text),
  public.km_run_reserve(uuid, text, integer, text) from public, anon;
grant execute on function public.km_seal_buy(uuid, text), public.km_run_reserve_ticket(uuid, text, integer, text),
  public.km_run_reserve(uuid, text, integer, text) to authenticated;

create or replace function public.km_server_time()
returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('now', km_private.now(), 'day', km_private.day(km_private.now()),
    'week', km_private.week(km_private.day(km_private.now())), 'api', '1.2')
$$;

commit;
