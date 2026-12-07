-- C06 SUNUCU ADAYI (İZOLE, migration 0001–0008'in üstüne; online/ klasörüne YAZILMAZ, ChatGPT A0 sırasına önerilir).
-- Kapsam: C03/C04/C05b'nin sunucuda karşılığı olmayan yetkili işlemleri.
--   * Yoldaş ekipmanı: pet eşyası (ayrı çanta), geliştirme, yıldız/nadirlik füzyonu, ayrıştırma; binek ekipmanı + Ay Kristali.
--   * Kotalı dükkân (TSİ günlük / pazartesi haftalık; sunucu saati): Yaban Hediye Kutusu, Ay Kristali, Deneyim İksiri,
--     Çiftlik Kartı. VIP haftalık Çiftlik Kartı eki YALNIZ km_vip_entitlement'tan (sunucu) okunur; istemci VIP yazamaz.
--   * Boss zaferi yoldaş ödülü: km_loot_log'a yazılan GERÇEK ödül satırına bağlı tetikleyici (km_boss_fight_finish değişmez).
-- Güvenlik: yeni tablolarda RLS + yalnız kendi satırını okuma; istemci tablo yazamaz; tüm mutasyonlar SECURITY DEFINER RPC,
--   sabit search_path, karakter kilidi, idempotent makbuz, hız sınırı. Ödeme yok; gerçek para yok.
-- Değerler ADAY ve istemci (KMC05B / KMC04) ile birebir; sözleşme testi (C6-S01) farkı yakalar.
-- Bilinen sınır: pet/binek seviyesi henüz sunucuda değil; yuva açılışı karakter seviyesiyle (yoldaş Sv × 5) sınırlanır.

insert into km_private.config(key, value) values
  ('companion', '{
    "slots":["horn","fang","eye","claw","armor"],
    "slot_open_level":{"horn":5,"fang":5,"eye":50,"claw":100,"armor":150},
    "mount_slots":["saddle","bridle","shoe","harness"],
    "mount_open_level":{"saddle":5,"bridle":50,"shoe":100,"harness":150},
    "lv_max":10,"st_max":3,"inv_cap":40,"dis":[1,2,3,5],"m_lv_max":20,
    "drop":{"gear":0.25,"cry":0.4},
    "rw":[{"sv":1,"w":[60,30,10,0]},{"sv":100,"w":[30,40,25,5]},{"sv":300,"w":[10,35,40,15]}],
    "unit":{"base":50,"per":5},
    "shop":{"box":{"u":6,"day":1,"week":5},"cry":{"u":2,"day":3,"week":15},
            "p15":{"u":4,"day":1,"week":0},"farm":{"u":12,"day":1,"week":2}},
    "vip_farm_day":[0,0,0,0,1,1,1,1,1,1,1],
    "vip_farm_week":[0,0,0,0,1,1,2,2,3,3,3],
    "cons_cap":99,"ess_cap":99999,"cry_cap":9999,
    "status":"ADAY C06 (C05b ile aynı değerler)"}');

create table public.km_comp_item (
  id uuid primary key default gen_random_uuid(),
  character_id uuid not null references public.km_character(id) on delete cascade,
  slot text not null check (slot in ('horn','fang','eye','claw','armor')),
  rarity smallint not null check (rarity between 0 and 3),
  star smallint not null default 0 check (star between 0 and 3),
  lv smallint not null default 0 check (lv between 0 and 10),
  equipped boolean not null default false,
  receipt_id uuid references public.km_receipt(id),
  created_at timestamptz not null default now()
);
create index km_comp_item_char on public.km_comp_item(character_id);
create unique index km_comp_item_one_equipped on public.km_comp_item(character_id, slot) where equipped;

create table public.km_comp_state (
  character_id uuid primary key references public.km_character(id) on delete cascade,
  essence integer not null default 0 check (essence between 0 and 99999),
  crystal integer not null default 0 check (crystal between 0 and 9999),
  saddle smallint not null default 0 check (saddle between 0 and 20),
  bridle smallint not null default 0 check (bridle between 0 and 20),
  shoe smallint not null default 0 check (shoe between 0 and 20),
  harness smallint not null default 0 check (harness between 0 and 20)
);

create table public.km_consumable (
  character_id uuid not null references public.km_character(id) on delete cascade,
  code text not null check (code in ('p15','p20','farm')),
  qty smallint not null default 0 check (qty between 0 and 99),
  primary key (character_id, code)
);

-- Yoldaş defteri: km_ledger'ın kind kısıtına dokunmamak için ayrı, aynı makbuza bağlı.
create table public.km_comp_ledger (
  id bigserial primary key,
  character_id uuid not null references public.km_character(id) on delete cascade,
  receipt_id uuid not null references public.km_receipt(id) on delete cascade,
  kind text not null check (kind in ('item','essence','crystal','consumable','mount','boss_drop')),
  delta bigint not null,
  note text,
  created_at timestamptz not null default now()
);
create index km_comp_ledger_char on public.km_comp_ledger(character_id, id);

alter table public.km_comp_item enable row level security;
alter table public.km_comp_state enable row level security;
alter table public.km_consumable enable row level security;
alter table public.km_comp_ledger enable row level security;
revoke all on public.km_comp_item, public.km_comp_state, public.km_consumable, public.km_comp_ledger from anon, authenticated;
revoke all on sequence public.km_comp_ledger_id_seq from anon, authenticated;
grant select on public.km_comp_item, public.km_comp_state, public.km_consumable, public.km_comp_ledger to authenticated;
create policy own_read on public.km_comp_item for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_comp_state for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_consumable for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_comp_ledger for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));

