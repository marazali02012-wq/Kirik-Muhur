-- C01 ADAY (07.12.2026) — boss/garanti doğrudan ekipmanında yıldız yalnız 2★ (1★ yok); 3★ ve üstü yalnız füzyon.
-- Parça üretimi (O39, kapalı) boss ganimeti değildir: 1★/2★ üretebilir, 3★+ reddedilir; parçalar silinmez.
-- Kullanıcı kararı: docs/KFS_FUZYON_KURALLARI_2026-12-07.md. Bu dosya online/supabase/migrations içine
-- KONMADI (ChatGPT P0 alanı). Sıralı entegrasyon onayıyla 20261206000008'den sonra uygulanır.
-- Değişen: km_private.loot_roll (B1/B2/B3 zar), grant_kadim (parça/garanti), pity_on_loot (garanti yıldızı).
-- Fonksiyon gövdeleri 0004/0007'deki ile birebir; yalnız işaretli C01 satırları eklendi. Geri alma: c01_yildiz_siniri.down.sql.
-- Var olan km_item kayıtlarına dokunulmaz (eski 3–5★ eşya silinmez/düşürülmez).

update km_private.config set value = value || '{"direct_star_cap":2,"direct_star_cap_source":"C01 kullanıcı kararı 07.12.2026"}'::jsonb
  where key = 'gear_rules';

create or replace function km_private.direct_star_cap() returns integer
language sql stable security definer set search_path = '' as $$
  select coalesce((km_private.cfg('gear_rules')->>'direct_star_cap')::int, 2)
$$;
revoke all on function km_private.direct_star_cap() from public, anon, authenticated;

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
      -- C01: doğrudan ganimette yıldızlı ekipman yalnız 2★ (1★ ve 3–5★ yok); 2★ yasal değilse (K<4) yıldızsız Kadim.
      star := case when star = 0 then 0 when tier >= (g->'star_min_tier'->>1)::int then km_private.direct_star_cap() else 0 end;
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

create or replace function km_private.grant_kadim(p_char uuid, p_slot text, p_star integer, p_receipt uuid, p_source text)
returns jsonb
language plpgsql security definer set search_path = '' as $$
declare ch public.km_character; t integer; g jsonb := km_private.cfg('gear_rules'); loc text; a jsonb;
begin
  select * into ch from public.km_character where id = p_char;
  t := km_private.tier_for_level(ch.level);
  if p_star > km_private.direct_star_cap() then          -- C01: parça/garanti doğrudan üretim, 3★+ yalnız füzyon
    raise exception 'KM_LOCKED: doğrudan %★ yasak (en çok %★, üstü yalnız füzyon)', p_star, km_private.direct_star_cap() using errcode = 'P0403';
  end if;
  if p_star < 1 or p_star > km_private.max_star(t) then
    raise exception 'KM_LOCKED: R% kademesinde %★ yasal değil', t, p_star using errcode = 'P0403';
  end if;
  loc := km_private.grant_item(p_char, 'gear.' || p_slot || '.t' || t, p_receipt);
  a := jsonb_build_object('slot', p_slot, 'tier', t, 'rarity', 5, 'stars', p_star, 'req', (g->'tier_req'->>t)::int, 'source', p_source);
  update public.km_item set attrs = a where receipt_id = p_receipt and code = 'gear.' || p_slot || '.t' || t and attrs = '{}'::jsonb;
  return a || jsonb_build_object('location', loc);
end $$;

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
  t := km_private.tier_for_level(ch.level); st := km_private.direct_star_cap();  -- C01: garanti yalnız 2★
  if km_private.max_star(t) < 2 then                     -- C01: 2★ yasal değil (K<4), sayaç bekler
    update public.km_loot_pity set b3_runs = b3_runs + 1, updated_at = now() where character_id = new.character_id; return new;
  end if;
  perform km_private.grant_kadim(new.character_id, p.target_slot, st, new.receipt_id, 'pity');
  update public.km_loot_pity set b3_runs = 0, granted = granted + 1, updated_at = now() where character_id = new.character_id;
  insert into public.km_ledger(character_id, receipt_id, kind, delta, note) values (new.character_id, new.receipt_id, 'pity', 1, p.target_slot || ':' || st || '★');
  return new;
end $$;
