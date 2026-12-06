-- YALNIZ TEST/STAGING geri dönüşü. Oyuncu verisini siler: canlı ortamda çalıştırma.
-- Canlıda geri dönüş = istemcide `online` bayrağını kapatmak; veri korunur.
begin;
-- Önce özel şema: içindeki fonksiyonlar km_character satır tipine bağlı (0002/0003 sonrası da).
drop schema if exists km_private cascade;
drop function if exists public.km_create_character(integer, text, text, text, text),
  public.km_claim_mission(uuid, integer, text), public.km_run_reserve(uuid, text, integer, text),
  public.km_run_finish(uuid, text, integer, text), public.km_save_profile(uuid, bigint, jsonb),
  public.km_receipt_lookup(text), public.km_server_time();
-- 0002/0003 sonrasında kalan imzalar (0002_down yalnız kısmi geri alım yapar).
drop function if exists public.km_run_finish(uuid, text, jsonb, text), public.km_save_profile(uuid, bigint, jsonb, bigint),
  public.km_run_checkpoint(uuid, jsonb), public.km_run_state(uuid), public.km_peri_ascend(uuid, text), public.km_import_preview(jsonb),
  public.km_import_commit(integer, jsonb, text), public.km_session_open(text), public.km_seal_buy(uuid, text),
  public.km_run_reserve_ticket(uuid, text, integer, text);
drop table if exists public.km_online_session, public.km_weekly_usage, public.km_run, public.km_daily_usage, public.km_item, public.km_ledger, public.km_receipt,
  public.km_wallet, public.km_character, public.km_account, public.km_content_run, public.km_content_mission,
  public.km_content_version;
commit;