-- ---------------------------------------------------------------- özel yardımcılar
create or replace function km_private.comp_unit(p_level integer) returns bigint
language sql stable security definer set search_path = '' as $$
  select ((c->'unit'->>'base')::int + greatest(1, least(500, p_level)) / (c->'unit'->>'per')::int)::bigint
  from (select km_private.cfg('companion') c) x
$$;

create or replace function km_private.comp_state(p_char uuid) returns public.km_comp_state
language plpgsql security definer set search_path = '' as $$
declare r public.km_comp_state;
begin
  insert into public.km_comp_state(character_id) values (p_char) on conflict do nothing;
  select * into r from public.km_comp_state where character_id = p_char for update;
  return r;
end $$;

create or replace function km_private.comp_log(p_char uuid, p_receipt uuid, p_kind text, p_delta bigint, p_note text)
returns void language sql security definer set search_path = '' as $$
  insert into public.km_comp_ledger(character_id, receipt_id, kind, delta, note) values (p_char, p_receipt, p_kind, p_delta, p_note)
$$;

create or replace function km_private.comp_receipt(p_uid uuid, p_char uuid, p_op text, p_idem text, p_hash text) returns uuid
language plpgsql security definer set search_path = '' as $$
declare rid uuid := gen_random_uuid();
begin
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result) values (rid, p_uid, p_char, p_op, p_idem, p_hash, '{}'::jsonb);
  return rid;
end $$;

