-- Kırık Mühür — migration 0004 (API v1.3): üç ayrı boss sistemi (docs/KOMUT_BOSS_ZINDANI_06122026).
--   B1 Ekipman Boss Zindanı: günlük sınır yok; giriş başına bir kez altın (bölge 1 ücretsiz, VIP eşiğinde ücretsiz).
--   B2 Gelişim Boss Zindanı: günlük hak VIP'e göre (0–3: 2, 4–5: 3, 6–7: 4), tüm B2 bölgelerinde ortak; B1 ile paylaşılmaz.
--   B3 Kişisel Boss: günde 2 hak, giriş 2 bilet + 1 hak, tek kişilik instans, giriş başına tek savaş; en yüksek ekipman şansı.
-- Mevcut altyapı kullanılır: km_wallet (altın), km_receipt (makbuz/idempotency), km_ledger (defter), km_item (eşya, çanta/posta),
-- km_daily_usage (günlük hak). Paralel cüzdan ya da ikinci ödül defteri yoktur.
-- Sunucu saati tek otoritedir (km_private.now). Kesin kullanıcı kuralları dışındaki bütün sayılar TASLAK'tır (config.status).
-- Pilot: B1/B2 spawn'ları karakter başına özel instans (ortak dünya değil). Savaş doğrulaması süre/can/hasar tavanına dayanır;
-- tam deterministik sunucu savaş simülasyonu değildir — bu yüzden 'boss.online_loot_production' = false.
begin;

-- ---------------------------------------------------------------- mevcut tabloların genişletilmesi
alter table public.km_wallet add column material bigint not null default 0 check (material >= 0);
alter table public.km_character
  add column boss_tickets integer not null default 0 check (boss_tickets between 0 and 99),
  add column boss_ticket_day integer not null default 0,
  add column refresh_cards integer not null default 0 check (refresh_cards between 0 and 99),
  add column boss_card_gift_day integer not null default 0;
alter table public.km_item add column attrs jsonb not null default '{}'::jsonb check (jsonb_typeof(attrs) = 'object');
alter table public.km_ledger drop constraint km_ledger_kind_check;
alter table public.km_ledger add constraint km_ledger_kind_check
  check (kind in ('gold','xp','xp_bank','xp_clipped','item','entry','material','ticket','card'));

-- ---------------------------------------------------------------- yapılandırma (TASLAK değerler işaretli)
insert into km_private.config(key, value) values
  ('boss', '{
     "catalog_version":"boss-v1","loot_version":"loot-v1",
     "b2_rights_by_vip":[2,2,2,2,3,3,4,4],
     "b2_vip_max_defined":7,
     "b3_rights":2,"b3_ticket_cost":2,"b3_daily_tickets":4,"b3_ticket_cap":6,
     "b2_fee_mode":"free","b2_fee_gold":[0,0,0,0,0,0,0],
     "inactivity_s":1800,"fight_tol_ms":1500,
     "fight_time_s":{"b1":300,"b2":300,"b3":300},
     "hp_mul":{"b1":8,"b2":8,"b3":10},
     "online_loot_production":false,
     "status":"TASLAK: süreler (Sv50 600 sn ve Sv100 1800 sn kesin), ücretler, oranlar, b2_fee, inactivity, VIP8+ onay bekliyor"
   }'),
  ('gear_rules', '{
     "tier_req":[0,1,6,11,16,21,50,75,100,125,150,175,200,225,250,275,300,325,350,375,400,425,450,475,500],
     "star_min_tier":[3,4,5,12,20],
     "slots":["weapon","helm","armor","gloves","boots","talisman","necklace","ring","earring","legs"],
     "slots_low_tier":6,
     "source":"V26 KM3163_REQ, KM3164_STARS, KM332_SLOT_ORDER, km211DropSlots"
   }')
on conflict (key) do update set value = excluded.value;

-- ---------------------------------------------------------------- katalog (oyuncu okuyabilir, yazamaz)
create table public.km_boss_region (
  region_id smallint primary key check (region_id between 1 and 7),
  name text not null,
  min_level integer not null check (min_level between 1 and 500),
  max_level integer not null check (max_level between 1 and 500),
  needs_peri boolean not null default false,
  b1_fee_gold bigint not null check (b1_fee_gold >= 0),       -- TASLAK (E04 ile hesaplanacak)
  b1_free_vip smallint not null check (b1_free_vip between 0 and 15)
);

create table public.km_boss_catalog (
  catalog_version text not null,
  boss_id text not null check (boss_id ~ '^KM-B[0-9]{3}$'),
  family text not null check (family ~ '^[a-z0-9_]{1,32}$'),
  name text not null,
  level integer not null check (level between 1 and 600),
  respawn_s integer not null check (respawn_s between 0 and 86400),
  region_id smallint not null references public.km_boss_region(region_id),
  in_b1 boolean not null default true, in_b2 boolean not null default true, in_b3 boolean not null default true,
  b2_extras text[] not null default '{}',                     -- B2'de bu bossun verebildiği gelişim malzemeleri
  primary key (catalog_version, boss_id)
);

