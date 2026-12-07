-- C07 SUNUCU ADAYI (İZOLE): lonca + ortak depo + kasa + bağış + görev + mağaza + lonca bossu.
-- Taban: online/ 0001–0008 + C06 adayı (qa/C06-Cevrimici-Hazirlik/server/c06_yoldas_ekonomi.sql; mağaza km_consumable /
-- km_comp_state kullanır). online/ klasörüne YAZILMAZ. Şartname: docs/LONCA_SISTEMI_VE_DEPO_2026-12-07.md (L01–L15; L16 C09).
-- Lonca doğası gereği çok oyunculudur: tek oyunculu istemcide sahte üye/sahte lonca YOK; tüm durum burada, yetkili RPC ile.
-- Güvenlik: RLS (yalnız kendi loncasının satırları), istemci tablo yazamaz, SECURITY DEFINER + search_path='', rol her
-- çağrıda veritabanından yeniden okunur (rol düşürülen eski oturum yetkisiz), idempotent makbuz, sabit kilit sırası
-- (karakter(ler) uuid sırasıyla → lonca → depo satırı). Değerler TASLAK/ADAY (sim/sim_c07.py).

insert into km_private.config(key, value) values
  ('guild', '{
    "create_level":50,"create_gold":5000,"name_re":"^[A-Za-zÇĞİÖŞÜçğıöşü0-9 ]{3,20}$",
    "members_base":20,"members_step":2,"depot_base":40,"depot_step":5,"level_max":10,"xp_per_level":1000,
    "perm":{"leader":["staff","finance","depot","war","owner"],"deputy":["staff","finance","depot","war"],"officer":["depot","war"],"member":[]},
    "rank":{"leader":4,"deputy":3,"officer":2,"member":1},
    "withdraw":{"new_member_wait_s":86400,"daily_per_member":3},
    "donate":{"daily":1,"tiers":[{"u":2,"xp":10,"cp":10},{"u":10,"xp":40,"cp":40},{"u":30,"xp":100,"cp":100}]},
    "task":{"boss":{"target":10,"xp":200,"bp":1},"dungeon":{"target":20,"xp":200,"bp":1},"donate":{"target":5,"xp":100,"bp":1},
            "member_cp":5,"member_daily_cap":10},
    "boss":{"summon_bp":3,"summon_u_per_member":30,"summon_min_members":5,"hp_per_member_tier":200000,"duration_s":1800,"hit_window_s":30,"min_share":0.01,
            "reward":{"gold_u":20,"cp":50,"cp_per_tier":10},"depot_loot":["mat.upgrade_stone","mat.upgrade_stone","mat.wing_essence"],"weekly":2},
    "shop":{"p15":{"cp":30,"day":1,"week":5},"cry":{"cp":20,"day":2,"week":10},"ess":{"cp":15,"qty":5,"day":2,"week":10},
            "stone":{"cp":40,"code":"mat.upgrade_stone","day":1,"week":3}},
    "unit":{"base":50,"per":5},
    "status":"TASLAK C07"}');

create table public.km_guild (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  emblem smallint not null default 0 check (emblem between 0 and 31),
  descr text not null default '' check (length(descr) <= 120),
  open boolean not null default false,              -- açık: şartı tutan başvuru otomatik kabul
  min_level integer not null default 1 check (min_level between 1 and 500),
  level smallint not null default 1 check (level between 1 and 10),
  xp bigint not null default 0 check (xp >= 0),
  treasury bigint not null default 0 check (treasury >= 0),
  boss_points integer not null default 0 check (boss_points >= 0),
  status text not null default 'active' check (status in ('active','dissolved')),
  created_at timestamptz not null default now()
);
create unique index km_guild_name_active on public.km_guild(lower(name)) where status = 'active';

create table public.km_guild_member (
  character_id uuid primary key references public.km_character(id) on delete cascade,   -- bir karakter tek lonca
  guild_id uuid not null references public.km_guild(id) on delete cascade,
  role text not null check (role in ('leader','deputy','officer','member')),
  joined_at timestamptz not null
);
create index km_guild_member_guild on public.km_guild_member(guild_id);
create unique index km_guild_one_leader on public.km_guild_member(guild_id) where role = 'leader';

create table public.km_guild_application (
  id uuid primary key default gen_random_uuid(),
  guild_id uuid not null references public.km_guild(id) on delete cascade,
  character_id uuid not null references public.km_character(id) on delete cascade,
  status text not null check (status in ('pending','accepted','rejected','cancelled')),
  decided_by uuid references public.km_character(id),
  created_at timestamptz not null default now()
);
create unique index km_guild_app_pending on public.km_guild_application(guild_id, character_id) where status = 'pending';

-- Kişisel Lonca Katkı Puanı: karaktere aittir (loncadan ayrılınca kaybolmaz, devredilemez, altına çevrilemez).
create table public.km_guild_contrib (
  character_id uuid primary key references public.km_character(id) on delete cascade,
  points bigint not null default 0 check (points >= 0),
  total bigint not null default 0 check (total >= 0)
);

-- Ortak depo: kişisel çantadan ayrı envanter; eşya kimliği (km_item.id), kod ve öznitelikler korunur.
create table public.km_guild_depot (
  id uuid primary key,
  guild_id uuid not null references public.km_guild(id) on delete restrict,
  code text not null check (code ~ '^[a-z0-9_.-]{1,64}$'),
  attrs jsonb not null default '{}'::jsonb,
  deposited_by uuid references public.km_character(id) on delete set null,
  created_at timestamptz not null default now()
);
create index km_guild_depot_guild on public.km_guild_depot(guild_id);

create table public.km_guild_withdraw (
  id uuid primary key default gen_random_uuid(),
  guild_id uuid not null references public.km_guild(id) on delete cascade,
  depot_id uuid not null,
  requester uuid not null references public.km_character(id) on delete cascade,
  status text not null check (status in ('pending','approved','rejected','cancelled')),
  decided_by uuid references public.km_character(id),
  created_at timestamptz not null default now()
);
create unique index km_guild_withdraw_one on public.km_guild_withdraw(depot_id) where status = 'pending';

-- Denetim kaydı (L10): kim, ne, önce/sonra, sunucu saati, makbuz.
create table public.km_guild_ledger (
  id bigserial primary key,
  guild_id uuid not null references public.km_guild(id) on delete cascade,
  actor uuid references public.km_character(id) on delete set null,
  kind text not null check (kind in ('create','join','leave','kick','role','transfer','dissolve','deposit','withdraw_req','withdraw',
    'withdraw_reject','withdraw_cancel','donate','task','level','boss_summon','boss_kill','boss_loot','boss_reward','shop')),
  item_id uuid, code text, delta bigint, before bigint, after bigint, target uuid,
  receipt_id uuid references public.km_receipt(id) on delete set null,
  note text,
  at timestamptz not null
);
create index km_guild_ledger_guild on public.km_guild_ledger(guild_id, id);

