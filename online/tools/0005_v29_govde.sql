-- Migration 0005 (V29): günlük XP tavanı kaldırılır, XP Zindanı öldürme başı yeniden dengelenir, seviye sıralaması
-- (savaş gücünden ayrı) ve açılış/haftalık sezon ödülleri eklenir. Ödül kodları TASLAKTIR: ekonomi simülasyonu
-- yapılmadan miktar kesinleşmez. Bu dosya tools/gen_0005_v29.py ile üretilir; elle düzenlemeyin.
begin;

-- ---------------------------------------------------------------- yapılandırma
update km_private.config set value = value || '{"rule":"none","status":"V29_TAVANSIZ"}'::jsonb where key = 'level_cap';
update km_private.config set value = value || '{"kref":[63,76,69,49],"status":"V29","note":"K_z = ölçülen tipik zafer öldürmesi (Normal/Zor/Kâbus/Cehennem)"}'::jsonb
 where key = 'xpdungeon';
insert into km_private.config(key, value) values
  ('level_need', jsonb_build_object('source', 'qa/V29-XP-Siralama/v29_egri.json', 'need', '@@LEVEL_NEED@@'::jsonb)),
  ('rank', '{"top_n":100,"per_account":1,"reward_status":"TASLAK_EKONOMI_SIMULASYONU_YOK",
    "opening":[{"from":1,"to":1,"items":["title.rank_open_1","mount.rank_open_1","wing.rank_open_1","pet.rank_open_1","chest.rank_open_gold"]},
               {"from":2,"to":2,"items":["title.rank_open_2","mount.rank_open_2","wing.rank_open_2","pet.rank_open_2","chest.rank_open_silver"]},
               {"from":3,"to":3,"items":["title.rank_open_3","mount.rank_open_3","wing.rank_open_3","pet.rank_open_3","chest.rank_open_bronze"]},
               {"from":4,"to":10,"items":["chest.rank_open_silver"]},
               {"from":11,"to":100,"items":["chest.rank_open_bronze"]}],
    "weekly":[{"from":1,"to":1,"items":["title.rank_week_1","chest.rank_week_gold"]},
              {"from":2,"to":2,"items":["title.rank_week_2","chest.rank_week_silver"]},
              {"from":3,"to":3,"items":["title.rank_week_3","chest.rank_week_silver"]},
              {"from":4,"to":10,"items":["chest.rank_week_bronze"]},
              {"from":11,"to":100,"items":["chest.rank_week_small"]}]}'::jsonb);

-- ---------------------------------------------------------------- XP kuralları
-- Günlük seviye sınırı yok: tavan yalnız 500 (Peri ayrı, 100).
create or replace function km_private.level_cap(p_born integer, p_today integer) returns integer
language sql stable security definer set search_path = '' as $$
  select (km_private.cfg('level_cap')->>'max')::int
$$;

-- V29 eğrisi (ilk 200 akıcı, sonrası giderek ağır). Tablo yoksa V26 değeri.
create or replace function km_private.level_need(p_level integer) returns bigint
language sql stable security definer set search_path = '' as $$
  select coalesce((km_private.cfg('level_need')->'need'->>p_level)::bigint, 95::bigint * p_level)
$$;

-- XP Zindanı öldürme başı: floor(Lt·95·8·round(zXP·100) / (1000·K_z)). Tam sayı aritmetiği (istemciyle birebir).
create or replace function km_private.xpd_per_kill(p_rules jsonb, p_level integer, p_diff integer) returns bigint
language sql stable security definer set search_path = '' as $$
  select greatest(1, floor(km_private.tier_level(p_rules, p_level)::bigint * 95 * 8
           * round(coalesce((p_rules->>'xp_mul')::numeric, 1) * 100)
           / (1000 * ((km_private.cfg('xpdungeon')->'kref'->>(p_diff - 1))::bigint))))::bigint
$$;

-- @@KM_RUN_FINISH@@

-- Defter saati sunucu saatiyle aynı olsun (haftalık pencere bu sütuna bakar).
alter table public.km_ledger alter column created_at set default km_private.now();

-- ---------------------------------------------------------------- ilerleme geçmişi + seviyeye ulaşma zamanı
alter table public.km_character
  add column level_reached_at timestamptz not null default now(),
  add column rank_excluded boolean not null default false;

create table km_private.progress_log (
  id bigserial primary key,
  character_id uuid not null references public.km_character(id) on delete cascade,
  level integer not null, xp bigint not null, peri_level integer not null, peri_xp bigint not null,
  reached_at timestamptz not null,
  at timestamptz not null
);
create index progress_log_char_at on km_private.progress_log(character_id, at desc, id desc);

create or replace function km_private.trg_progress() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if tg_op = 'INSERT' then
    new.level_reached_at := km_private.now();
  elsif new.level > old.level or new.peri_level > old.peri_level then
    new.level_reached_at := km_private.now();
  else
    new.level_reached_at := old.level_reached_at;   -- dışarıdan değiştirilemez
  end if;
  return new;