create or replace function km_private.comp_finish(p_rid uuid, p_res jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare r jsonb := p_res || jsonb_build_object('ok', true, 'receipt', p_rid);
begin
  update public.km_receipt set result = r where id = p_rid; return r;
end $$;

-- Yeni pet eşyası (sunucu zarı). Çanta doluysa eşya kaybolmaz, Yaban Özü'ne çevrilir.
create or replace function km_private.comp_roll_item(p_char uuid, p_level integer, p_receipt uuid, p_note text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  c jsonb := km_private.cfg('companion'); w jsonb; tot numeric := 0; v numeric; r int := 0; i int; s text; n int; iid uuid; e int;
begin
  select x->'w' into w from jsonb_array_elements(c->'rw') x where (x->>'sv')::int <= greatest(1, p_level) order by (x->>'sv')::int desc limit 1;
  for i in 0..3 loop tot := tot + (w->>i)::numeric; end loop;
  v := random() * tot;
  for i in 0..3 loop if v < (w->>i)::numeric then r := i; exit; end if; v := v - (w->>i)::numeric; r := i; end loop;
  s := c->'slots'->>floor(random() * jsonb_array_length(c->'slots'))::int;
  select count(*) into n from public.km_comp_item where character_id = p_char;
  if n >= (c->>'inv_cap')::int then
    e := (c->'dis'->>r)::int;
    perform km_private.comp_state(p_char);
    update public.km_comp_state set essence = least((c->>'ess_cap')::int, essence + e) where character_id = p_char;
    perform km_private.comp_log(p_char, p_receipt, 'essence', e, p_note || ':full');
    return jsonb_build_object('slot', s, 'rarity', r, 'converted_essence', e);
  end if;
  insert into public.km_comp_item(character_id, slot, rarity, receipt_id) values (p_char, s, r, p_receipt) returning id into iid;
  perform km_private.comp_log(p_char, p_receipt, 'item', 1, p_note || ':' || s || ':' || r);
  return jsonb_build_object('id', iid, 'slot', s, 'rarity', r);
end $$;

-- Ortak kota: TSİ günlük + pazartesi haftalık (km_daily_usage / km_weekly_usage; içerik kodu 'shop:<id>').
create or replace function km_private.comp_quota(p_char uuid, p_code text, p_day_cap int, p_week_cap int) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare d int := km_private.day(km_private.now()); wk int := km_private.week(km_private.day(km_private.now())); ud int; uw int;
begin
  insert into public.km_daily_usage(character_id, day, content_code, used) values (p_char, d, p_code, 0) on conflict do nothing;
  insert into public.km_weekly_usage(character_id, week, content_code, used) values (p_char, wk, p_code, 0) on conflict do nothing;
  select used into ud from public.km_daily_usage where character_id = p_char and day = d and content_code = p_code for update;
  select used into uw from public.km_weekly_usage where character_id = p_char and week = wk and content_code = p_code for update;
  if ud >= p_day_cap then raise exception 'KM_QUOTA: günlük kota doldu' using errcode = 'P0402'; end if;
  if p_week_cap > 0 and uw >= p_week_cap then raise exception 'KM_QUOTA: haftalık kota doldu' using errcode = 'P0402'; end if;
  update public.km_daily_usage set used = used + 1 where character_id = p_char and day = d and content_code = p_code;
  update public.km_weekly_usage set used = used + 1 where character_id = p_char and week = wk and content_code = p_code;
  return jsonb_build_object('day_left', p_day_cap - ud - 1, 'week_left', case when p_week_cap > 0 then p_week_cap - uw - 1 end,
    'day_cap', p_day_cap, 'week_cap', nullif(p_week_cap, 0));
end $$;

-- ---------------------------------------------------------------- RPC (istemci API v1, C06 adayı)
create or replace function public.km_comp_shop_buy(p_character uuid, p_item text, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_item)); ch public.km_character; prev jsonb; c jsonb := km_private.cfg('companion');
  it jsonb; vip int; dcap int; wcap int; price bigint; rid uuid; q jsonb; out jsonb := '{}'::jsonb; st public.km_comp_state; n int;
begin
  perform km_private.rate_check(uid, 'comp_shop_buy'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'comp_shop_buy', h); if prev is not null then return prev; end if;
  it := c->'shop'->p_item; if it is null then raise exception 'KM_INPUT: ürün yok' using errcode = '22023'; end if;
  vip := least(10, km_private.vip_of(uid));   -- VIP yalnız sunucu yetkisinden
  dcap := (it->>'day')::int; wcap := (it->>'week')::int;
  if p_item = 'farm' then dcap := dcap + (c->'vip_farm_day'->>vip)::int; wcap := wcap + (c->'vip_farm_week'->>vip)::int; end if;
  if p_item in ('box','cry') and ch.level < (c->'slot_open_level'->>'horn')::int then
    raise exception 'KM_LOCKED: yoldaş henüz açık değil' using errcode = 'P0403'; end if;
  price := (it->>'u')::bigint * km_private.comp_unit(ch.level);
  rid := km_private.comp_receipt(uid, ch.id, 'comp_shop_buy', p_idem, h);
  q := km_private.comp_quota(ch.id, 'shop:' || p_item, dcap, wcap);
  perform km_private.add_gold(ch.id, -price, rid, 'shop:' || p_item);   -- bakiye negatifse tüm işlem geri alınır
  if p_item = 'box' then out := jsonb_build_object('gear', km_private.comp_roll_item(ch.id, ch.level, rid, 'shop:box'));
  elsif p_item = 'cry' then
    st := km_private.comp_state(ch.id);
    if st.crystal >= (c->>'cry_cap')::int then raise exception 'KM_FULL: kristal sınırı' using errcode = 'P0409'; end if;
    update public.km_comp_state set crystal = crystal + 1 where character_id = ch.id;
    perform km_private.comp_log(ch.id, rid, 'crystal', 1, 'shop:cry'); out := jsonb_build_object('crystal', st.crystal + 1);
  else
    insert into public.km_consumable(character_id, code, qty) values (ch.id, p_item, 0) on conflict do nothing;
    select qty into n from public.km_consumable where character_id = ch.id and code = p_item for update;
    if n >= (c->>'cons_cap')::int then raise exception 'KM_FULL: elde en çok %', c->>'cons_cap' using errcode = 'P0409'; end if;
    update public.km_consumable set qty = qty + 1 where character_id = ch.id and code = p_item;
    perform km_private.comp_log(ch.id, rid, 'consumable', 1, 'shop:' || p_item); out := jsonb_build_object('qty', n + 1);
  end if;
  return km_private.comp_finish(rid, out || jsonb_build_object('item', p_item, 'gold_spent', price, 'vip', vip, 'quota', q));
end $$;

create or replace function public.km_comp_equip(p_character uuid, p_item uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_item)); ch public.km_character; prev jsonb; it public.km_comp_item; rid uuid;
begin
  perform km_private.rate_check(uid, 'comp_equip'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'comp_equip', h); if prev is not null then return prev; end if;
  select * into it from public.km_comp_item where id = p_item and character_id = ch.id for update;
  if not found then raise exception 'KM_FORBIDDEN: eşya yok ya da size ait değil' using errcode = '42501'; end if;
  if ch.level < (km_private.cfg('companion')->'slot_open_level'->>it.slot)::int then raise exception 'KM_LOCKED: yuva kilitli' using errcode = 'P0403'; end if;
  if it.equipped then raise exception 'KM_ALREADY: zaten takılı' using errcode = 'P0409'; end if;
  rid := km_private.comp_receipt(uid, ch.id, 'comp_equip', p_idem, h);
  update public.km_comp_item set equipped = false where character_id = ch.id and slot = it.slot and equipped;
  update public.km_comp_item set equipped = true where id = it.id;
  return km_private.comp_finish(rid, jsonb_build_object('slot', it.slot, 'item', it.id));
