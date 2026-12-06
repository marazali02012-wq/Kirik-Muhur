-- YALNIZ TEST/STAGING: migration 0004'ü (Boss zindanları B1/B2/B3, API v1.3) geri alır ve 0003 durumuna (API v1.2) döner.
-- Sıra: 0004_down → 0003_down → 0002_down → 0001_foundation.down. Canlıda geri dönüş = istemci `online` bayrağını kapatmak.
-- Uyarı: boss ganimeti, malzeme, bilet ve kart verisi silinir (boss ile verilmiş eşyalar km_item'da kalır; attrs sütunu düşer).
begin;
drop function if exists public.km_boss_admit(uuid, text, text, text), public.km_boss_leave(uuid),
  public.km_boss_fight_start(uuid, text), public.km_boss_fight_finish(uuid, text, text),
  public.km_boss_card_use(uuid, text, text, text);
drop function if exists km_private.vip_of(uuid), km_private.b2_rights(integer), km_private.tier_for_level(integer),
  km_private.pick_weighted(integer[], numeric), km_private.boss_refresh_tickets(uuid, integer), km_private.boss_expire(uuid);
do $$ declare r record; begin
  for r in select p.oid::regprocedure sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
           where n.nspname = 'km_private' and p.proname = 'loot_roll' loop
    execute 'drop function ' || r.sig;
  end loop;
end $$;
drop table if exists public.km_loot_log, public.km_boss_fight, public.km_boss_spawn, public.km_boss_admission,
  public.km_vip_entitlement, public.km_boss_loot, public.km_boss_catalog, public.km_boss_region;
delete from public.km_ledger where kind in ('material', 'ticket', 'card');
alter table public.km_ledger drop constraint km_ledger_kind_check;
alter table public.km_ledger add constraint km_ledger_kind_check
  check (kind in ('gold','xp','xp_bank','xp_clipped','item','entry'));
alter table public.km_item drop column if exists attrs;
alter table public.km_character drop column if exists boss_tickets, drop column if exists boss_ticket_day,
  drop column if exists refresh_cards, drop column if exists boss_card_gift_day;
alter table public.km_wallet drop column if exists material;
delete from km_private.config where key in ('boss', 'gear_rules');
delete from public.km_daily_usage where content_code like 'boss_%';
create or replace function public.km_server_time()
returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('now', km_private.now(), 'day', km_private.day(km_private.now()),
    'week', km_private.week(km_private.day(km_private.now())), 'api', '1.2')
$$;
commit;