end $$;
create trigger km_character_progress before insert or update on public.km_character
  for each row execute function km_private.trg_progress();

create or replace function km_private.trg_progress_log() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if tg_op = 'INSERT' or (new.level, new.xp, new.peri_level, new.peri_xp) is distinct from (old.level, old.xp, old.peri_level, old.peri_xp) then
    insert into km_private.progress_log(character_id, level, xp, peri_level, peri_xp, reached_at, at)
      values (new.id, new.level, new.xp, new.peri_level, new.peri_xp, new.level_reached_at, km_private.now());
  end if;
  return null;
end $$;
create trigger km_character_progress_log after insert or update on public.km_character
  for each row execute function km_private.trg_progress_log();

-- Mevcut karakterlerin başlangıç satırı.
insert into km_private.progress_log(character_id, level, xp, peri_level, peri_xp, reached_at, at)
  select id, level, xp, peri_level, peri_xp, level_reached_at, km_private.now() from public.km_character;

-- Sıralamaya giremeyen karakter: aktarılmış (yerel, doğrulanmamış) kayıt ya da yönetici dışlaması.
create or replace function km_private.rank_eligible(p_char uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select not c.rank_excluded
     and not exists (select 1 from public.km_receipt r where r.character_id = c.id and r.op = 'import_commit')
  from public.km_character c where c.id = p_char
$$;

-- Canlı seviye sıralaması: seviye ↓, Peri ↓, mevcut XP ↓, seviyeye ulaşma zamanı ↑, id. Hesap başına en iyi karakter.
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

-- ---------------------------------------------------------------- sezonlar (açılış yarışı / haftalık)
create table public.km_rank_season (
  id text primary key check (id ~ '^[a-z0-9_.-]{3,40}$'),
  kind text not null check (kind in ('opening','weekly')),
  starts_at timestamptz not null,
  ends_at timestamptz not null check (ends_at > starts_at),
  top_n integer not null default 100 check (top_n between 1 and 100),
  status text not null default 'open' check (status in ('open','closed')),
  closed_at timestamptz
);
create table public.km_rank_snapshot (
  season_id text not null references public.km_rank_season(id) on delete cascade,
  rnk integer not null,
  character_id uuid not null references public.km_character(id) on delete cascade,
  name text not null,
  level integer not null, peri_level integer not null, cur_xp bigint not null,
  score bigint not null,               -- açılış: 0 (seviye sırası); haftalık: penceredeki XP
  reached_at timestamptz not null,
  primary key (season_id, rnk),
  unique (season_id, character_id)
);
create table public.km_rank_claim (
  season_id text not null references public.km_rank_season(id) on delete cascade,
  character_id uuid not null references public.km_character(id) on delete cascade,
  receipt_id uuid not null references public.km_receipt(id),
  rnk integer not null,
  items jsonb not null,
  claimed_at timestamptz not null default now(),
  primary key (season_id, character_id)
);

alter table public.km_rank_season enable row level security;
alter table public.km_rank_snapshot enable row level security;
alter table public.km_rank_claim enable row level security;
revoke all on public.km_rank_season, public.km_rank_snapshot, public.km_rank_claim from public, anon, authenticated;
grant select on public.km_rank_season, public.km_rank_claim to authenticated;
create policy all_read on public.km_rank_season for select to authenticated using (true);
create policy own_read on public.km_rank_claim for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));

-- Yönetici (yalnız sahibi/servis): sezon aç.
create or replace function km_private.rank_season_open(p_id text, p_kind text, p_starts timestamptz, p_ends timestamptz, p_top integer default 100)
returns void language sql security definer set search_path = '' as $$
  insert into public.km_rank_season(id, kind, starts_at, ends_at, top_n) values (p_id, p_kind, p_starts, p_ends, p_top)
$$;