create table public.km_boss_loot (
  loot_version text not null,
  dungeon text not null check (dungeon in ('b1','b2','b3')),
  gear_ppm integer not null check (gear_ppm between 0 and 1000000),           -- ekipman düşme şansı (milyonda)
  rarity_w integer[] not null check (array_length(rarity_w, 1) = 5),         -- nadirlik 1..5 ağırlığı
  star_w integer[] not null check (array_length(star_w, 1) = 5),             -- 1★..5★ ağırlığı (yalnız nadirlik 5, yasal yıldızlar)
  gold_per_level numeric not null check (gold_per_level >= 0),               -- garanti altın = floor(boss_lv × bu)
  material_base integer not null, material_per_50 integer not null,           -- garanti malzeme = base + floor(lv/50)×per_50
  extra_ppm integer not null check (extra_ppm between 0 and 1000000),         -- her ek malzeme için düşme şansı
  primary key (loot_version, dungeon)
);

insert into public.km_boss_region values
  (1, 'Acemi Ovası',      1,  50, false,     0, 0),
  (2, 'Demir Sınır',     51, 150, false,   550, 4),
  (3, 'Kül Yaylası',    151, 200, false,   700, 5),
  (4, 'Kristal Derin',  201, 300, false,   800, 6),
  (5, 'Sis Kalesi',     301, 400, false,   900, 7),
  (6, 'Son Mühür',      401, 500, false,   950, 8),
  (7, 'Peri Diyarı',    500, 500, true,    950, 9);
-- B1 ücretleri E04 (qa/BOSS-E04-E06-Ekonomi/sonuc_v26.json b1_ucret_onerisi_bolge): bölgenin P25 günlük net altınının
-- %5'i ≈ 3 giriş/gün P25 oyuncunun gelirinin ≤ %31'i. Hâlâ TASLAK (kullanıcı onayı).


-- 8 aile (Sv1–150). Sv50 = 600 sn ve Sv100 = 1800 sn kesin kullanıcı kuralı; diğer süreler TASLAK (01 §5).
insert into public.km_boss_catalog(catalog_version, boss_id, family, name, level, respawn_s, region_id, b2_extras) values
  ('boss-v1', 'KM-B020', 'thorn',   'Diken Kurdu',      20,  180, 1, '{upgrade_stone,pet_evo}'),
  ('boss-v1', 'KM-B035', 'shade',   'Orman Gölgesi',    35,  300, 1, '{upgrade_stone,gem}'),
  ('boss-v1', 'KM-B050', 'judge',   'Taş Yargıcı',      50,  600, 1, '{upgrade_stone,wing_essence}'),
  ('boss-v1', 'KM-B065', 'ironward','Demir Nöbetçisi',  65,  900, 2, '{upgrade_stone,mount_evo}'),
  ('boss-v1', 'KM-B080', 'crystal', 'Kristal Bekçisi',  80, 1200, 2, '{gem,pet_evo}'),
  ('boss-v1', 'KM-B100', 'ashlord', 'Kül Lordu',       100, 1800, 2, '{upgrade_stone,wing_essence}'),
  ('boss-v1', 'KM-B125', 'giant',   'Mühür Devi',      125, 2700, 2, '{gem,mount_evo}'),
  ('boss-v1', 'KM-B150', 'colossus','Kadim Kolos',     150, 3600, 2, '{wing_essence,pet_evo}');

-- B1 %30, B2 %40, B3 %70 ekipman; yıldız 55/30/12/2,7/0,3 (02 §B ilk simülasyon girdisi; referans değil).
insert into public.km_boss_loot values
  ('loot-v1', 'b1', 300000, '{40,30,18,9,3}', '{5500,3000,1200,270,30}', 1.0, 1, 1,      0),
  ('loot-v1', 'b2', 400000, '{40,30,18,9,3}', '{5500,3000,1200,270,30}', 0.5, 2, 2, 350000),
  ('loot-v1', 'b3', 700000, '{30,30,22,13,5}', '{5500,3000,1200,270,30}', 2.0, 3, 2,      0);

-- ---------------------------------------------------------------- oyuncu durumu
-- VIP yetkisi: yalnız sunucu/test yöneticisi yazar. Ödeme ya da satış yoktur (CLAUDE.md dar kapsam).
create table public.km_vip_entitlement (
  user_id uuid primary key references public.km_account(user_id) on delete cascade,
  vip smallint not null default 0 check (vip between 0 and 15),
  source text not null default 'test_admin' check (source in ('test_admin')),
  updated_at timestamptz not null default now()
);