-- Günlük lonca görev sayacı (lonca geneli) ve üye katkı sayacı.
create table public.km_guild_task (
  guild_id uuid not null references public.km_guild(id) on delete cascade,
  day integer not null, task text not null check (task in ('boss','dungeon','donate')),
  progress integer not null default 0, done boolean not null default false,
  primary key (guild_id, day, task)
);

create table public.km_guild_boss (
  id uuid primary key default gen_random_uuid(),
  guild_id uuid not null references public.km_guild(id) on delete cascade,
  summoned_by uuid references public.km_character(id) on delete set null,
  hp bigint not null check (hp > 0), hp_left bigint not null check (hp_left >= 0),
  started_at timestamptz not null, ends_at timestamptz not null, week integer not null,
  status text not null check (status in ('active','won','expired')),
  killed_at timestamptz,
  tier smallint not null default 1 check (tier between 1 and 10),
  members integer not null default 5 check (members > 0)
);
create unique index km_guild_boss_one_active on public.km_guild_boss(guild_id) where status = 'active';

create table public.km_guild_boss_hit (
  boss_id uuid not null references public.km_guild_boss(id) on delete cascade,
  character_id uuid not null references public.km_character(id) on delete cascade,
  damage bigint not null default 0 check (damage >= 0),
  last_hit_at timestamptz not null,
  claimed boolean not null default false,
  primary key (boss_id, character_id)
);

-- ---------------------------------------------------------------- RLS / yetkiler
alter table public.km_guild enable row level security;
alter table public.km_guild_member enable row level security;
alter table public.km_guild_application enable row level security;
alter table public.km_guild_contrib enable row level security;
alter table public.km_guild_depot enable row level security;
alter table public.km_guild_withdraw enable row level security;
alter table public.km_guild_ledger enable row level security;
alter table public.km_guild_task enable row level security;
alter table public.km_guild_boss enable row level security;
alter table public.km_guild_boss_hit enable row level security;
revoke all on public.km_guild, public.km_guild_member, public.km_guild_application, public.km_guild_contrib, public.km_guild_depot,
  public.km_guild_withdraw, public.km_guild_ledger, public.km_guild_task, public.km_guild_boss, public.km_guild_boss_hit from anon, authenticated;
revoke all on sequence public.km_guild_ledger_id_seq from anon, authenticated;
-- Liste (L02): herkese açık sütunlar; kasa/XP/boss puanı yalnız üyelere km_guild_info ile (sütun yetkisi).
grant select (id, name, emblem, descr, open, min_level, level, status, created_at) on public.km_guild to authenticated;
grant select on public.km_guild_member, public.km_guild_application, public.km_guild_contrib, public.km_guild_depot,
  public.km_guild_withdraw, public.km_guild_ledger, public.km_guild_task, public.km_guild_boss, public.km_guild_boss_hit to authenticated;

-- Üyelik yardımcıları (RLS için): kullanıcının karakterlerinin loncaları.
-- RLS alt sorgusu için (km_guild_member kendi politikasında özyinelemesin diye definer). Yalnız çağıranın kendi loncalarını döndürür.
create or replace function public.km_guild_mine() returns setof uuid
language sql stable security definer set search_path = '' as $$
  select m.guild_id from public.km_guild_member m join public.km_character c on c.id = m.character_id where c.user_id = (select auth.uid())
$$;
-- Lonca listesi ve arama (L02): etkin loncaların herkese açık alanları okunabilir; kasa/puan yalnız üyelere RPC ile.
create policy list_read on public.km_guild for select to authenticated using (status = 'active');
create policy member_read on public.km_guild_member for select to authenticated using (guild_id in (select public.km_guild_mine()));
create policy app_read on public.km_guild_application for select to authenticated using (
  guild_id in (select public.km_guild_mine()) or exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_guild_contrib for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy member_read on public.km_guild_depot for select to authenticated using (guild_id in (select public.km_guild_mine()));
create policy member_read on public.km_guild_withdraw for select to authenticated using (guild_id in (select public.km_guild_mine()));
create policy member_read on public.km_guild_ledger for select to authenticated using (guild_id in (select public.km_guild_mine()));
create policy member_read on public.km_guild_task for select to authenticated using (guild_id in (select public.km_guild_mine()));
create policy member_read on public.km_guild_boss for select to authenticated using (guild_id in (select public.km_guild_mine()));
create policy member_read on public.km_guild_boss_hit for select to authenticated using (
  boss_id in (select b.id from public.km_guild_boss b where b.guild_id in (select public.km_guild_mine())));

-- ---------------------------------------------------------------- özel yardımcılar
create or replace function km_private.g_cfg() returns jsonb language sql stable security definer set search_path = '' as $$ select km_private.cfg('guild') $$;
create or replace function km_private.g_unit(p_level integer) returns bigint
language sql stable security definer set search_path = '' as $$
  select ((c->'unit'->>'base')::int + greatest(1, least(500, p_level)) / (c->'unit'->>'per')::int)::bigint from (select km_private.g_cfg() c) x $$;
create or replace function km_private.g_cap(p_level integer, p_kind text) returns integer
language sql stable security definer set search_path = '' as $$
  select (c->>(p_kind || '_base'))::int + (c->>(p_kind || '_step'))::int * (p_level - 1) from (select km_private.g_cfg() c) x $$;
create or replace function km_private.g_can(p_role text, p_perm text) returns boolean
language sql stable security definer set search_path = '' as $$ select coalesce((km_private.g_cfg()->'perm'->p_role) ? p_perm, false) $$;

create or replace function km_private.g_log(p_guild uuid, p_actor uuid, p_kind text, p_item uuid, p_code text, p_delta bigint,
  p_before bigint, p_after bigint, p_target uuid, p_receipt uuid, p_note text) returns void
language sql security definer set search_path = '' as $$
  insert into public.km_guild_ledger(guild_id, actor, kind, item_id, code, delta, before, after, target, receipt_id, note, at)
  values (p_guild, p_actor, p_kind, p_item, p_code, p_delta, p_before, p_after, p_target, p_receipt, p_note, km_private.now())
$$;

create or replace function km_private.g_receipt(p_uid uuid, p_char uuid, p_op text, p_idem text, p_hash text) returns uuid
language plpgsql security definer set search_path = '' as $$
declare rid uuid := gen_random_uuid();
begin
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result) values (rid, p_uid, p_char, p_op, p_idem, p_hash, '{}'::jsonb);
  return rid;