-- Yönetici: sezonu kapat ve dondur. Bitişten önce reddedilir; ikinci çağrı hiçbir şey değiştirmez.
-- Açılış: bitiş anındaki seviye durumu (progress_log), haftalık: pencerede kazanılan (kırpılmamış) XP.
create or replace function km_private.rank_close(p_season text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare s public.km_rank_season; n integer;
begin
  select * into s from public.km_rank_season where id = p_season for update;
  if not found then raise exception 'KM_INPUT: sezon yok' using errcode = '22023'; end if;
  if s.status = 'closed' then
    select count(*) into n from public.km_rank_snapshot where season_id = s.id;
    return jsonb_build_object('season', s.id, 'already_closed', true, 'ranked', n);
  end if;
  if km_private.now() < s.ends_at then raise exception 'KM_RANK: sezon henüz bitmedi' using errcode = 'P0001'; end if;
  if s.kind = 'opening' then
    insert into public.km_rank_snapshot(season_id, rnk, character_id, name, level, peri_level, cur_xp, score, reached_at)
    with st as (
      select distinct on (l.character_id) l.character_id, l.level, l.peri_level,
             case when l.peri_level > 0 then l.peri_xp else l.xp end cur_xp, l.reached_at
        from km_private.progress_log l
       where l.at < s.ends_at
       order by l.character_id, l.at desc, l.id desc),
    best as (
      select distinct on (c.user_id) st.*, c.name
        from st join public.km_character c on c.id = st.character_id
       where km_private.rank_eligible(c.id)
       order by c.user_id, st.level desc, st.peri_level desc, st.cur_xp desc, st.reached_at, st.character_id),
    ord as (
      select row_number() over (order by level desc, peri_level desc, cur_xp desc, reached_at, character_id) r, * from best)
    select s.id, r, character_id, name, level, peri_level, cur_xp, 0, reached_at from ord where r <= s.top_n;
  else
    insert into public.km_rank_snapshot(season_id, rnk, character_id, name, level, peri_level, cur_xp, score, reached_at)
    with w as (
      select g.character_id,
             sum(case when g.kind = 'xp' then g.delta else 0 end)
             - sum(case when g.kind = 'xp_clipped' and coalesce(g.note, '') not like 'peri%' then g.delta else 0 end) score,
             max(g.created_at) last_at
        from public.km_ledger g
       where g.kind in ('xp','xp_clipped') and g.created_at >= s.starts_at and g.created_at < s.ends_at
       group by g.character_id),
    best as (
      select distinct on (c.user_id) w.character_id, w.score, w.last_at, c.name, c.level, c.peri_level,
             case when c.peri_level > 0 then c.peri_xp else c.xp end cur_xp
        from w join public.km_character c on c.id = w.character_id
       where w.score > 0 and km_private.rank_eligible(c.id)
       order by c.user_id, w.score desc, w.last_at, w.character_id),
    ord as (select row_number() over (order by score desc, last_at, character_id) r, * from best)
    select s.id, r, character_id, name, level, peri_level, cur_xp, score, last_at from ord where r <= s.top_n;
  end if;
  get diagnostics n = row_count;
  update public.km_rank_season set status = 'closed', closed_at = km_private.now() where id = s.id;
  return jsonb_build_object('season', s.id, 'already_closed', false, 'ranked', n);
end $$;

create or replace function km_private.rank_items(p_kind text, p_rank integer) returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce((select t->'items' from jsonb_array_elements(km_private.cfg('rank')->p_kind) t
                    where p_rank between (t->>'from')::int and (t->>'to')::int limit 1), '[]'::jsonb)
$$;

-- ---------------------------------------------------------------- istemci RPC
-- İlk 100 (en çok 100) — kullanıcı kimliği dönmez.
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

-- Oyuncunun kendi sırası (ilk 100 dışında olsa da).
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

-- Sezon ödülü: sezon kapalı, karakter dondurulmuş listede, hesap başına/sezon başına yalnız bir kez.
create or replace function public.km_rank_claim_reward(p_season text, p_character uuid, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid();
  h text := md5(concat_ws('|', p_season, p_character));
  prev jsonb; ch public.km_character; s public.km_rank_season; sn public.km_rank_snapshot;
  rid uuid := gen_random_uuid(); items jsonb; it text; locs jsonb := '[]'::jsonb; res jsonb;
begin
  perform km_private.rate_check(uid, 'rank_claim');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'rank_claim', h);
  if prev is not null then return prev; end if;
  select * into s from public.km_rank_season where id = p_season;
  if not found then raise exception 'KM_INPUT: sezon yok' using errcode = '22023'; end if;
  if s.status <> 'closed' then return jsonb_build_object('ok', false, 'error', 'KM_RANK_OPEN'); end if;
  select * into sn from public.km_rank_snapshot where season_id = s.id and character_id = ch.id;
  if not found then return jsonb_build_object('ok', false, 'error', 'KM_RANK_NOT_ELIGIBLE'); end if;
  if exists (select 1 from public.km_rank_claim where season_id = s.id and character_id = ch.id) then
    return jsonb_build_object('ok', false, 'error', 'KM_ALREADY_CLAIMED');
  end if;
  items := km_private.rank_items(s.kind, sn.rnk);
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, once_key, result)
    values (rid, uid, ch.id, 'rank_claim', p_idem, h, 'rank:' || s.id, '{}'::jsonb);
  insert into public.km_rank_claim(season_id, character_id, receipt_id, rnk, items) values (s.id, ch.id, rid, sn.rnk, items);
  for it in select jsonb_array_elements_text(items) loop
    locs := locs || to_jsonb(km_private.grant_item(ch.id, it, rid));
  end loop;
  res := jsonb_build_object('ok', true, 'season', s.id, 'kind', s.kind, 'rank', sn.rnk, 'items', items, 'locations', locs,
                            'reward_status', km_private.cfg('rank')->>'reward_status', 'receipt', rid);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

revoke all on all tables in schema km_private from public, anon, authenticated;
revoke all on all functions in schema km_private from public, anon, authenticated;
revoke all on function public.km_rank_level(integer), public.km_rank_level_me(uuid),
  public.km_rank_claim_reward(text, uuid, text) from public, anon;
grant execute on function public.km_rank_level(integer), public.km_rank_level_me(uuid),
  public.km_rank_claim_reward(text, uuid, text) to authenticated;

commit;
