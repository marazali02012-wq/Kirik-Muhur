-- YALNIZ TEST/STAGING geri dönüşü. Oyuncu verisini siler: canlı ortamda çalıştırma.
-- Canlıda geri dönüş = istemcide `online` bayrağını kapatmak; veri korunur.
begin;
drop function if exists public.km_create_character(integer, text, text, text, text),
  public.km_claim_mission(uuid, integer, text), public.km_run_reserve(uuid, text, integer, text),
  public.km_run_finish(uuid, text, integer, text), public.km_save_profile(uuid, bigint, jsonb),
  public.km_receipt_lookup(text), public.km_server_time();
drop table if exists public.km_run, public.km_daily_usage, public.km_item, public.km_ledger, public.km_receipt,
  public.km_wallet, public.km_character, public.km_account, public.km_content_run, public.km_content_mission,
  public.km_content_version;
drop schema if exists km_private cascade;
commit;
