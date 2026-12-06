-- YALNIZ TEST/STAGING: migration 0006'yı (sıralama ölçeği) geri alır; 0005 tanımlarına birebir döner.
begin;
drop trigger if exists km_receipt_import_exclude on public.km_receipt;
drop trigger if exists km_character_rank_best on public.km_character;
drop function if exists km_private.trg_import_exclude(), km_private.trg_rank_best(), km_private.rank_refresh_user(uuid);
drop index if exists public.km_character_rank;
alter table public.km_character drop column if exists rank_best, drop column if exists rank_key;
create or replace function km_private.rank_eligible(p_char uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select not c.rank_excluded
     and not exists (select 1 from public.km_receipt r where r.character_id = c.id and r.op = 'import_commit')
  from public.km_character c where c.id = p_char
$$;
create or replace function km_private.rank_live()
returns table(rnk bigint, character_id uuid, user_id uuid, name text, class text, level integer, peri_level integer,
              cur_xp bigint, reached_at timestamptz)
language sql stable security definer set search_path = '' as $$
  with best as (
    select distinct on (c.user_id) c.id, c.user_id, c.name, c.class, c.level, c.peri_level,
           case when c.peri_level > 0 then c.peri_xp else c.xp end cur_xp, c.level_reached_at
      from public.km_character c
     where km_private.rank_eligible(c.id)
     order by c.user_id, c.level desc, c.peri_level desc, case when c.peri_level > 0 then c.peri_xp else c.xp end desc,
              c.level_reached_at, c.id)
  select row_number() over (order by level desc, peri_level desc, cur_xp desc, level_reached_at, id),
         id, user_id, name, class, level, peri_level, cur_xp, level_reached_at
    from best
$$;
create or replace function public.km_rank_level(p_limit integer default 100)
returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); res jsonb;
begin
  perform km_private.rate_check(uid, 'rank_level');
  select coalesce(jsonb_agg(jsonb_build_object('rank', rnk, 'name', name, 'class', class, 'level', level,
           'peri_level', peri_level, 'xp', cur_xp, 'reached_at', reached_at) order by rnk), '[]'::jsonb)
    into res from km_private.rank_live() where rnk <= least(greatest(coalesce(p_limit, 100), 1), 100);
  return jsonb_build_object('board', 'level', 'order', 'level,peri,xp,reached_at', 'rows', res, 'at', km_private.now());
end $$;
create or replace function public.km_rank_level_me(p_character uuid)
returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); ch public.km_character; r record; total bigint;
begin
  perform km_private.rate_check(uid, 'rank_level');
  select * into ch from public.km_character where id = p_character and user_id = uid;
  if not found then raise exception 'KM_FORBIDDEN: karakter yok ya da size ait değil' using errcode = '42501'; end if;
  if not km_private.rank_eligible(ch.id) then
    return jsonb_build_object('rank', null, 'reason', 'KM_RANK_EXCLUDED', 'level', ch.level, 'peri_level', ch.peri_level);
  end if;
  select count(*) into total from km_private.rank_live();
  select * into r from km_private.rank_live() l where l.character_id = ch.id;
  if not found then
    -- Hesabın başka karakteri hesabı temsil ediyor.
    return jsonb_build_object('rank', null, 'reason', 'KM_RANK_OTHER_CHARACTER', 'level', ch.level, 'total', total);
  end if;
  return jsonb_build_object('rank', r.rnk, 'total', total, 'level', r.level, 'peri_level', r.peri_level, 'xp', r.cur_xp,
                            'reached_at', r.reached_at);
end $$;
revoke all on all functions in schema km_private from public, anon, authenticated;
commit;