create table public.km_boss_admission (
  id uuid primary key default gen_random_uuid(),
  character_id uuid not null references public.km_character(id) on delete cascade,
  dungeon text not null check (dungeon in ('b1','b2','b3')),
  region_id smallint references public.km_boss_region(region_id),
  boss_id text,                                   -- yalnız B3 (seçilen kişisel boss)
  day integer not null,
  vip smallint not null,
  fee_gold bigint not null default 0,
  status text not null check (status in ('open','closed','expired')),
  opened_at timestamptz not null, last_seen_at timestamptz not null, closed_at timestamptz,
  receipt_id uuid not null references public.km_receipt(id)
);
create unique index km_boss_admission_one_open on public.km_boss_admission(character_id, dungeon) where status = 'open';
create index km_boss_admission_char on public.km_boss_admission(character_id, opened_at desc);

-- Spawn: (karakter, zindan, boss) başına; generation her ölümde artar, ready_at sunucu saati.
create table public.km_boss_spawn (
  character_id uuid not null references public.km_character(id) on delete cascade,
  dungeon text not null check (dungeon in ('b1','b2')),
  boss_id text not null,
  generation integer not null default 0 check (generation >= 0),
  ready_at timestamptz not null default '-infinity',
  killed_at timestamptz,
  primary key (character_id, dungeon, boss_id)
);

create table public.km_boss_fight (
  id uuid primary key default gen_random_uuid(),
  admission_id uuid not null references public.km_boss_admission(id) on delete cascade,
  character_id uuid not null references public.km_character(id) on delete cascade,
  dungeon text not null, boss_id text not null, generation integer not null,
  boss_level integer not null, boss_hp bigint not null, dps_ceiling numeric not null,
  started_at timestamptz not null, ends_at timestamptz not null,
  status text not null check (status in ('active','won','lost','expired')),
  result_receipt uuid references public.km_receipt(id)
);
create unique index km_boss_fight_one_active on public.km_boss_fight(character_id) where status = 'active';
create unique index km_boss_fight_gen_won on public.km_boss_fight(character_id, dungeon, boss_id, generation)
  where status = 'won' and dungeon <> 'b3';
create unique index km_boss_fight_b3_once on public.km_boss_fight(admission_id) where dungeon = 'b3';

-- Ganimet geçmişi: yalnız gerçek ödül (makbuzla).
create table public.km_loot_log (
  id bigserial primary key,
  character_id uuid not null references public.km_character(id) on delete cascade,
  receipt_id uuid not null references public.km_receipt(id) on delete cascade,
  dungeon text not null, region_id smallint, boss_id text not null, generation integer,
  loot_version text not null, draw numeric[] not null, loot jsonb not null,
  created_at timestamptz not null default now()
);
create index km_loot_log_char on public.km_loot_log(character_id, id desc);

alter table public.km_boss_region enable row level security;
alter table public.km_boss_catalog enable row level security;
alter table public.km_boss_loot enable row level security;
alter table public.km_vip_entitlement enable row level security;
alter table public.km_boss_admission enable row level security;
alter table public.km_boss_spawn enable row level security;
alter table public.km_boss_fight enable row level security;
alter table public.km_loot_log enable row level security;
revoke all on public.km_boss_region, public.km_boss_catalog, public.km_boss_loot, public.km_vip_entitlement,
  public.km_boss_admission, public.km_boss_spawn, public.km_boss_fight, public.km_loot_log from anon, authenticated;
grant select on public.km_boss_region, public.km_boss_catalog, public.km_boss_loot, public.km_vip_entitlement,
  public.km_boss_admission, public.km_boss_spawn, public.km_boss_fight, public.km_loot_log to authenticated;
create policy content_read on public.km_boss_region for select to authenticated using (true);
create policy content_read on public.km_boss_catalog for select to authenticated using (true);
create policy content_read on public.km_boss_loot for select to authenticated using (true);
create policy own_read on public.km_vip_entitlement for select to authenticated using (user_id = (select auth.uid()));
create policy own_read on public.km_boss_admission for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_boss_spawn for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_boss_fight for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_loot_log for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));

-- ---------------------------------------------------------------- saf yardımcılar
create or replace function km_private.vip_of(p_uid uuid) returns smallint
language sql stable security definer set search_path = '' as $$
  select coalesce((select vip from public.km_vip_entitlement where user_id = p_uid), 0)::smallint
$$;

create or replace function km_private.b2_rights(p_vip integer) returns integer
language sql stable security definer set search_path = '' as $$
  -- Tanımlı VIP üst sınırının üstü (VIP8+) onay gelene kadar en üst tanımlı değeri alır.
  select (c->'b2_rights_by_vip'->>least(p_vip, (c->>'b2_vip_max_defined')::int))::int from (select km_private.cfg('boss') c) x
$$;

-- Eşya kademesi: boss seviyesine giyilebilir en yüksek R kademesi.
create or replace function km_private.tier_for_level(p_level integer) returns integer
language sql stable security definer set search_path = '' as $$
  select coalesce(max(i - 1), 1) from (select km_private.cfg('gear_rules') g) x,
    jsonb_array_elements_text(g->'tier_req') with ordinality as t(req, i)
  where i > 1 and req::int <= p_level
$$;

