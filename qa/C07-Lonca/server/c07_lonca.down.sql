-- C07 adayını geri alır (yalnız C07 nesneleri). km_item / km_ledger / km_daily_usage / km_weekly_usage geçmişi KALIR.
-- Uyarı: depodaki eşyalar lonca malıdır; down yalnız test ortamı içindir (canlıda yıkıcı migration yok).
drop trigger if exists km_guild_task_boss on public.km_loot_log;
drop trigger if exists km_guild_task_run on public.km_run;
do $$ declare f text; begin
  for f in select p.oid::regprocedure::text from pg_proc p join pg_namespace n on n.oid = p.pronamespace
    where (n.nspname = 'public' and p.proname like 'km\_guild\_%') or (n.nspname = 'km_private' and (p.proname like 'g\_%' or p.proname like 'trg\_guild\_%')) loop
    execute 'drop function ' || f || ' cascade';
  end loop; end $$;
drop table if exists public.km_guild_boss_hit, public.km_guild_boss, public.km_guild_task, public.km_guild_ledger, public.km_guild_withdraw,
  public.km_guild_depot, public.km_guild_contrib, public.km_guild_application, public.km_guild_member, public.km_guild cascade;
delete from km_private.config where key = 'guild';
