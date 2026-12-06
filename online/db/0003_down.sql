-- YALNIZ TEST/STAGING: migration 0003'ü (Sınav Mührü, API v1.2) geri alır ve 0002 durumuna döner.
-- Önce bu dosya, sonra 0002_down.sql çalıştırılır. Canlıda geri dönüş = istemci `online` bayrağını kapatmak.
begin;
drop function if exists public.km_seal_buy(uuid, text), public.km_run_reserve_ticket(uuid, text, integer, text);
drop function if exists public.km_run_reserve(uuid, text, integer, text);
alter function km_private.km_run_reserve_base(uuid, text, integer, text) set schema public;
alter function public.km_run_reserve_base(uuid, text, integer, text) rename to km_run_reserve;
revoke all on function public.km_run_reserve(uuid, text, integer, text) from public, anon;
grant execute on function public.km_run_reserve(uuid, text, integer, text) to authenticated;
drop function if exists km_private.assert_xp_open(uuid, uuid), km_private.xp_content_open(public.km_character);
alter table public.km_character drop column if exists seal_tickets;
delete from km_private.config where key = 'exam_seal';
delete from public.km_daily_usage where content_code = 'seal_buy' or content_code like '%:ticket';
create or replace function public.km_server_time()
returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('now', km_private.now(), 'day', km_private.day(km_private.now()),
    'week', km_private.week(km_private.day(km_private.now())), 'api', '1.1')
$$;
commit;