create or replace function km_private.pick_weighted(p_w integer[], p_u numeric) returns integer
language plpgsql immutable set search_path = '' as $$
declare tot bigint := 0; acc bigint := 0; i integer;
begin
  for i in 1 .. coalesce(array_length(p_w, 1), 0) loop tot := tot + greatest(p_w[i], 0); end loop;
  if tot <= 0 then return 0; end if;
  for i in 1 .. array_length(p_w, 1) loop
    acc := acc + greatest(p_w[i], 0);
    if p_u * tot < acc then return i; end if;
  end loop;
  return array_length(p_w, 1);
end $$;

-- Saf ganimet fonksiyonu: aynı tablo + aynı çekiliş (u[1..8], 0 ≤ u < 1) her zaman aynı sonucu verir.
-- Yıldız yalnız nadirlik 5'te (mevcut oyun kuralı) ve yalnız kademede yasal yıldızlar arasından normalize edilir.
create or replace function km_private.loot_roll(p_dungeon text, p_loot_version text, p_boss_level integer,
  p_extras text[], p_u numeric[]) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare
  l public.km_boss_loot; g jsonb := km_private.cfg('gear_rules'); tier integer; nslots integer; slot text;
  rar integer := 0; star integer := 0; w integer[]; i integer; gear jsonb := null; extras jsonb := '[]'::jsonb;
begin
  select * into l from public.km_boss_loot where loot_version = p_loot_version and dungeon = p_dungeon;
  if not found then raise exception 'KM_CONTENT: ganimet tablosu yok' using errcode = '22023'; end if;
  if array_length(p_u, 1) is distinct from 8 then raise exception 'KM_INPUT: çekiliş 8 değer ister' using errcode = '22023'; end if;
  tier := km_private.tier_for_level(p_boss_level);
  if p_u[1] * 1000000 < l.gear_ppm then
    nslots := case when tier >= 2 then jsonb_array_length(g->'slots') else (g->>'slots_low_tier')::int end;
    slot := g->'slots'->>least(nslots - 1, floor(p_u[2] * nslots)::int);
    rar := km_private.pick_weighted(l.rarity_w, p_u[3]);
    if rar = 5 then
      w := l.star_w;
      for i in 1 .. 5 loop if tier < (g->'star_min_tier'->>(i - 1))::int then w[i] := 0; end if; end loop;
      star := km_private.pick_weighted(w, p_u[4]);
    end if;
    gear := jsonb_build_object('slot', slot, 'tier', tier, 'rarity', rar, 'stars', star, 'req', (g->'tier_req'->>tier)::int);
  end if;
  if l.extra_ppm > 0 and p_extras is not null then
    for i in 1 .. least(coalesce(array_length(p_extras, 1), 0), 4) loop
      if p_u[4 + i] * 1000000 < l.extra_ppm then extras := extras || to_jsonb(p_extras[i]); end if;
    end loop;
  end if;
  return jsonb_build_object('gold', floor(p_boss_level * l.gold_per_level)::bigint,
    'material', l.material_base + (p_boss_level / 50) * l.material_per_50, 'gear', gear, 'extras', extras, 'tier', tier);
end $$;

create or replace function km_private.boss_refresh_tickets(p_char uuid, p_day integer) returns integer
language plpgsql security definer set search_path = '' as $$
declare c jsonb := km_private.cfg('boss'); t integer;
begin
  -- Günlük bilet yenilemesi: mevcut bilet asla azaltılmaz (eski biletler silinmez), yalnız günlük değere tamamlanır.
  update public.km_character
     set boss_tickets = least((c->>'b3_ticket_cap')::int, greatest(boss_tickets, (c->>'b3_daily_tickets')::int)),
         boss_ticket_day = p_day
   where id = p_char and boss_ticket_day < p_day
  returning boss_tickets into t;
  if t is null then select boss_tickets into t from public.km_character where id = p_char; end if;
  return t;
end $$;

create or replace function km_private.boss_expire(p_char uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare c jsonb := km_private.cfg('boss'); t timestamptz := km_private.now();
begin
  update public.km_boss_fight set status = 'expired'
   where character_id = p_char and status = 'active' and ends_at + make_interval(secs => (c->>'fight_tol_ms')::int / 1000.0) < t;
  update public.km_boss_admission set status = 'expired', closed_at = t
   where character_id = p_char and status = 'open' and (
     (dungeon <> 'b3' and last_seen_at + make_interval(secs => (c->>'inactivity_s')::int) < t
       and not exists (select 1 from public.km_boss_fight f where f.admission_id = km_boss_admission.id and f.status = 'active'))
     or (dungeon = 'b3' and exists (select 1 from public.km_boss_fight f where f.admission_id = km_boss_admission.id and f.status <> 'active')));
end $$;

-- ---------------------------------------------------------------- RPC: giriş (admission)
create or replace function public.km_boss_admit(p_character uuid, p_dungeon text, p_target text, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_dungeon, p_target)); prev jsonb;
  ch public.km_character; c jsonb := km_private.cfg('boss'); t timestamptz := km_private.now(); today integer := km_private.day(km_private.now());
  reg public.km_boss_region; b public.km_boss_catalog; vip smallint; fee bigint := 0; rights integer; v_used integer;
  op public.km_boss_admission; rid uuid := gen_random_uuid(); aid uuid; res jsonb; tk integer; region smallint;