end $$;

create or replace function public.km_comp_unequip(p_character uuid, p_slot text, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_slot)); ch public.km_character; prev jsonb; rid uuid;
begin
  perform km_private.rate_check(uid, 'comp_unequip'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'comp_unequip', h); if prev is not null then return prev; end if;
  if not exists (select 1 from public.km_comp_item where character_id = ch.id and slot = p_slot and equipped) then
    raise exception 'KM_INPUT: yuva boş' using errcode = '22023'; end if;
  rid := km_private.comp_receipt(uid, ch.id, 'comp_unequip', p_idem, h);
  update public.km_comp_item set equipped = false where character_id = ch.id and slot = p_slot and equipped;
  return km_private.comp_finish(rid, jsonb_build_object('slot', p_slot));
end $$;

create or replace function public.km_comp_enhance(p_character uuid, p_item uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_item)); ch public.km_character; prev jsonb; it public.km_comp_item;
  st public.km_comp_state; rid uuid; g bigint; e int; c jsonb := km_private.cfg('companion');
begin
  perform km_private.rate_check(uid, 'comp_enhance'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'comp_enhance', h); if prev is not null then return prev; end if;
  select * into it from public.km_comp_item where id = p_item and character_id = ch.id for update;
  if not found then raise exception 'KM_FORBIDDEN: eşya yok ya da size ait değil' using errcode = '42501'; end if;
  if it.lv >= (c->>'lv_max')::int then raise exception 'KM_MAX: en yüksek seviye' using errcode = 'P0409'; end if;
  g := (1 + it.lv) * km_private.comp_unit(ch.level); e := 1 + it.lv / 4;
  st := km_private.comp_state(ch.id);
  if st.essence < e then raise exception 'KM_FUNDS: Yaban Özü yetersiz' using errcode = 'P0402'; end if;
  rid := km_private.comp_receipt(uid, ch.id, 'comp_enhance', p_idem, h);
  perform km_private.add_gold(ch.id, -g, rid, 'comp_enhance');
  update public.km_comp_state set essence = essence - e where character_id = ch.id;
  perform km_private.comp_log(ch.id, rid, 'essence', -e, 'enhance');
  update public.km_comp_item set lv = lv + 1 where id = it.id;
  return km_private.comp_finish(rid, jsonb_build_object('item', it.id, 'lv', it.lv + 1, 'gold_spent', g, 'essence_spent', e));
