-- YALNIZ TEST/STAGING: migration 0005'i (V29) geri alır. tools/gen_0005_v29.py üretir.
begin;
drop function if exists public.km_rank_level(integer), public.km_rank_level_me(uuid), public.km_rank_claim_reward(text, uuid, text);
drop function if exists km_private.rank_close(text), km_private.rank_items(text, integer), km_private.rank_live(),
  km_private.rank_eligible(uuid), km_private.rank_season_open(text, text, timestamptz, timestamptz, integer);
drop table if exists public.km_rank_claim, public.km_rank_snapshot, public.km_rank_season;
drop trigger if exists km_character_progress on public.km_character;
drop trigger if exists km_character_progress_log on public.km_character;
drop function if exists km_private.trg_progress(), km_private.trg_progress_log();
drop table if exists km_private.progress_log;
alter table public.km_character drop column if exists level_reached_at, drop column if exists rank_excluded;
alter table public.km_ledger alter column created_at set default now();
create or replace function public.km_run_finish(p_run uuid, p_outcome text, p_events jsonb, p_idem text)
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
create or replace function km_private.level_cap(p_born integer, p_today integer) returns integer
language sql stable security definer set search_path = '' as $$
  select least((c->>'max')::int, (c->>'base')::int + (c->>'step')::int * greatest(1, p_today - p_born + 1))
  from (select km_private.cfg('level_cap') c) x
$$;
create or replace function km_private.level_need(p_level integer) returns bigint
language sql immutable set search_path = '' as $$ select 95::bigint * p_level $$;
drop function if exists km_private.xpd_per_kill(jsonb, integer, integer);
delete from km_private.config where key in ('level_need', 'rank');
update km_private.config set value = value - 'rule' - 'status' || '{"status":"V26_TASLAK"}'::jsonb where key = 'level_cap';
update km_private.config set value = value - 'kref' - 'status' - 'note' where key = 'xpdungeon';
revoke all on all functions in schema km_private from public, anon, authenticated;
commit;