begin
  perform km_private.rate_check(uid, 'boss_admit');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'boss_admit', h);
  if prev is not null then return prev; end if;
  if p_dungeon not in ('b1','b2','b3') then raise exception 'KM_INPUT: zindan türü' using errcode = '22023'; end if;
  perform km_private.boss_expire(ch.id);
  vip := km_private.vip_of(uid);

  if p_dungeon = 'b3' then
    select * into b from public.km_boss_catalog where catalog_version = c->>'catalog_version' and boss_id = p_target and in_b3;
    if not found then raise exception 'KM_INPUT: kişisel boss yok' using errcode = '22023'; end if;
    if ch.level < b.level then raise exception 'KM_LOCKED: seviye yetersiz (%)', b.level using errcode = 'P0403'; end if;
    region := b.region_id;
  else
    begin region := p_target::smallint; exception when others then raise exception 'KM_INPUT: bölge' using errcode = '22023'; end;
    select * into reg from public.km_boss_region where region_id = region;
    if not found then raise exception 'KM_INPUT: bölge yok' using errcode = '22023'; end if;
    if ch.level < reg.min_level or (reg.needs_peri and ch.peri_level < 1) then
      raise exception 'KM_LOCKED: bölge seviyesi yetersiz (%)', reg.min_level using errcode = 'P0403';
    end if;
    if not exists (select 1 from public.km_boss_catalog where catalog_version = c->>'catalog_version' and region_id = region
                   and ((p_dungeon = 'b1' and in_b1) or (p_dungeon = 'b2' and in_b2))) then
      raise exception 'KM_CONTENT: bu bölgede henüz boss yok' using errcode = 'P0404';
    end if;
  end if;

  -- Açık giriş varsa: aynı hedef → aynı giriş (yeniden bağlanma; ücret/hak yok). Farklı hedef → önce çıkış gerekir.
  select * into op from public.km_boss_admission where character_id = ch.id and dungeon = p_dungeon and status = 'open';
  if found then
    if (p_dungeon = 'b3' and op.boss_id = p_target) or (p_dungeon <> 'b3' and op.region_id = region) then
      update public.km_boss_admission set last_seen_at = t where id = op.id;
      return jsonb_build_object('ok', true, 'admission', op.id, 'reconnected', true, 'fee_gold', 0, 'dungeon', p_dungeon,
        'region', op.region_id, 'boss_id', op.boss_id);
    end if;
    raise exception 'KM_CONFLICT: açık giriş var; önce çık' using errcode = 'P0409';
  end if;

  if p_dungeon = 'b1' then
    fee := case when region = 1 or vip >= reg.b1_free_vip then 0 else reg.b1_fee_gold end;
  elsif p_dungeon = 'b2' then
    rights := km_private.b2_rights(vip);
    insert into public.km_daily_usage(character_id, day, content_code, used) values (ch.id, today, 'boss_b2', 0) on conflict do nothing;
    select du.used into v_used from public.km_daily_usage du where character_id = ch.id and day = today and content_code = 'boss_b2' for update;
    if v_used >= rights then raise exception 'KM_NO_ENTRY: bugünkü Gelişim Boss hakkı doldu (%/%)', v_used, rights using errcode = 'P0402'; end if;
    fee := case when c->>'b2_fee_mode' = 'gold' then (c->'b2_fee_gold'->>(region - 1))::bigint else 0 end;
  else
    insert into public.km_daily_usage(character_id, day, content_code, used) values (ch.id, today, 'boss_b3', 0) on conflict do nothing;
    select du.used into v_used from public.km_daily_usage du where character_id = ch.id and day = today and content_code = 'boss_b3' for update;
    if v_used >= (c->>'b3_rights')::int then raise exception 'KM_NO_ENTRY: bugünkü Kişisel Boss hakkı doldu' using errcode = 'P0402'; end if;
    tk := km_private.boss_refresh_tickets(ch.id, today);
    if tk < (c->>'b3_ticket_cost')::int then raise exception 'KM_NO_TICKET: bilet yetmiyor (% gerekir)', c->>'b3_ticket_cost' using errcode = 'P0402'; end if;
  end if;

  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, ch.id, 'boss_admit', p_idem, h, '{}'::jsonb);
  if fee > 0 then
    if (select gold from public.km_wallet where character_id = ch.id) < fee then
      raise exception 'KM_GOLD: altın yetmiyor (% gerekir)', fee using errcode = 'P0402';
    end if;
    perform km_private.add_gold(ch.id, -fee, rid, 'boss_fee:' || p_dungeon || ':' || region);
  end if;
  if p_dungeon in ('b2','b3') then
    update public.km_daily_usage set used = used + 1 where character_id = ch.id and day = today and content_code = 'boss_' || p_dungeon;
    insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note)
      values (ch.id, rid, 'entry', -1, null, 'boss_' || p_dungeon || ':' || today);
  end if;
  if p_dungeon = 'b3' then
    update public.km_character set boss_tickets = boss_tickets - (c->>'b3_ticket_cost')::int where id = ch.id returning boss_tickets into tk;
    insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note)
      values (ch.id, rid, 'ticket', -(c->>'b3_ticket_cost')::int, tk, 'b3:' || p_target);
  end if;
  insert into public.km_boss_admission(character_id, dungeon, region_id, boss_id, day, vip, fee_gold, status, opened_at, last_seen_at, receipt_id)
    values (ch.id, p_dungeon, region, case when p_dungeon = 'b3' then p_target end, today, vip, fee, 'open', t, t, rid)
    returning id into aid;
  res := jsonb_build_object('ok', true, 'receipt', rid, 'admission', aid, 'reconnected', false, 'dungeon', p_dungeon,
    'region', region, 'boss_id', case when p_dungeon = 'b3' then p_target end, 'fee_gold', fee, 'vip', vip,
    'rights_left', case when p_dungeon = 'b2' then rights - v_used - 1 when p_dungeon = 'b3' then (c->>'b3_rights')::int - v_used - 1 end,
    'tickets', case when p_dungeon = 'b3' then tk end);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

