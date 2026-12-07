-- C02 ADAY (online/ DIŞINDA): Peri boss kapısı ve Peri ganimet kademesi. Kesin değil: O-C02-P1.
-- Kaynak 0004 SHA256 89db9f93161189439089fe0a89ae780e1385a41e5070087f8c1c96352c6eafb4; üretici qa/C02-Boss-Zindan/server/gen_c02_sql.py.
-- Kural: Peri bossu (boss-v2 KM-B501/502/503) savaşı Peri eşiği ister; düşen ekipman kademesi boss'a bağlı Peri kademesi
-- (K25–K28). Yıldız/nadirlik/yuva/altın/malzeme loot_roll'dan aynen gelir. Peri dışı bosslar birebir değişmez.
begin;
update km_private.config set value = value || jsonb_build_object('peri_rules', '{"KM-B501":{"peri":1,"tiers":[[1,25]]},"KM-B502":{"peri":25,"tiers":[[25,26],[50,27]]},"KM-B503":{"peri":75,"tiers":[[75,28]]}}'::jsonb,
  'peri_rules_status', 'ADAY O-C02-P1: Peri eşikleri ve kademe eşlemesi kullanıcı onayı bekler') where key = 'boss';
update km_private.config set value = value || '{"peri_tier_req":{"25":25,"26":50,"27":75,"28":100}}'::jsonb where key = 'gear_rules';

create or replace function km_private.peri_boss_need(p_boss text) returns integer
language sql stable security definer set search_path = '' as $$
  select coalesce((km_private.cfg('boss')->'peri_rules'->p_boss->>'peri')::int, 0)
$$;
create or replace function km_private.peri_boss_tier(p_boss text, p_peri integer) returns integer
language sql stable security definer set search_path = '' as $$
  select coalesce(max((t->>1)::int) filter (where (t->>0)::int <= p_peri), 0)
  from jsonb_array_elements(coalesce(km_private.cfg('boss')->'peri_rules'->p_boss->'tiers', '[]'::jsonb)) t
$$;
create or replace function km_private.peri_loot(p_loot jsonb, p_boss text, p_peri integer) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare t integer;
begin
  if km_private.peri_boss_need(p_boss) = 0 or p_loot->'gear' is null or p_loot->'gear' = 'null'::jsonb then return p_loot; end if;
  t := km_private.peri_boss_tier(p_boss, p_peri);
  if t = 0 then return jsonb_set(jsonb_set(p_loot, '{gear}', 'null'::jsonb), '{tier}', '0'::jsonb); end if;
  return jsonb_set(jsonb_set(p_loot, '{tier}', to_jsonb(t)), '{gear,tier}', to_jsonb(t));
end $$;
revoke all on function km_private.peri_boss_need(text), km_private.peri_boss_tier(text, integer),
  km_private.peri_loot(jsonb, text, integer) from public, anon, authenticated;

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
  if km_private.peri_boss_need(p_boss_id) > ch.peri_level then  -- C02 ADAY: Peri boss kapısı
    raise exception 'KM_LOCKED: Peri % gerekir', km_private.peri_boss_need(p_boss_id) using errcode = 'P0403';
  end if;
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
  loot := km_private.peri_loot(loot, f.boss_id, ch.peri_level);  -- C02 ADAY: Peri kademesi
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
commit;
