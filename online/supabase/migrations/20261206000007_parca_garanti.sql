-- V30 TASLAK (O39): B ganimet modeli — Kadim parça biriktirme + kişisel garanti sayacı (yalnız B3 zaferleri).
-- Değerler km_private.config 'loot_model' içinde; VARSAYILAN KAPALI. N ve garanti eşiği kullanıcı onayıyla açılır
-- (qa/KFS-222-Denetim/V30-Ekonomi/EKONOMI_V30.md simülasyonu). Ödeme yok; VIP bu modele ek hak vermez.
-- Güvenlik: tüm yazımlar SECURITY DEFINER RPC/tetikleyiciden; istemci tablo yazamaz; idempotent makbuz.

insert into km_private.config(key, value) values
  ('loot_model', '{"enabled":false,"fragment_n":5,"pity_runs":null,"status":"TASLAK O39",
    "note":"Kadim (≥1★) kuşanılmayan eşya → aynı yıldızın parçası; N parça → hedef yuvaya o yıldız. Garanti: B3 zaferinde Kadim düşmezse sayaç +1; eşikte hedef yuvaya Kadim (yasal en yüksek − 1, en az 1★)."}');

alter table public.km_ledger drop constraint km_ledger_kind_check;
alter table public.km_ledger add constraint km_ledger_kind_check
  check (kind in ('gold','xp','xp_bank','xp_clipped','item','entry','material','ticket','card','fragment','pity'));

create table public.km_gear_fragment (
  character_id uuid not null references public.km_character(id) on delete cascade,
  star smallint not null check (star between 1 and 5),
  count integer not null default 0 check (count between 0 and 1000000),
  primary key (character_id, star)
);
create table public.km_loot_pity (
  character_id uuid primary key references public.km_character(id) on delete cascade,
  target_slot text,
  b3_runs integer not null default 0 check (b3_runs >= 0),
  granted integer not null default 0 check (granted >= 0),
  updated_at timestamptz not null default now()
);
alter table public.km_gear_fragment enable row level security;
alter table public.km_loot_pity enable row level security;
revoke all on public.km_gear_fragment, public.km_loot_pity from anon, authenticated;
grant select on public.km_gear_fragment, public.km_loot_pity to authenticated;
create policy own_read on public.km_gear_fragment for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));
create policy own_read on public.km_loot_pity for select to authenticated
  using (exists (select 1 from public.km_character c where c.id = character_id and c.user_id = (select auth.uid())));

-- Kademede yasal en yüksek yıldız (gear_rules.star_min_tier).
create or replace function km_private.max_star(p_tier integer) returns integer
language sql stable security definer set search_path = '' as $$
  select coalesce(max(i), 0)::int from (select km_private.cfg('gear_rules') g) x,
    jsonb_array_elements_text(g->'star_min_tier') with ordinality as t(m, i) where m::int <= p_tier
$$;

create or replace function km_private.loot_model() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare m jsonb := km_private.cfg('loot_model');
begin
  if m is null or not coalesce((m->>'enabled')::boolean, false) then
    raise exception 'KM_DISABLED: parça modeli kapalı (O39 onayı bekliyor)' using errcode = 'P0403';
  end if;
  return m;
end $$;