create or replace function public.km_boss_leave(p_admission uuid)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); a public.km_boss_admission;
begin
  perform km_private.rate_check(uid, 'boss_leave');
  select ad.* into a from public.km_boss_admission ad join public.km_character ch on ch.id = ad.character_id
   where ad.id = p_admission and ch.user_id = uid for update of ad;
  if not found then raise exception 'KM_FORBIDDEN: giriş yok ya da size ait değil' using errcode = '42501'; end if;
  if exists (select 1 from public.km_boss_fight where admission_id = a.id and status = 'active') then
    update public.km_boss_fight set status = 'lost' where admission_id = a.id and status = 'active';
  end if;
  update public.km_boss_admission set status = 'closed', closed_at = km_private.now() where id = a.id and status = 'open';
  return jsonb_build_object('ok', true, 'admission', a.id, 'status', 'closed');
end $$;

-- ---------------------------------------------------------------- RPC: savaş
create or replace function public.km_boss_fight_start(p_admission uuid, p_boss_id text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid(); a public.km_boss_admission; ch public.km_character; b public.km_boss_catalog; sp public.km_boss_spawn;
  c jsonb := km_private.cfg('boss'); t timestamptz := km_private.now(); hp bigint; dps numeric; fid uuid; gen integer := 0; lim integer;
begin
  perform km_private.rate_check(uid, 'boss_fight');
  select ad.* into a from public.km_boss_admission ad join public.km_character x on x.id = ad.character_id
   where ad.id = p_admission and x.user_id = uid;
  if not found then raise exception 'KM_FORBIDDEN: giriş yok ya da size ait değil' using errcode = '42501'; end if;
  ch := km_private.lock_character(uid, a.character_id);
  perform km_private.boss_expire(ch.id);
  select * into a from public.km_boss_admission where id = p_admission;
  if a.status <> 'open' then raise exception 'KM_EXPIRED: giriş kapalı' using errcode = 'P0410'; end if;
  select * into b from public.km_boss_catalog where catalog_version = c->>'catalog_version' and boss_id = p_boss_id;
  if not found then raise exception 'KM_INPUT: boss yok' using errcode = '22023'; end if;
  if a.dungeon = 'b3' and p_boss_id <> a.boss_id then raise exception 'KM_INPUT: bu girişin bossu değil' using errcode = '22023'; end if;
  if a.dungeon <> 'b3' and (b.region_id <> a.region_id or (a.dungeon = 'b1' and not b.in_b1) or (a.dungeon = 'b2' and not b.in_b2)) then
    raise exception 'KM_INPUT: boss bu bölgede değil' using errcode = '22023';
  end if;
  if exists (select 1 from public.km_boss_fight where character_id = ch.id and status = 'active') then
    raise exception 'KM_CONFLICT: devam eden savaş var' using errcode = 'P0409';
  end if;
  if a.dungeon = 'b3' then
    if exists (select 1 from public.km_boss_fight where admission_id = a.id) then
      raise exception 'KM_ALREADY: kişisel boss girişi bir savaşlıktır' using errcode = 'P0409';
    end if;
  else
    insert into public.km_boss_spawn(character_id, dungeon, boss_id) values (ch.id, a.dungeon, p_boss_id) on conflict do nothing;
    select * into sp from public.km_boss_spawn where character_id = ch.id and dungeon = a.dungeon and boss_id = p_boss_id for update;
    if sp.ready_at > t then
      raise exception 'KM_NOT_READY: boss yeniden doğuyor (% sn)', ceil(extract(epoch from sp.ready_at - t)) using errcode = 'P0409';
    end if;
    gen := sp.generation;
  end if;
  hp := round((135 + 33 * b.level) * (c->'hp_mul'->>a.dungeon)::numeric);
  dps := km_private.dps_ceiling(ch.class, ch.level, ch.peri_level);
  lim := (c->'fight_time_s'->>a.dungeon)::int;
  insert into public.km_boss_fight(admission_id, character_id, dungeon, boss_id, generation, boss_level, boss_hp, dps_ceiling,
      started_at, ends_at, status)
    values (a.id, ch.id, a.dungeon, p_boss_id, gen, b.level, hp, dps, t, t + make_interval(secs => lim), 'active')
    returning id into fid;
  update public.km_boss_admission set last_seen_at = t where id = a.id;
  return jsonb_build_object('ok', true, 'fight', fid, 'boss_id', p_boss_id, 'generation', gen, 'boss_level', b.level,
    'boss_hp', hp, 'time_s', lim, 'started_at', t, 'ends_at', t + make_interval(secs => lim));
end $$;

-- Sonuç: zafer yalnız sunucu saatine göre geçen süre ≥ can / hasar_tavanı (− tolerans) ve süre sınırı içindeyse.
-- Zaferde: spawn ölür (generation+1, ready_at = şimdi + respawn), sunucu RNG ile tek ganimet çekilişi, makbuz.
create or replace function public.km_boss_fight_finish(p_fight uuid, p_outcome text, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_fight, p_outcome)); prev jsonb; f public.km_boss_fight;
  ch public.km_character; a public.km_boss_admission; b public.km_boss_catalog; c jsonb := km_private.cfg('boss');
  t timestamptz := km_private.now(); el_ms bigint; min_ms bigint; tol integer := (c->>'fight_tol_ms')::int;
  rid uuid := gen_random_uuid(); u numeric[]; loot jsonb; res jsonb; loc text; e text; bal bigint; mat bigint; today integer := km_private.day(km_private.now());
  card boolean := false;
