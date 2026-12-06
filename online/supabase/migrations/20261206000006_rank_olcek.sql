-- Migration 0006 (N14 ölçek): seviye sıralaması dizinle okunur.
-- Ölçüm (yerel PG, 0005): 50k karakterde ilk 100 = 377 ms, kendi sıra = 590 ms (tam tarama + satır başı alt sorgu).
-- Çözüm:
--  * rank_key: (seviye·101 + Peri)·2^24 + mevcut XP. Tek sayı; ulaşma zamanı ve id ikincil sıradır.
--  * rank_best: hesabın sıralanan tek karakteri (tetikleyiciyle güncel).
--  * Kısmi dizin (rank_key desc, level_reached_at, id) where rank_best.
--  * Aktarılmış kayıt, makbuz eklenince rank_excluded olur; satır başı makbuz sorgusu kalkar.
-- Sıralama kuralı ve RPC imzaları değişmez.
begin;

alter table public.km_character
  add column rank_key bigint generated always as
    (((level * 101 + peri_level)::bigint << 24) + case when peri_level > 0 then peri_xp else xp end) stored,
  add column rank_best boolean not null default false;

create index km_character_rank on public.km_character(rank_key desc, level_reached_at, id) where rank_best;

-- Hesabın en iyi (dışlanmamış) karakteri; yoksa hiçbiri.
create or replace function km_private.rank_refresh_user(p_user uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare best uuid;
begin
  select id into best from public.km_character
   where user_id = p_user and not rank_excluded
   order by rank_key desc, level_reached_at, id limit 1;
  update public.km_character set rank_best = (id = best) and best is not null
   where user_id = p_user and rank_best is distinct from ((id = best) and best is not null);
end $$;

create or replace function km_private.trg_rank_best() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform km_private.rank_refresh_user(new.user_id);
  return null;
end $$;
-- UPDATE OF listesinde rank_best yok: kendi güncellemesi tetikleyiciyi yeniden çalıştırmaz.
create trigger km_character_rank_best after insert or update of level, xp, peri_level, peri_xp, rank_excluded
  on public.km_character for each row execute function km_private.trg_rank_best();

-- Aktarılan karakter rekabet sıralamasından çıkar (yerel, doğrulanmamış seviye).
create or replace function km_private.trg_import_exclude() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if new.op = 'import_commit' and new.character_id is not null then
    update public.km_character set rank_excluded = true where id = new.character_id and not rank_excluded;
  end if;
  return null;
end $$;
create trigger km_receipt_import_exclude after insert on public.km_receipt
  for each row execute function km_private.trg_import_exclude();

-- Geri doldurma.
update public.km_character c set rank_excluded = true
 where not c.rank_excluded and exists (select 1 from public.km_receipt r where r.character_id = c.id and r.op = 'import_commit');
do $$ declare u uuid; begin for u in select distinct user_id from public.km_character loop perform km_private.rank_refresh_user(u); end loop; end $$;

create or replace function km_private.rank_eligible(p_char uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select not c.rank_excluded from public.km_character c where c.id = p_char
$$;

create or replace function km_private.rank_live()
returns table(rnk bigint, character_id uuid, user_id uuid, name text, class text, level integer, peri_level integer,
              cur_xp bigint, reached_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select row_number() over (order by rank_key desc, level_reached_at, id), id, user_id, name, class, level, peri_level,
         case when peri_level > 0 then peri_xp else xp end, level_reached_at
    from public.km_character where rank_best
$$;

create or replace function public.km_rank_level(p_limit integer default 100)
returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); res jsonb;
begin
  perform km_private.rate_check(uid, 'rank_level');
  select coalesce(jsonb_agg(jsonb_build_object('rank', rn, 'name', name, 'class', class, 'level', level,
           'peri_level', peri_level, 'xp', cur_xp, 'reached_at', level_reached_at) order by rn), '[]'::jsonb)
    into res
    from (select row_number() over (order by rank_key desc, level_reached_at, id) rn, name, class, level, peri_level,
                 case when peri_level > 0 then peri_xp else xp end cur_xp, level_reached_at
            from (select * from public.km_character where rank_best
                   order by rank_key desc, level_reached_at, id
                   limit least(greatest(coalesce(p_limit, 100), 1), 100)) t) x;
  return jsonb_build_object('board', 'level', 'order', 'level,peri,xp,reached_at', 'rows', res, 'at', km_private.now());
end $$;

create or replace function public.km_rank_level_me(p_character uuid)
returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); ch public.km_character; ahead bigint; total bigint;
begin
  perform km_private.rate_check(uid, 'rank_level');
  select * into ch from public.km_character where id = p_character and user_id = uid;
  if not found then raise exception 'KM_FORBIDDEN: karakter yok ya da size ait değil' using errcode = '42501'; end if;
  if ch.rank_excluded then
    return jsonb_build_object('rank', null, 'reason', 'KM_RANK_EXCLUDED', 'level', ch.level, 'peri_level', ch.peri_level);
  end if;
  select count(*) into total from public.km_character where rank_best;
  if not ch.rank_best then
    return jsonb_build_object('rank', null, 'reason', 'KM_RANK_OTHER_CHARACTER', 'level', ch.level, 'total', total);
  end if;
  select count(*) into ahead from public.km_character c
   where c.rank_best and (c.rank_key > ch.rank_key
      or (c.rank_key = ch.rank_key and (c.level_reached_at, c.id) < (ch.level_reached_at, ch.id)));
  return jsonb_build_object('rank', ahead + 1, 'total', total, 'level', ch.level, 'peri_level', ch.peri_level,
    'xp', case when ch.peri_level > 0 then ch.peri_xp else ch.xp end, 'reached_at', ch.level_reached_at);
end $$;

revoke all on all functions in schema km_private from public, anon, authenticated;
revoke all on function public.km_rank_level(integer), public.km_rank_level_me(uuid) from public, anon;
grant execute on function public.km_rank_level(integer), public.km_rank_level_me(uuid) to authenticated;

commit;