end $$;

-- Yıldız füzyonu (aynı yuva+nadirlik+yıldız, takılı olmayan en düşük seviyeli 2 eşya tüketilir; en yüksek seviye korunur)
-- 3★ ise nadirlik füzyonu (üst nadirlik 0★). Mor 3★ en üst.
create or replace function public.km_comp_fuse(p_character uuid, p_item uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_item)); ch public.km_character; prev jsonb; a public.km_comp_item;
  use uuid[]; mx int; up boolean; rid uuid; c jsonb := km_private.cfg('companion');
begin
  perform km_private.rate_check(uid, 'comp_fuse'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'comp_fuse', h); if prev is not null then return prev; end if;
  select * into a from public.km_comp_item where id = p_item and character_id = ch.id for update;
  if not found then raise exception 'KM_FORBIDDEN: eşya yok ya da size ait değil' using errcode = '42501'; end if;
  up := a.star >= (c->>'st_max')::int;
  if up and a.rarity >= 3 then raise exception 'KM_MAX: en üst nadirlik ve yıldız' using errcode = 'P0409'; end if;
  select array_agg(id), max(lv) into use, mx from (select id, lv from public.km_comp_item
    where character_id = ch.id and id <> a.id and slot = a.slot and rarity = a.rarity and star = a.star and not equipped
    order by lv, created_at limit 2 for update) x;
  if coalesce(array_length(use, 1), 0) < 2 then raise exception 'KM_NEED: aynı türden 2 eşya daha gerekir' using errcode = 'P0402'; end if;
  rid := km_private.comp_receipt(uid, ch.id, 'comp_fuse', p_idem, h);
  delete from public.km_comp_item where id = any(use);
  perform km_private.comp_log(ch.id, rid, 'item', -2, 'fuse');
  update public.km_comp_item set rarity = rarity + case when up then 1 else 0 end, star = case when up then 0 else star + 1 end,
    lv = greatest(lv, mx) where id = a.id returning * into a;
  return km_private.comp_finish(rid, jsonb_build_object('item', a.id, 'rarity', a.rarity, 'star', a.star, 'lv', a.lv, 'used', to_jsonb(use)));
end $$;

create or replace function public.km_comp_dismantle(p_character uuid, p_item uuid, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_item)); ch public.km_character; prev jsonb; it public.km_comp_item; rid uuid; e int;
  c jsonb := km_private.cfg('companion');
begin
  perform km_private.rate_check(uid, 'comp_dismantle'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'comp_dismantle', h); if prev is not null then return prev; end if;
  select * into it from public.km_comp_item where id = p_item and character_id = ch.id for update;
  if not found then raise exception 'KM_FORBIDDEN: eşya yok ya da size ait değil' using errcode = '42501'; end if;
  if it.equipped then raise exception 'KM_EQUIPPED: takılı eşya ayrıştırılamaz' using errcode = 'P0409'; end if;
  e := (c->'dis'->>it.rarity)::int * (1 + it.star) + it.lv / 2;
  rid := km_private.comp_receipt(uid, ch.id, 'comp_dismantle', p_idem, h);
  perform km_private.comp_state(ch.id);
  delete from public.km_comp_item where id = it.id;
  update public.km_comp_state set essence = least((c->>'ess_cap')::int, essence + e) where character_id = ch.id;
  perform km_private.comp_log(ch.id, rid, 'item', -1, 'dismantle'); perform km_private.comp_log(ch.id, rid, 'essence', e, 'dismantle');
  return km_private.comp_finish(rid, jsonb_build_object('item', it.id, 'essence', e));
end $$;

create or replace function public.km_mount_gear_up(p_character uuid, p_slot text, p_idem text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); h text := md5(concat_ws('|', p_character, p_slot)); ch public.km_character; prev jsonb; st public.km_comp_state; lv int;
  g bigint; cr int; rid uuid; c jsonb := km_private.cfg('companion');