begin
  perform km_private.rate_check(uid, 'boss_fight');
  if p_outcome not in ('won','lost') then raise exception 'KM_INPUT: sonuç' using errcode = '22023'; end if;
  select fi.* into f from public.km_boss_fight fi join public.km_character x on x.id = fi.character_id where fi.id = p_fight and x.user_id = uid;
  if not found then raise exception 'KM_FORBIDDEN: savaş yok ya da size ait değil' using errcode = '42501'; end if;
  ch := km_private.lock_character(uid, f.character_id);
  prev := km_private.replay(uid, p_idem, 'boss_finish', h);
  if prev is not null then return prev; end if;
  select * into f from public.km_boss_fight where id = p_fight for update;
  if f.status <> 'active' then raise exception 'KM_ALREADY: savaş bitmiş (%)', f.status using errcode = 'P0409'; end if;
  el_ms := floor(extract(epoch from t - f.started_at) * 1000);
  if el_ms > extract(epoch from f.ends_at - f.started_at) * 1000 + tol then
    update public.km_boss_fight set status = 'expired' where id = f.id;
    raise exception 'KM_EXPIRED: savaş süresi doldu' using errcode = 'P0410';
  end if;
  select * into a from public.km_boss_admission where id = f.admission_id for update;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, ch.id, 'boss_finish', p_idem, h, '{}'::jsonb);
  if p_outcome = 'lost' then
    update public.km_boss_fight set status = 'lost', result_receipt = rid where id = f.id;
    if a.dungeon = 'b3' then update public.km_boss_admission set status = 'closed', closed_at = t where id = a.id; end if;
    res := jsonb_build_object('ok', true, 'receipt', rid, 'outcome', 'lost', 'loot', null);
    update public.km_receipt set result = res where id = rid;
    return res;
  end if;
  min_ms := ceil(f.boss_hp * 1000.0 / f.dps_ceiling);
  if el_ms + tol < min_ms then
    raise exception 'KM_TOO_FAST: boss % ms''de ölemez (en az % ms)', el_ms, min_ms using errcode = 'P0422';
  end if;
  select * into b from public.km_boss_catalog where catalog_version = c->>'catalog_version' and boss_id = f.boss_id;
  -- Sunucu RNG: istemci tohum ya da sonuç seçemez. Çekiliş makbuza ve ganimet geçmişine yazılır.
  select array_agg(random()::numeric) into u from generate_series(1, 8);
  loot := km_private.loot_roll(f.dungeon, c->>'loot_version', f.boss_level, case when f.dungeon = 'b2' then b.b2_extras end, u);
  update public.km_boss_fight set status = 'won', result_receipt = rid where id = f.id;
  if f.dungeon <> 'b3' then
    update public.km_boss_spawn set generation = generation + 1, killed_at = t, ready_at = t + make_interval(secs => b.respawn_s)
     where character_id = ch.id and dungeon = f.dungeon and boss_id = f.boss_id and generation = f.generation;
    if not found then raise exception 'KM_CONFLICT: boss zaten kesildi' using errcode = 'P0409'; end if;
  else
    update public.km_boss_admission set status = 'closed', closed_at = t where id = a.id;
    -- V24 kuralı korunur: günün ilk kişisel boss zaferi 1 yenileme kartı.
    if ch.boss_card_gift_day < today then
      update public.km_character set refresh_cards = least(99, refresh_cards + 1), boss_card_gift_day = today where id = ch.id;
      insert into public.km_ledger(character_id, receipt_id, kind, delta, note) values (ch.id, rid, 'card', 1, 'b3_first_win:' || today);
      card := true;
    end if;
  end if;
  update public.km_boss_admission set last_seen_at = t where id = a.id and status = 'open';
  if (loot->>'gold')::bigint > 0 then bal := km_private.add_gold(ch.id, (loot->>'gold')::bigint, rid, 'boss_loot:' || f.boss_id); end if;
  if (loot->>'material')::int > 0 then
    update public.km_wallet set material = material + (loot->>'material')::int where character_id = ch.id returning material into mat;
    insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note)
      values (ch.id, rid, 'material', (loot->>'material')::int, mat, 'boss_loot:' || f.boss_id);
  end if;
  if loot->'gear' <> 'null'::jsonb then
    loc := km_private.grant_item(ch.id, 'gear.' || (loot->'gear'->>'slot') || '.t' || (loot->'gear'->>'tier'), rid);
    update public.km_item set attrs = loot->'gear' || jsonb_build_object('source', f.dungeon, 'boss_id', f.boss_id)
     where receipt_id = rid and code like 'gear.%';
  end if;
  for e in select jsonb_array_elements_text(loot->'extras') loop
    perform km_private.grant_item(ch.id, 'mat.' || e, rid);
  end loop;
  insert into public.km_loot_log(character_id, receipt_id, dungeon, region_id, boss_id, generation, loot_version, draw, loot)
    values (ch.id, rid, f.dungeon, a.region_id, f.boss_id, f.generation, c->>'loot_version', u, loot);
  res := jsonb_build_object('ok', true, 'receipt', rid, 'outcome', 'won', 'loot', loot, 'gear_location', loc,
    'refresh_card', card, 'respawn_s', case when f.dungeon <> 'b3' then b.respawn_s end);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