-- Kadim hedef eşya üretir (kademe = karakter seviyesi; Peri karakteri Sv500 kademesinde).
create or replace function km_private.grant_kadim(p_char uuid, p_slot text, p_star integer, p_receipt uuid, p_source text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare ch public.km_character; t integer; g jsonb := km_private.cfg('gear_rules'); loc text; a jsonb;
begin
  select * into ch from public.km_character where id = p_char;
  t := km_private.tier_for_level(ch.level);
  if p_star < 1 or p_star > km_private.max_star(t) then
    raise exception 'KM_LOCKED: R% kademesinde %★ yasal değil', t, p_star using errcode = 'P0403';
  end if;
  loc := km_private.grant_item(p_char, 'gear.' || p_slot || '.t' || t, p_receipt);
  a := jsonb_build_object('slot', p_slot, 'tier', t, 'rarity', 5, 'stars', p_star, 'req', (g->'tier_req'->>t)::int, 'source', p_source);
  update public.km_item set attrs = a where receipt_id = p_receipt and code = 'gear.' || p_slot || '.t' || t and attrs = '{}'::jsonb;
  return a || jsonb_build_object('location', loc);
end $$;

-- Hedef yuva (parça üretimi ve garanti bu yuvaya). Model kapalıyken de seçilebilir (sayaç kapalıyken işlemez).
create or replace function public.km_gear_target_set(p_character uuid, p_slot text, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); ch public.km_character; h text := md5(concat_ws('|', p_character, p_slot)); prev jsonb;
  rid uuid := gen_random_uuid(); res jsonb;
begin
  perform km_private.rate_check(uid, 'gear_target');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'gear_target', h); if prev is not null then return prev; end if;
  if not (km_private.cfg('gear_rules')->'slots') ? p_slot then raise exception 'KM_INPUT: yuva' using errcode = '22023'; end if;
  insert into public.km_loot_pity(character_id, target_slot) values (ch.id, p_slot)
    on conflict (character_id) do update set target_slot = excluded.target_slot, updated_at = now();
  res := jsonb_build_object('ok', true, 'target_slot', p_slot);
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result) values (rid, uid, ch.id, 'gear_target', p_idem, h, res);
  return res;
end $$;

-- Kuşanılmayan Kadim (≥1★) ekipmanı parçaya çevirir. Kuşanılmış ya da Kadim olmayan eşya reddedilir.
create or replace function public.km_gear_salvage(p_character uuid, p_item uuid, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); ch public.km_character; h text := md5(concat_ws('|', p_character, p_item)); prev jsonb;
  it public.km_item; st integer; rid uuid := gen_random_uuid(); n integer; res jsonb;
begin
  perform km_private.rate_check(uid, 'gear_salvage');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'gear_salvage', h); if prev is not null then return prev; end if;
  perform km_private.loot_model();
  select * into it from public.km_item where id = p_item and character_id = ch.id for update;
  if not found then raise exception 'KM_FORBIDDEN: eşya yok ya da size ait değil' using errcode = '42501'; end if;
  if it.location not in ('bag', 'depot') then raise exception 'KM_CONFLICT: kuşanılmış/postadaki eşya parçalanamaz' using errcode = 'P0409'; end if;
  st := coalesce((it.attrs->>'stars')::int, 0);
  if it.code !~ '^gear\.' or coalesce((it.attrs->>'rarity')::int, 0) <> 5 or st < 1 or st > 5 then
    raise exception 'KM_INPUT: yalnız Kadim (en az 1★) ekipman parçalanır' using errcode = '22023';
  end if;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result) values (rid, uid, ch.id, 'gear_salvage', p_idem, h, '{}'::jsonb);
  delete from public.km_item where id = it.id;
  insert into public.km_gear_fragment(character_id, star, count) values (ch.id, st, 1)
    on conflict (character_id, star) do update set count = public.km_gear_fragment.count + 1 returning count into n;
  insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note) values (ch.id, rid, 'item', -1, null, it.code || ':salvage');
  insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note) values (ch.id, rid, 'fragment', 1, n, 'star' || st);
  res := jsonb_build_object('ok', true, 'receipt', rid, 'star', st, 'fragments', n);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