end $$;
create or replace function km_private.g_finish(p_rid uuid, p_res jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare r jsonb := p_res || jsonb_build_object('ok', true, 'receipt', p_rid);
begin update public.km_receipt set result = r where id = p_rid; return r; end $$;

-- Üyelik satırı (kilitli) — yoksa hata. Rol her çağrıda buradan okunur.
create or replace function km_private.g_member(p_char uuid) returns public.km_guild_member
language plpgsql security definer set search_path = '' as $$
declare m public.km_guild_member;
begin
  select * into m from public.km_guild_member where character_id = p_char for update;
  if not found then raise exception 'KM_GUILD: loncada değilsin' using errcode = 'P0403'; end if;
  return m;
end $$;
create or replace function km_private.g_lock(p_guild uuid) returns public.km_guild
language plpgsql security definer set search_path = '' as $$
declare g public.km_guild;
begin
  select * into g from public.km_guild where id = p_guild and status = 'active' for update;
  if not found then raise exception 'KM_GUILD: lonca yok' using errcode = 'P0404'; end if;
  return g;
end $$;
create or replace function km_private.g_require(p_m public.km_guild_member, p_perm text) returns void
language plpgsql stable security definer set search_path = '' as $$
begin
  if not km_private.g_can(p_m.role, p_perm) then raise exception 'KM_ROLE: yetkin yok (%)', p_perm using errcode = '42501'; end if;
end $$;

-- Lonca XP'si: seviye otomatik (tavan 10). Kapasiteler seviyeden türetilir.
create or replace function km_private.g_add_xp(p_guild uuid, p_xp bigint, p_actor uuid, p_receipt uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare g public.km_guild; c jsonb := km_private.g_cfg(); lv int;
begin
  select * into g from public.km_guild where id = p_guild for update;
  g.xp := g.xp + p_xp; lv := g.level;
  while lv < (c->>'level_max')::int and g.xp >= (c->>'xp_per_level')::bigint * lv loop g.xp := g.xp - (c->>'xp_per_level')::bigint * lv; lv := lv + 1; end loop;
  if lv >= (c->>'level_max')::int then g.xp := least(g.xp, (c->>'xp_per_level')::bigint * lv); end if;
  update public.km_guild set xp = g.xp, level = lv where id = p_guild;
  if lv > g.level then perform km_private.g_log(p_guild, p_actor, 'level', null, null, lv - g.level, g.level, lv, null, p_receipt, null); end if;
end $$;

create or replace function km_private.g_add_cp(p_char uuid, p_cp bigint) returns bigint
language plpgsql security definer set search_path = '' as $$
declare v bigint;
begin
  insert into public.km_guild_contrib(character_id) values (p_char) on conflict do nothing;
  update public.km_guild_contrib set points = points + p_cp, total = total + greatest(p_cp, 0) where character_id = p_char returning points into v;
  return v;   -- check (points >= 0): yetersiz puan tüm işlemi geri alır
end $$;

-- Görev ilerlemesi (L12): yalnız sunucu olaylarından. Üye günlük katkı sınırı; lonca hedefi tamamlanınca XP + boss puanı bir kez.
create or replace function km_private.g_task(p_char uuid, p_task text, p_receipt uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare m public.km_guild_member; c jsonb := km_private.g_cfg(); t jsonb := km_private.g_cfg()->'task'->p_task; d int := km_private.day(km_private.now());
  pr int; dn boolean; n_used int;
begin
  select * into m from public.km_guild_member where character_id = p_char;
  if not found or t is null then return; end if;
  insert into public.km_guild_task(guild_id, day, task) values (m.guild_id, d, p_task) on conflict do nothing;
  update public.km_guild_task set progress = progress + 1 where guild_id = m.guild_id and day = d and task = p_task returning progress, done into pr, dn;
  insert into public.km_daily_usage(character_id, day, content_code, used) values (p_char, d, 'guild:task', 0) on conflict do nothing;
  select u.used into n_used from public.km_daily_usage u where u.character_id = p_char and u.day = d and u.content_code = 'guild:task' for update;
  if n_used < (c->'task'->>'member_daily_cap')::int then
    update public.km_daily_usage set used = used + 1 where character_id = p_char and day = d and content_code = 'guild:task';
    perform km_private.g_add_cp(p_char, (c->'task'->>'member_cp')::int);
  end if;
  if not dn and pr >= (t->>'target')::int then
    update public.km_guild_task set done = true where guild_id = m.guild_id and day = d and task = p_task;
    update public.km_guild set boss_points = boss_points + (t->>'bp')::int where id = m.guild_id;
    perform km_private.g_add_xp(m.guild_id, (t->>'xp')::int, p_char, p_receipt);
    perform km_private.g_log(m.guild_id, p_char, 'task', null, p_task, (t->>'xp')::int, null, null, null, p_receipt, 'hedef tamam');
  end if;
end $$;

create or replace function km_private.trg_guild_boss_task() returns trigger
language plpgsql security definer set search_path = '' as $$
begin perform km_private.g_task(new.character_id, 'boss', new.receipt_id); return new; end $$;
create trigger km_guild_task_boss after insert on public.km_loot_log for each row execute function km_private.trg_guild_boss_task();
create or replace function km_private.trg_guild_run_task() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if old.status = 'active' and new.status = 'victory' and new.finish_receipt is not null then
    perform km_private.g_task(new.character_id, 'dungeon', new.finish_receipt); end if;
  return new;
end $$;
create trigger km_guild_task_run after update of status on public.km_run for each row execute function km_private.trg_guild_run_task();

-- ---------------------------------------------------------------- L01–L03: kurma, üyelik, roller
create or replace function public.km_guild_create(p_character uuid, p_name text, p_emblem integer, p_descr text, p_open boolean, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_name, p_emblem, p_descr, p_open)); prev jsonb; ch public.km_character;
  c jsonb := km_private.g_cfg(); rid uuid; gid uuid;
begin
  perform km_private.rate_check(uid, 'guild_create'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_create', h); if prev is not null then return prev; end if;
  if ch.level < (c->>'create_level')::int then raise exception 'KM_LOCKED: lonca kurmak için Sv%', c->>'create_level' using errcode = 'P0403'; end if;
  if p_name is null or p_name !~ (c->>'name_re') or btrim(p_name) <> p_name then raise exception 'KM_INPUT: geçersiz lonca adı' using errcode = '22023'; end if;
  if exists (select 1 from public.km_guild_member where character_id = ch.id) then raise exception 'KM_CONFLICT: zaten bir loncadasın' using errcode = 'P0409'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_create', p_idem, h);
  perform km_private.add_gold(ch.id, -(c->>'create_gold')::bigint, rid, 'guild_create');
  begin
    insert into public.km_guild(name, emblem, descr, open) values (p_name, coalesce(p_emblem, 0), coalesce(p_descr, ''), coalesce(p_open, false)) returning id into gid;
  exception when unique_violation then raise exception 'KM_CONFLICT: bu lonca adı alınmış' using errcode = '23505'; end;
  insert into public.km_guild_member(character_id, guild_id, role, joined_at) values (ch.id, gid, 'leader', km_private.now());
  insert into public.km_guild_contrib(character_id) values (ch.id) on conflict do nothing;
  update public.km_guild_application set status = 'cancelled' where character_id = ch.id and status = 'pending';
  perform km_private.g_log(gid, ch.id, 'create', null, null, -(c->>'create_gold')::bigint, null, null, ch.id, rid, p_name);
  return km_private.g_finish(rid, jsonb_build_object('guild', gid, 'name', p_name, 'members_cap', km_private.g_cap(1, 'members'), 'depot_cap', km_private.g_cap(1, 'depot')));
end $$;

-- Kabul (ortak): son kapasite kontrolü lonca kilidi altında.
create or replace function km_private.g_admit(p_guild public.km_guild, p_char uuid, p_actor uuid, p_rid uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  if exists (select 1 from public.km_guild_member where character_id = p_char) then raise exception 'KM_CONFLICT: karakter başka bir loncada' using errcode = 'P0409'; end if;
  select count(*) into n from public.km_guild_member where guild_id = p_guild.id;
  if n >= km_private.g_cap(p_guild.level, 'members') then raise exception 'KM_FULL: lonca dolu' using errcode = 'P0409'; end if;
  insert into public.km_guild_member(character_id, guild_id, role, joined_at) values (p_char, p_guild.id, 'member', km_private.now());
  insert into public.km_guild_contrib(character_id) values (p_char) on conflict do nothing;
  update public.km_guild_application set status = case when guild_id = p_guild.id then 'accepted' else 'cancelled' end, decided_by = p_actor
   where character_id = p_char and status = 'pending';
  perform km_private.g_log(p_guild.id, p_actor, 'join', null, null, null, n, n + 1, p_char, p_rid, null);
end $$;

create or replace function public.km_guild_apply(p_character uuid, p_guild uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_guild)); prev jsonb; ch public.km_character; g public.km_guild; rid uuid; aid uuid;
begin
  perform km_private.rate_check(uid, 'guild_apply'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_apply', h); if prev is not null then return prev; end if;
  if exists (select 1 from public.km_guild_member where character_id = ch.id) then raise exception 'KM_CONFLICT: zaten bir loncadasın' using errcode = 'P0409'; end if;
  g := km_private.g_lock(p_guild);
  if ch.level < g.min_level then raise exception 'KM_LOCKED: lonca şartı Sv%', g.min_level using errcode = 'P0403'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_apply', p_idem, h);
  if g.open then perform km_private.g_admit(g, ch.id, ch.id, rid); return km_private.g_finish(rid, jsonb_build_object('joined', true, 'guild', g.id)); end if;
  begin insert into public.km_guild_application(guild_id, character_id, status) values (g.id, ch.id, 'pending') returning id into aid;
  exception when unique_violation then raise exception 'KM_ALREADY: bekleyen başvurun var' using errcode = 'P0409'; end;
  return km_private.g_finish(rid, jsonb_build_object('joined', false, 'application', aid));
end $$;

create or replace function public.km_guild_decide(p_character uuid, p_application uuid, p_accept boolean, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_application, p_accept)); prev jsonb; ch public.km_character; m public.km_guild_member;
  g public.km_guild; a public.km_guild_application; rid uuid; ap public.km_character;
begin
  perform km_private.rate_check(uid, 'guild_decide');
  select * into a from public.km_guild_application where id = p_application;
  if not found then raise exception 'KM_INPUT: başvuru yok' using errcode = '22023'; end if;
  -- sabit kilit sırası: iki karakter uuid sırasıyla, sonra lonca
  if a.character_id < p_character then perform 1 from public.km_character where id = a.character_id for update; end if;
  ch := km_private.lock_character(uid, p_character);
  if a.character_id > p_character then perform 1 from public.km_character where id = a.character_id for update; end if;
  prev := km_private.replay(uid, p_idem, 'guild_decide', h); if prev is not null then return prev; end if;
  m := km_private.g_member(ch.id); perform km_private.g_require(m, 'staff');
  g := km_private.g_lock(m.guild_id);
  select * into a from public.km_guild_application where id = p_application and guild_id = g.id and status = 'pending' for update;
  if not found then raise exception 'KM_INPUT: bekleyen başvuru yok' using errcode = '22023'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_decide', p_idem, h);
  if p_accept then
    select * into ap from public.km_character where id = a.character_id;
    if ap.level < g.min_level then raise exception 'KM_LOCKED: başvuran şartı tutmuyor' using errcode = 'P0403'; end if;
    perform km_private.g_admit(g, a.character_id, ch.id, rid);
  else update public.km_guild_application set status = 'rejected', decided_by = ch.id where id = a.id; end if;
  return km_private.g_finish(rid, jsonb_build_object('accepted', p_accept, 'character', a.character_id));
end $$;

-- Ayrılma / çıkarma: bekleyen çekim istekleri iptal; depo/kasa lonca malıdır, kopyalanmaz. Lider ayrılamaz (önce devir/fesih).
create or replace function km_private.g_remove(p_guild uuid, p_char uuid, p_actor uuid, p_kind text, p_rid uuid) returns void
language plpgsql security definer set search_path = '' as $$
begin
  delete from public.km_guild_member where character_id = p_char and guild_id = p_guild;
  update public.km_guild_withdraw set status = 'cancelled', decided_by = p_actor where requester = p_char and guild_id = p_guild and status = 'pending';
  perform km_private.g_log(p_guild, p_actor, p_kind, null, null, null, null, null, p_char, p_rid, null);
end $$;

create or replace function public.km_guild_leave(p_character uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(p_character::text); prev jsonb; ch public.km_character; m public.km_guild_member; rid uuid;
begin
  perform km_private.rate_check(uid, 'guild_leave'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_leave', h); if prev is not null then return prev; end if;
  m := km_private.g_member(ch.id); perform km_private.g_lock(m.guild_id);
  if m.role = 'leader' then raise exception 'KM_LEADER: lider ayrılamaz; önce liderliği devret ya da loncayı feshet' using errcode = 'P0409'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_leave', p_idem, h);
  perform km_private.g_remove(m.guild_id, ch.id, ch.id, 'leave', rid);
  return km_private.g_finish(rid, jsonb_build_object('left', m.guild_id));
end $$;

create or replace function public.km_guild_kick(p_character uuid, p_target uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_target)); prev jsonb; ch public.km_character; m public.km_guild_member;
  t public.km_guild_member; rid uuid; rk jsonb := km_private.g_cfg()->'rank';
begin
  perform km_private.rate_check(uid, 'guild_kick'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_kick', h); if prev is not null then return prev; end if;
  m := km_private.g_member(ch.id); perform km_private.g_require(m, 'staff'); perform km_private.g_lock(m.guild_id);
  select * into t from public.km_guild_member where character_id = p_target and guild_id = m.guild_id for update;
  if not found then raise exception 'KM_INPUT: üye değil' using errcode = '22023'; end if;
  if (rk->>t.role)::int >= (rk->>m.role)::int then raise exception 'KM_ROLE: eşit ya da üst rütbe çıkarılamaz' using errcode = '42501'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_kick', p_idem, h);
  perform km_private.g_remove(m.guild_id, p_target, ch.id, 'kick', rid);
  return km_private.g_finish(rid, jsonb_build_object('kicked', p_target));
end $$;

-- Rol değişimi: lider herkesi (lider hariç) atar; yardımcı yalnız kendinden alt rütbeleri alt rütbelere.
create or replace function public.km_guild_set_role(p_character uuid, p_target uuid, p_role text, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_target, p_role)); prev jsonb; ch public.km_character; m public.km_guild_member;
  t public.km_guild_member; rid uuid; rk jsonb := km_private.g_cfg()->'rank';
begin
  perform km_private.rate_check(uid, 'guild_role'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_role', h); if prev is not null then return prev; end if;
  if p_role not in ('deputy','officer','member') then raise exception 'KM_INPUT: geçersiz rol' using errcode = '22023'; end if;
  m := km_private.g_member(ch.id); perform km_private.g_require(m, 'staff'); perform km_private.g_lock(m.guild_id);
  select * into t from public.km_guild_member where character_id = p_target and guild_id = m.guild_id for update;
  if not found or t.character_id = ch.id then raise exception 'KM_INPUT: üye değil' using errcode = '22023'; end if;
  if (rk->>t.role)::int >= (rk->>m.role)::int or (rk->>p_role)::int >= (rk->>m.role)::int then
    raise exception 'KM_ROLE: kendi rütben ve üstü atanamaz/değiştirilemez' using errcode = '42501'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_role', p_idem, h);
  update public.km_guild_member set role = p_role where character_id = t.character_id;
  perform km_private.g_log(m.guild_id, ch.id, 'role', null, p_role, null, (rk->>t.role)::int, (rk->>p_role)::int, t.character_id, rid, t.role || '→' || p_role);
  return km_private.g_finish(rid, jsonb_build_object('target', t.character_id, 'role', p_role));
end $$;

create or replace function public.km_guild_transfer(p_character uuid, p_target uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_target)); prev jsonb; ch public.km_character; m public.km_guild_member; rid uuid; g public.km_guild;
begin
  perform km_private.rate_check(uid, 'guild_transfer'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_transfer', h); if prev is not null then return prev; end if;
  m := km_private.g_member(ch.id); perform km_private.g_require(m, 'owner'); g := km_private.g_lock(m.guild_id);
  if not exists (select 1 from public.km_guild_member where character_id = p_target and guild_id = m.guild_id and character_id <> ch.id) then
    raise exception 'KM_INPUT: üye değil' using errcode = '22023'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_transfer', p_idem, h);
  update public.km_guild_member set role = 'deputy' where character_id = ch.id;
  update public.km_guild_member set role = 'leader' where character_id = p_target;
  perform km_private.g_log(m.guild_id, ch.id, 'transfer', null, null, g.treasury, g.treasury, g.treasury, p_target, rid, 'kasa korunur');
  return km_private.g_finish(rid, jsonb_build_object('leader', p_target));
end $$;

-- Fesih: yalnız lider, yalnız tek üye, boş depo ve boş kasa (geri dağıtım politikası onaylanana kadar).
create or replace function public.km_guild_dissolve(p_character uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(p_character::text); prev jsonb; ch public.km_character; m public.km_guild_member; g public.km_guild; rid uuid;
begin
  perform km_private.rate_check(uid, 'guild_dissolve'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_dissolve', h); if prev is not null then return prev; end if;
  m := km_private.g_member(ch.id); perform km_private.g_require(m, 'owner'); g := km_private.g_lock(m.guild_id);
  if (select count(*) from public.km_guild_member where guild_id = g.id) > 1 then raise exception 'KM_CONFLICT: önce diğer üyeler ayrılmalı' using errcode = 'P0409'; end if;
  if exists (select 1 from public.km_guild_depot where guild_id = g.id) or g.treasury > 0 then
    raise exception 'KM_CONFLICT: dolu depo/kasa ile fesih yok (geri dağıtım politikası onay bekliyor)' using errcode = 'P0409'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_dissolve', p_idem, h);
  delete from public.km_guild_member where guild_id = g.id;
  update public.km_guild_application set status = 'cancelled' where guild_id = g.id and status = 'pending';
  update public.km_guild set status = 'dissolved' where id = g.id;
  perform km_private.g_log(g.id, ch.id, 'dissolve', null, null, null, null, null, null, rid, null);
  return km_private.g_finish(rid, jsonb_build_object('dissolved', g.id));
end $$;

-- ---------------------------------------------------------------- L06–L10: ortak depo
create or replace function public.km_guild_deposit(p_character uuid, p_item uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_item)); prev jsonb; ch public.km_character; m public.km_guild_member;
  g public.km_guild; it public.km_item; n int; rid uuid;
begin
  perform km_private.rate_check(uid, 'guild_deposit'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_deposit', h); if prev is not null then return prev; end if;
  m := km_private.g_member(ch.id); g := km_private.g_lock(m.guild_id);
  select * into it from public.km_item where id = p_item and character_id = ch.id for update;
  if not found then raise exception 'KM_FORBIDDEN: eşya yok ya da size ait değil' using errcode = '42501'; end if;
  if it.location <> 'bag' then raise exception 'KM_BOUND: yalnız çantadaki, kuşanılmamış eşya' using errcode = 'P0409'; end if;
  if coalesce((it.attrs->>'bound')::boolean, false) or it.code like 'quest.%' or it.code like 'ticket.%' then
    raise exception 'KM_BOUND: bağlı/görev eşyası ve bilet taşınamaz' using errcode = 'P0409'; end if;
  select count(*) into n from public.km_guild_depot where guild_id = g.id;
  if n >= km_private.g_cap(g.level, 'depot') then raise exception 'KM_FULL: lonca deposu dolu' using errcode = 'P0409'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_deposit', p_idem, h);
  delete from public.km_item where id = it.id;
  insert into public.km_guild_depot(id, guild_id, code, attrs, deposited_by) values (it.id, g.id, it.code, it.attrs, ch.id);
  insert into public.km_ledger(character_id, receipt_id, kind, delta, note) values (ch.id, rid, 'item', -1, it.code || '@guild');
  perform km_private.g_log(g.id, ch.id, 'deposit', it.id, it.code, 1, n, n + 1, null, rid, 'geri alınamaz bağış');
  return km_private.g_finish(rid, jsonb_build_object('item', it.id, 'code', it.code, 'depot_count', n + 1));
end $$;

create or replace function public.km_guild_withdraw_request(p_character uuid, p_depot_item uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_depot_item)); prev jsonb; ch public.km_character; m public.km_guild_member;
  g public.km_guild; c jsonb := km_private.g_cfg(); d int := km_private.day(km_private.now()); n_used int; rid uuid; wid uuid; it public.km_guild_depot;
begin
  perform km_private.rate_check(uid, 'guild_withdraw_req'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_withdraw_req', h); if prev is not null then return prev; end if;
  m := km_private.g_member(ch.id); g := km_private.g_lock(m.guild_id);
  if km_private.now() < m.joined_at + make_interval(secs => (c->'withdraw'->>'new_member_wait_s')::int) then
    raise exception 'KM_WAIT: yeni üye 24 saat depodan çekim isteyemez' using errcode = 'P0403'; end if;
  select * into it from public.km_guild_depot where id = p_depot_item and guild_id = g.id;
  if not found then raise exception 'KM_INPUT: depoda yok' using errcode = '22023'; end if;
  insert into public.km_daily_usage(character_id, day, content_code, used) values (ch.id, d, 'guild:withdraw', 0) on conflict do nothing;
  select u.used into n_used from public.km_daily_usage u where character_id = ch.id and day = d and content_code = 'guild:withdraw' for update;
  if n_used >= (c->'withdraw'->>'daily_per_member')::int then raise exception 'KM_QUOTA: günlük çekim isteği kotası' using errcode = 'P0402'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_withdraw_req', p_idem, h);
  begin insert into public.km_guild_withdraw(guild_id, depot_id, requester, status) values (g.id, it.id, ch.id, 'pending') returning id into wid;
  exception when unique_violation then raise exception 'KM_CONFLICT: bu eşya için bekleyen istek var' using errcode = 'P0409'; end;
  update public.km_daily_usage set used = used + 1 where character_id = ch.id and day = d and content_code = 'guild:withdraw';
  perform km_private.g_log(g.id, ch.id, 'withdraw_req', it.id, it.code, null, null, null, null, rid, null);
  return km_private.g_finish(rid, jsonb_build_object('request', wid, 'item', it.id));
end $$;

-- Onay: depo yetkilisi, istekte bulunan DEĞİL. İstekçinin üyeliği ve çanta yeri son anda denetlenir; eşya atomik taşınır.
create or replace function public.km_guild_withdraw_decide(p_character uuid, p_request uuid, p_approve boolean, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_request, p_approve)); prev jsonb; ch public.km_character; m public.km_guild_member;
  g public.km_guild; w public.km_guild_withdraw; it public.km_guild_depot; n int; rid uuid; cnt int;
begin
  perform km_private.rate_check(uid, 'guild_withdraw_decide');
  select * into w from public.km_guild_withdraw where id = p_request;
  if not found then raise exception 'KM_INPUT: istek yok' using errcode = '22023'; end if;
  if w.requester < p_character then perform 1 from public.km_character where id = w.requester for update; end if;
  ch := km_private.lock_character(uid, p_character);
  if w.requester > p_character then perform 1 from public.km_character where id = w.requester for update; end if;
  prev := km_private.replay(uid, p_idem, 'guild_withdraw_decide', h); if prev is not null then return prev; end if;
  m := km_private.g_member(ch.id); perform km_private.g_require(m, 'depot'); g := km_private.g_lock(m.guild_id);
  select * into w from public.km_guild_withdraw where id = p_request and guild_id = g.id and status = 'pending' for update;
  if not found then raise exception 'KM_INPUT: bekleyen istek yok' using errcode = '22023'; end if;
  if w.requester = ch.id then raise exception 'KM_ROLE: kendi isteğini onaylayamazsın' using errcode = '42501'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_withdraw_decide', p_idem, h);
  if not p_approve then
    update public.km_guild_withdraw set status = 'rejected', decided_by = ch.id where id = w.id;
    perform km_private.g_log(g.id, ch.id, 'withdraw_reject', w.depot_id, null, null, null, null, w.requester, rid, null);
    return km_private.g_finish(rid, jsonb_build_object('approved', false));
  end if;
  if not exists (select 1 from public.km_guild_member where character_id = w.requester and guild_id = g.id) then
    raise exception 'KM_GUILD: istekte bulunan artık üye değil' using errcode = 'P0409'; end if;
  select * into it from public.km_guild_depot where id = w.depot_id and guild_id = g.id for update;
  if not found then raise exception 'KM_CONFLICT: eşya artık depoda değil' using errcode = 'P0409'; end if;
  select count(*) into n from public.km_item where character_id = w.requester and location = 'bag';
  if n >= (km_private.cfg('bag_capacity')->>'slots')::int then raise exception 'KM_FULL: istekte bulunanın çantası dolu; eşya depoda kalır' using errcode = 'P0409'; end if;
  select count(*) into cnt from public.km_guild_depot where guild_id = g.id;
  delete from public.km_guild_depot where id = it.id;
  insert into public.km_item(id, character_id, code, location, receipt_id, attrs) values (it.id, w.requester, it.code, 'bag', rid, it.attrs);
  insert into public.km_ledger(character_id, receipt_id, kind, delta, note) values (w.requester, rid, 'item', 1, it.code || '@guild');
  update public.km_guild_withdraw set status = 'approved', decided_by = ch.id where id = w.id;
  perform km_private.g_log(g.id, ch.id, 'withdraw', it.id, it.code, -1, cnt, cnt - 1, w.requester, rid, null);
  return km_private.g_finish(rid, jsonb_build_object('approved', true, 'item', it.id, 'to', w.requester));
end $$;

create or replace function public.km_guild_withdraw_cancel(p_character uuid, p_request uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_request)); prev jsonb; ch public.km_character; w public.km_guild_withdraw; rid uuid;
begin
  perform km_private.rate_check(uid, 'guild_withdraw_cancel'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_withdraw_cancel', h); if prev is not null then return prev; end if;
  select * into w from public.km_guild_withdraw where id = p_request and requester = ch.id and status = 'pending' for update;
  if not found then raise exception 'KM_INPUT: bekleyen istek yok' using errcode = '22023'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_withdraw_cancel', p_idem, h);
  update public.km_guild_withdraw set status = 'cancelled', decided_by = ch.id where id = w.id;
  perform km_private.g_log(w.guild_id, ch.id, 'withdraw_cancel', w.depot_id, null, null, null, null, null, rid, null);
  return km_private.g_finish(rid, jsonb_build_object('cancelled', w.id));
end $$;

-- ---------------------------------------------------------------- L09/L11: kasa ve bağış
create or replace function public.km_guild_donate(p_character uuid, p_tier integer, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_tier)); prev jsonb; ch public.km_character; m public.km_guild_member;
  g public.km_guild; c jsonb := km_private.g_cfg(); t jsonb; d int := km_private.day(km_private.now()); n_used int; gold bigint; rid uuid; cp bigint;
begin
  perform km_private.rate_check(uid, 'guild_donate'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_donate', h); if prev is not null then return prev; end if;
  t := c->'donate'->'tiers'->p_tier; if t is null then raise exception 'KM_INPUT: bağış türü yok' using errcode = '22023'; end if;
  m := km_private.g_member(ch.id); g := km_private.g_lock(m.guild_id);
  insert into public.km_daily_usage(character_id, day, content_code, used) values (ch.id, d, 'guild:donate', 0) on conflict do nothing;
  select u.used into n_used from public.km_daily_usage u where character_id = ch.id and day = d and content_code = 'guild:donate' for update;
  if n_used >= (c->'donate'->>'daily')::int then raise exception 'KM_QUOTA: günlük bağış yapıldı' using errcode = 'P0402'; end if;
  update public.km_daily_usage set used = used + 1 where character_id = ch.id and day = d and content_code = 'guild:donate';
  gold := (t->>'u')::bigint * km_private.g_unit(ch.level);
  rid := km_private.g_receipt(uid, ch.id, 'guild_donate', p_idem, h);
  perform km_private.add_gold(ch.id, -gold, rid, 'guild_donate');
  update public.km_guild set treasury = treasury + gold where id = g.id;
  cp := km_private.g_add_cp(ch.id, (t->>'cp')::int);
  perform km_private.g_add_xp(g.id, (t->>'xp')::int, ch.id, rid);
  perform km_private.g_log(g.id, ch.id, 'donate', null, 'tier' || p_tier, gold, g.treasury, g.treasury + gold, null, rid, null);
  perform km_private.g_task(ch.id, 'donate', rid);
  return km_private.g_finish(rid, jsonb_build_object('gold', gold, 'treasury', g.treasury + gold, 'contrib', cp, 'guild_xp', (t->>'xp')::int));
end $$;

-- ---------------------------------------------------------------- L14: lonca bossu
create or replace function public.km_guild_boss_summon(p_character uuid, p_tier integer, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_tier)); prev jsonb; ch public.km_character; m public.km_guild_member; g public.km_guild;
  c jsonb := km_private.g_cfg()->'boss'; t timestamptz := km_private.now(); wk int := km_private.week(km_private.day(km_private.now())); rid uuid; bid uuid; hp bigint;
  n int; avg_lv int; cost bigint;
begin
  perform km_private.rate_check(uid, 'guild_boss_summon'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_boss_summon', h); if prev is not null then return prev; end if;
  m := km_private.g_member(ch.id); perform km_private.g_require(m, 'war'); g := km_private.g_lock(m.guild_id);
  update public.km_guild_boss set status = 'expired' where guild_id = g.id and status = 'active' and ends_at < t;
  if exists (select 1 from public.km_guild_boss where guild_id = g.id and status = 'active') then raise exception 'KM_CONFLICT: aktif lonca bossu var' using errcode = 'P0409'; end if;
  if (select count(*) from public.km_guild_boss where guild_id = g.id and week = wk) >= (c->>'weekly')::int then raise exception 'KM_QUOTA: haftalık boss hakkı bitti' using errcode = 'P0402'; end if;
  if p_tier is null or p_tier < 1 or p_tier > g.level then raise exception 'KM_INPUT: zorluk 1..lonca seviyesi' using errcode = '22023'; end if;
  -- Bedel ve can üye sayısıyla ölçeklenir (sim_c07: sabit bedelde 5–10 kişilik lonca hiç çağıramıyordu). Üye sayısı çağrı anında dondurulur.
  select greatest((c->>'summon_min_members')::int, count(*)::int), round(avg(k.level))::int into n, avg_lv
    from public.km_guild_member gm join public.km_character k on k.id = gm.character_id where gm.guild_id = g.id;
  cost := (c->>'summon_u_per_member')::bigint * n * km_private.g_unit(avg_lv);
  if g.boss_points < (c->>'summon_bp')::int then raise exception 'KM_FUNDS: boss puanı yetersiz (görevlerden)' using errcode = 'P0402'; end if;
  if g.treasury < cost then raise exception 'KM_FUNDS: kasa yetersiz' using errcode = 'P0402'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_boss_summon', p_idem, h);
  update public.km_guild set boss_points = boss_points - (c->>'summon_bp')::int, treasury = treasury - cost where id = g.id;
  hp := (c->>'hp_per_member_tier')::bigint * n * p_tier;
  insert into public.km_guild_boss(guild_id, summoned_by, hp, hp_left, started_at, ends_at, week, status, tier, members)
    values (g.id, ch.id, hp, hp, t, t + make_interval(secs => (c->>'duration_s')::int), wk, 'active', p_tier, n) returning id into bid;
  perform km_private.g_log(g.id, ch.id, 'boss_summon', bid, null, -cost, g.treasury, g.treasury - cost, null, rid, null);
  return km_private.g_finish(rid, jsonb_build_object('boss', bid, 'hp', hp, 'tier', p_tier, 'members', n, 'cost', cost, 'ends_at', t + make_interval(secs => (c->>'duration_s')::int)));
end $$;

-- Vuruş: istemcinin bildirdiği hasar sunucu tavanıyla kırpılır (dps_ceiling × son vuruştan bu yana geçen süre, en çok pencere).
create or replace function public.km_guild_boss_hit(p_character uuid, p_boss uuid, p_damage bigint, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_boss, p_damage)); prev jsonb; ch public.km_character; m public.km_guild_member;
  b public.km_guild_boss; c jsonb := km_private.g_cfg()->'boss'; t timestamptz := km_private.now(); last timestamptz; cap numeric; dmg bigint; rid uuid; i text; loot jsonb := '[]'::jsonb;
begin
  perform km_private.rate_check(uid, 'guild_boss_hit'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_boss_hit', h); if prev is not null then return prev; end if;
  if p_damage is null or p_damage < 0 then raise exception 'KM_INPUT: geçersiz hasar' using errcode = '22023'; end if;
  m := km_private.g_member(ch.id); perform km_private.g_lock(m.guild_id);
  select * into b from public.km_guild_boss where id = p_boss and guild_id = m.guild_id for update;
  if not found then raise exception 'KM_FORBIDDEN: bu loncanın bossu değil' using errcode = '42501'; end if;
  if b.status <> 'active' or t > b.ends_at then
    if b.status = 'active' then update public.km_guild_boss set status = 'expired' where id = b.id; end if;
    raise exception 'KM_CLOSED: boss savaşı bitti' using errcode = 'P0409'; end if;
  insert into public.km_guild_boss_hit(boss_id, character_id, last_hit_at) values (b.id, ch.id, greatest(b.started_at, m.joined_at)) on conflict do nothing;
  select last_hit_at into last from public.km_guild_boss_hit where boss_id = b.id and character_id = ch.id for update;
  cap := km_private.dps_ceiling(ch.class, ch.level, ch.peri_level) * least((c->>'hit_window_s')::numeric, greatest(0, extract(epoch from (t - last))));
  dmg := least(p_damage, floor(cap)::bigint, b.hp_left);
  rid := km_private.g_receipt(uid, ch.id, 'guild_boss_hit', p_idem, h);
  update public.km_guild_boss_hit set damage = damage + dmg, last_hit_at = t where boss_id = b.id and character_id = ch.id;
  update public.km_guild_boss set hp_left = hp_left - dmg where id = b.id returning * into b;
  if b.hp_left = 0 then
    update public.km_guild_boss set status = 'won', killed_at = t where id = b.id;
    perform km_private.g_log(m.guild_id, ch.id, 'boss_kill', b.id, null, null, null, null, null, rid, null);
    for i in select jsonb_array_elements_text(c->'depot_loot') loop   -- ortak ganimet doğrudan depoya (kapasite aşılırsa da kayıt; L09)
      insert into public.km_guild_depot(id, guild_id, code, attrs) values (gen_random_uuid(), m.guild_id, i, '{"source":"guild_boss"}'::jsonb);
      perform km_private.g_log(m.guild_id, null, 'boss_loot', null, i, 1, null, null, null, rid, null); loot := loot || to_jsonb(i);
    end loop;
  end if;
  return km_private.g_finish(rid, jsonb_build_object('damage', dmg, 'claimed', p_damage, 'hp_left', b.hp_left, 'won', b.hp_left = 0, 'depot_loot', loot));
end $$;

-- Kişisel ödül: eşik üstü her katılımcıya EŞİT; bir kez. Yenilmeyen/süresi dolan bossta ödül yok.
create or replace function public.km_guild_boss_claim(p_character uuid, p_boss uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_boss)); prev jsonb; ch public.km_character; b public.km_guild_boss;
  x public.km_guild_boss_hit; c jsonb := km_private.g_cfg()->'boss'; rid uuid; gold bigint; cp bigint;
begin
  perform km_private.rate_check(uid, 'guild_boss_claim'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_boss_claim', h); if prev is not null then return prev; end if;
  select * into b from public.km_guild_boss where id = p_boss;
  if not found or b.status <> 'won' then raise exception 'KM_LOCKED: boss yenilmedi' using errcode = 'P0403'; end if;
  select * into x from public.km_guild_boss_hit where boss_id = b.id and character_id = ch.id for update;
  if not found or x.damage < ceil(b.hp * (c->>'min_share')::numeric) then raise exception 'KM_LOCKED: katkı eşiği tutmadı' using errcode = 'P0403'; end if;
  if x.claimed then raise exception 'KM_ALREADY: ödül alındı' using errcode = 'P0409'; end if;
  -- RED TEAM: lonca değiştirerek aynı hafta ikinci kez ödül toplamak yok; karakter başına haftalık ödül = boss haftalık hakkı.
  if (select count(*) from public.km_guild_boss_hit hx join public.km_guild_boss bx on bx.id = hx.boss_id
      where hx.character_id = ch.id and hx.claimed and bx.week = b.week) >= (c->>'weekly')::int then
    raise exception 'KM_QUOTA: bu hafta lonca bossu ödülü sınırı (lonca değiştirmek ek ödül vermez)' using errcode = 'P0402'; end if;
  rid := km_private.g_receipt(uid, ch.id, 'guild_boss_claim', p_idem, h);
  gold := (c->'reward'->>'gold_u')::bigint * km_private.g_unit(ch.level);
  update public.km_guild_boss_hit set claimed = true where boss_id = b.id and character_id = ch.id;
  perform km_private.add_gold(ch.id, gold, rid, 'guild_boss');
  cp := km_private.g_add_cp(ch.id, (c->'reward'->>'cp')::int + (c->'reward'->>'cp_per_tier')::int * (b.tier - 1));
  perform km_private.g_log(b.guild_id, ch.id, 'boss_reward', b.id, null, gold, null, null, ch.id, rid, null);
  return km_private.g_finish(rid, jsonb_build_object('gold', gold, 'contrib', cp));
end $$;

-- ---------------------------------------------------------------- L15: lonca mağazası (kişisel katkı puanı)
create or replace function public.km_guild_shop_buy(p_character uuid, p_item text, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_item)); prev jsonb; ch public.km_character; m public.km_guild_member;
  it jsonb := km_private.g_cfg()->'shop'->p_item; rid uuid; q jsonb; cp bigint; out jsonb; n int;
begin
  perform km_private.rate_check(uid, 'guild_shop'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'guild_shop', h); if prev is not null then return prev; end if;
  if it is null then raise exception 'KM_INPUT: ürün yok' using errcode = '22023'; end if;
  m := km_private.g_member(ch.id);   -- mağaza yalnız üyelere; puan kişiseldir
  rid := km_private.g_receipt(uid, ch.id, 'guild_shop', p_idem, h);
  q := km_private.comp_quota(ch.id, 'gshop:' || p_item, (it->>'day')::int, (it->>'week')::int);
  cp := km_private.g_add_cp(ch.id, -(it->>'cp')::int);
  if p_item = 'p15' then
    insert into public.km_consumable(character_id, code, qty) values (ch.id, 'p15', 0) on conflict do nothing;
    update public.km_consumable set qty = qty + 1 where character_id = ch.id and code = 'p15' returning qty into n;   -- check ≤99
    out := jsonb_build_object('qty', n);
  elsif p_item = 'cry' then perform km_private.comp_state(ch.id); update public.km_comp_state set crystal = crystal + 1 where character_id = ch.id returning crystal into n; out := jsonb_build_object('crystal', n);
  elsif p_item = 'ess' then perform km_private.comp_state(ch.id); update public.km_comp_state set essence = essence + (it->>'qty')::int where character_id = ch.id returning essence into n; out := jsonb_build_object('essence', n);
  else out := jsonb_build_object('location', km_private.grant_item(ch.id, it->>'code', rid)); end if;
  perform km_private.g_log(m.guild_id, ch.id, 'shop', null, p_item, -(it->>'cp')::int, cp + (it->>'cp')::int, cp, null, rid, null);
  return km_private.g_finish(rid, out || jsonb_build_object('item', p_item, 'contrib', cp, 'quota', q));
end $$;

-- Üyeye özel lonca özeti (kasa, puanlar, kapasiteler) — liste görünümünde kasa gizli.
create or replace function public.km_guild_info(p_character uuid) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); m public.km_guild_member; g public.km_guild;
begin
  if not exists (select 1 from public.km_character where id = p_character and user_id = uid) then raise exception 'KM_FORBIDDEN' using errcode = '42501'; end if;
  select * into m from public.km_guild_member where character_id = p_character;
  if not found then return jsonb_build_object('member', false); end if;
  select * into g from public.km_guild where id = m.guild_id;
  return jsonb_build_object('member', true, 'guild', g.id, 'name', g.name, 'role', m.role, 'level', g.level, 'xp', g.xp, 'treasury', g.treasury,
    'boss_points', g.boss_points, 'members', (select count(*) from public.km_guild_member where guild_id = g.id), 'members_cap', km_private.g_cap(g.level, 'members'),
    'depot', (select count(*) from public.km_guild_depot where guild_id = g.id), 'depot_cap', km_private.g_cap(g.level, 'depot'),
    'contrib', coalesce((select points from public.km_guild_contrib where character_id = p_character), 0));
end $$;

-- ---------------------------------------------------------------- yetkiler
revoke all on all functions in schema km_private from public, anon, authenticated;
do $$ declare f text; begin
  for f in select p.oid::regprocedure::text from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.proname like 'km\_guild\_%' loop
    execute format('revoke all on function %s from public, anon', f); execute format('grant execute on function %s to authenticated', f);
  end loop; end $$;
