-- YALNIZ TEST/STAGING: migration 0002'yi geri alır (0001 durumuna). Canlıda geri dönüş = istemci `online` bayrağını kapatmak.
begin;
drop function if exists public.km_run_checkpoint(uuid, jsonb), public.km_run_state(uuid), public.km_run_finish(uuid, text, jsonb, text),
  public.km_peri_ascend(uuid, text), public.km_import_preview(jsonb), public.km_import_commit(integer, jsonb, text),
  public.km_session_open(text), public.km_save_profile(uuid, bigint, jsonb, bigint);
drop function if exists km_private.ingest(uuid, jsonb, integer), km_private.import_plan(jsonb), km_private.run_for_owner(uuid, uuid),
  km_private.wave_spec(text, jsonb, integer, integer), km_private.tier_level(jsonb, integer), km_private.dps_ceiling(text, integer, integer),
  km_private.base_attack(text, integer, integer), km_private.week(integer);
drop table if exists public.km_online_session, public.km_weekly_usage;
alter table public.km_run drop column if exists cur_wave, drop column if exists wave_start_ms, drop column if exists wave_mask,
  drop column if exists last_t, drop column if exists anomalies, drop column if exists dps_ceiling, drop column if exists events;
alter table public.km_content_run drop column if exists kind, drop column if exists weekly_free, drop column if exists rules;
alter table public.km_account drop column if exists imported_at, drop column if exists import_receipt;
alter table public.km_character drop column if exists peri_xp;
delete from km_private.config where key in ('xpdungeon','xparena','class_attack','combat_ceiling','peri','import');
-- km_server_time 0002'de km_private.week'i çağırıyordu; 0001 tanımına dön.
create or replace function public.km_server_time()
returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('now', km_private.now(), 'day', km_private.day(km_private.now()), 'api', 1)
$$;
commit;
-- Not: 0001 RPC'lerini (eski imzalar) geri yüklemek için 0001 dosyasındaki fonksiyon tanımları yeniden çalıştırılır.