-- N parça → hedef yuvaya aynı yıldızda Kadim (kademede yasal olmalı).
create or replace function public.km_gear_fragment_craft(p_character uuid, p_star integer, p_idem text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare uid uuid := km_private.uid(); ch public.km_character; h text := md5(concat_ws('|', p_character, p_star)); prev jsonb;
  m jsonb; n integer; have integer; tgt text; rid uuid := gen_random_uuid(); a jsonb; res jsonb;
begin
  perform km_private.rate_check(uid, 'gear_craft');
  ch := km_private.lock_character(uid, p_character);
  prev := km_private.replay(uid, p_idem, 'gear_craft', h); if prev is not null then return prev; end if;
  m := km_private.loot_model(); n := (m->>'fragment_n')::int;
  if p_star is null or p_star < 1 or p_star > 5 then raise exception 'KM_INPUT: yıldız' using errcode = '22023'; end if;
  select target_slot into tgt from public.km_loot_pity where character_id = ch.id;
  if tgt is null then raise exception 'KM_INPUT: önce hedef yuva seçilmeli' using errcode = '22023'; end if;
  select count into have from public.km_gear_fragment where character_id = ch.id and star = p_star for update;
  if coalesce(have, 0) < n then raise exception 'KM_FUNDS: parça yetersiz (%/%)', coalesce(have, 0), n using errcode = 'P0402'; end if;
  insert into public.km_receipt(id, user_id, character_id, op, idem_key, args_hash, result) values (rid, uid, ch.id, 'gear_craft', p_idem, h, '{}'::jsonb);
  a := km_private.grant_kadim(ch.id, tgt, p_star, rid, 'fragment');   -- yasal değilse istisna → tüm işlem geri alınır
  update public.km_gear_fragment set count = count - n where character_id = ch.id and star = p_star;
  insert into public.km_ledger(character_id, receipt_id, kind, delta, balance_after, note) values (ch.id, rid, 'fragment', -n, have - n, 'craft star' || p_star);
  res := jsonb_build_object('ok', true, 'receipt', rid, 'gear', a, 'fragments', have - n);
  update public.km_receipt set result = res where id = rid;
  return res;
end $$;

-- Garanti sayacı: her B3 zaferinin ganimet kaydında çalışır (aynı işlem içinde, aynı makbuz).
create or replace function km_private.pity_on_loot() returns trigger
language plpgsql security definer set search_path = '' as $$
declare m jsonb := km_private.cfg('loot_model'); p public.km_loot_pity; t integer; st integer; ch public.km_character;
begin
  if new.dungeon <> 'b3' or m is null or not coalesce((m->>'enabled')::boolean, false) or m->'pity_runs' is null
     or jsonb_typeof(m->'pity_runs') <> 'number' then return new; end if;
  insert into public.km_loot_pity(character_id) values (new.character_id) on conflict (character_id) do nothing;
  select * into p from public.km_loot_pity where character_id = new.character_id for update;
  if coalesce((new.loot->'gear'->>'rarity')::int, 0) = 5 then
    update public.km_loot_pity set b3_runs = 0, updated_at = now() where character_id = new.character_id; return new;
  end if;
  if p.b3_runs + 1 < (m->>'pity_runs')::int or p.target_slot is null then
    update public.km_loot_pity set b3_runs = b3_runs + 1, updated_at = now() where character_id = new.character_id; return new;
  end if;
  select * into ch from public.km_character where id = new.character_id;
  t := km_private.tier_for_level(ch.level); st := greatest(1, km_private.max_star(t) - 1);
  if km_private.max_star(t) < 1 then                     -- R1–R2: yıldız yasal değil, sayaç bekler
    update public.km_loot_pity set b3_runs = b3_runs + 1, updated_at = now() where character_id = new.character_id; return new;
  end if;
  perform km_private.grant_kadim(new.character_id, p.target_slot, st, new.receipt_id, 'pity');
  update public.km_loot_pity set b3_runs = 0, granted = granted + 1, updated_at = now() where character_id = new.character_id;
  insert into public.km_ledger(character_id, receipt_id, kind, delta, note) values (new.character_id, new.receipt_id, 'pity', 1, p.target_slot || ':' || st || '★');
  return new;
end $$;
create trigger km_loot_log_pity after insert on public.km_loot_log for each row execute function km_private.pity_on_loot();

revoke all on function km_private.max_star(integer), km_private.loot_model(), km_private.grant_kadim(uuid, text, integer, uuid, text),
  km_private.pity_on_loot() from public, anon, authenticated;
revoke all on function public.km_gear_target_set(uuid, text, text), public.km_gear_salvage(uuid, uuid, text),
  public.km_gear_fragment_craft(uuid, integer, text) from public, anon;
grant execute on function public.km_gear_target_set(uuid, text, text), public.km_gear_salvage(uuid, uuid, text),
  public.km_gear_fragment_craft(uuid, integer, text) to authenticated;