begin
  perform km_private.rate_check(uid, 'mount_gear_up'); ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'mount_gear_up', h); if prev is not null then return prev; end if;
  if not (c->'mount_slots') ? coalesce(p_slot, '') then raise exception 'KM_INPUT: yuva yok' using errcode = '22023'; end if;
  if ch.level < (c->'mount_open_level'->>p_slot)::int then raise exception 'KM_LOCKED: yuva kilitli' using errcode = 'P0403'; end if;
  st := km_private.comp_state(ch.id);
  lv := (to_jsonb(st)->>p_slot)::int;
  if lv >= (c->>'m_lv_max')::int then raise exception 'KM_MAX: en yüksek seviye' using errcode = 'P0409'; end if;
  cr := 1 + lv / 5; g := (1 + lv / 2) * km_private.comp_unit(ch.level);
  if st.crystal < cr then raise exception 'KM_FUNDS: Ay Kristali yetersiz' using errcode = 'P0402'; end if;
  rid := km_private.comp_receipt(uid, ch.id, 'mount_gear_up', p_idem, h);
  perform km_private.add_gold(ch.id, -g, rid, 'mount_gear_up');
  update public.km_comp_state set crystal = crystal - cr,
    saddle = saddle + (p_slot = 'saddle')::int, bridle = bridle + (p_slot = 'bridle')::int,
    shoe = shoe + (p_slot = 'shoe')::int, harness = harness + (p_slot = 'harness')::int where character_id = ch.id;
  perform km_private.comp_log(ch.id, rid, 'crystal', -cr, 'mount:' || p_slot); perform km_private.comp_log(ch.id, rid, 'mount', 1, p_slot);
  return km_private.comp_finish(rid, jsonb_build_object('slot', p_slot, 'lv', lv + 1, 'gold_spent', g, 'crystal_spent', cr));
end $$;

-- ---------------------------------------------------------------- boss zaferi ödülü (tetikleyici)
-- km_loot_log yalnız gerçek, makbuzlu boss ödülünde yazılır (0004 km_boss_fight_finish). Aynı makbuz ikinci kez gelemez.
create or replace function km_private.trg_comp_boss_drop() returns trigger
language plpgsql security definer set search_path = '' as $$
declare c jsonb := km_private.cfg('companion'); lvl int; out jsonb := '{}'::jsonb;
begin
  if c is null then return new; end if;
  select level into lvl from public.km_character where id = new.character_id;
  if lvl < (c->'slot_open_level'->>'horn')::int then return new; end if;
  if random() < (c->'drop'->>'gear')::numeric then out := out || jsonb_build_object('gear', km_private.comp_roll_item(new.character_id, lvl, new.receipt_id, 'boss:' || new.boss_id)); end if;
  if random() < (c->'drop'->>'cry')::numeric then
    perform km_private.comp_state(new.character_id);
    update public.km_comp_state set crystal = least((c->>'cry_cap')::int, crystal + 1) where character_id = new.character_id;
    perform km_private.comp_log(new.character_id, new.receipt_id, 'crystal', 1, 'boss:' || new.boss_id); out := out || '{"crystal":1}'::jsonb;
  end if;
  if out <> '{}'::jsonb then
    -- Makbuz sonucu km_boss_fight_finish'in sonunda yeniden yazılır; ödül aynı makbuz kimliğiyle km_comp_ledger'dan okunur.
    perform km_private.comp_log(new.character_id, new.receipt_id, 'boss_drop', 1, out::text);
  end if;
  return new;
end $$;
create trigger km_comp_boss_drop after insert on public.km_loot_log for each row execute function km_private.trg_comp_boss_drop();

-- ---------------------------------------------------------------- yetkiler
revoke all on all functions in schema km_private from public, anon, authenticated;
revoke all on function public.km_comp_shop_buy(uuid, text, text), public.km_comp_equip(uuid, uuid, text), public.km_comp_unequip(uuid, text, text),
  public.km_comp_enhance(uuid, uuid, text), public.km_comp_fuse(uuid, uuid, text), public.km_comp_dismantle(uuid, uuid, text),
  public.km_mount_gear_up(uuid, text, text) from public, anon;
grant execute on function public.km_comp_shop_buy(uuid, text, text), public.km_comp_equip(uuid, uuid, text), public.km_comp_unequip(uuid, text, text),
  public.km_comp_enhance(uuid, uuid, text), public.km_comp_fuse(uuid, uuid, text), public.km_comp_dismantle(uuid, uuid, text),
  public.km_mount_gear_up(uuid, text, text) to authenticated;