-- Yenileme kartı: B1/B2'de ölü tek bir spawn'ı hemen hazır yapar. Hak, ücret ya da B3'ü atlatamaz. Kart ve spawn birlikte (atomik).
create or replace function public.km_boss_card_use(p_character uuid, p_dungeon text, p_boss_id text, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_dungeon, p_boss_id)); prev jsonb; ch public.km_character;
  sp public.km_boss_spawn; t timestamptz := km_private.now(); rid uuid := gen_random_uuid(); res jsonb; left_c integer;
begin
  perform km_private.rate_check(uid, 'boss_card');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'boss_card', h);
  if prev is not null then return prev; end if;
  if p_dungeon not in ('b1','b2') then raise exception 'KM_INPUT: kart yalnız B1/B2 spawn için' using errcode = '22023'; end if;
  select * into sp from public.km_boss_spawn where character_id = ch.id and dungeon = p_dungeon and boss_id = p_boss_id for update;
  if not found or sp.ready_at <= t then raise exception 'KM_INPUT: boss zaten hazır' using errcode = '22023'; end if;
  if ch.refresh_cards < 1 then raise exception 'KM_NO_TICKET: yenileme kartı yok' using errcode = 'P0402'; end if;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result)
    values (rid, uid, ch.id, 'boss_card', p_idem, h, '{}'::jsonb);
  update public.km_character set refresh_cards = refresh_cards - 1 where id = ch.id returning refresh_cards into left_c;
  update public.km_boss_spawn set ready_at = t where character_id = ch.id and dungeon = p_dungeon and boss_id = p_boss_id;
  insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note)
    values (ch.id, rid, 'card', -1, left_c, p_dungeon || ':' || p_boss_id || ':g' || sp.generation);
  res := jsonb_build_object('ok', true, 'receipt', rid, 'boss_id', p_boss_id, 'generation', sp.generation, 'cards', left_c);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

create or replace function public.km_server_time()
returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('now', km_private.now(), 'day', km_private.day(km_private.now()),
    'week', km_private.week(km_private.day(km_private.now())), 'api', '1.3')
$$;

revoke all on all functions in schema km_private from public, anon, authenticated;
revoke all on function public.km_boss_admit(uuid, text, text, text), public.km_boss_leave(uuid),
  public.km_boss_fight_start(uuid, text), public.km_boss_fight_finish(uuid, text, text),
  public.km_boss_card_use(uuid, text, text, text) from public, anon;
grant execute on function public.km_boss_admit(uuid, text, text, text), public.km_boss_leave(uuid),
  public.km_boss_fight_start(uuid, text), public.km_boss_fight_finish(uuid, text, text),
  public.km_boss_card_use(uuid, text, text, text) to authenticated;

commit;
