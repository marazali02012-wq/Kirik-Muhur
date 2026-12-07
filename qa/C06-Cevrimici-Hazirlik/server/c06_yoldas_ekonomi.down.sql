-- C06 adayını geri alır (yalnız C06 nesneleri; 0001–0008 verisine dokunmaz). km_daily_usage / km_weekly_usage içindeki
-- 'shop:*' satırları ve km_ledger'daki 'shop:*' / 'comp_*' altın kayıtları defter geçmişi olarak KALIR (silme yok).
drop trigger if exists km_comp_boss_drop on public.km_loot_log;
drop function if exists km_private.trg_comp_boss_drop();
drop function if exists public.km_comp_shop_buy(uuid, text, text), public.km_comp_equip(uuid, uuid, text), public.km_comp_unequip(uuid, text, text),
  public.km_comp_enhance(uuid, uuid, text), public.km_comp_fuse(uuid, uuid, text), public.km_comp_dismantle(uuid, uuid, text),
  public.km_mount_gear_up(uuid, text, text);
drop function if exists km_private.comp_quota(uuid, text, int, int), km_private.comp_roll_item(uuid, integer, uuid, text),
  km_private.comp_finish(uuid, jsonb), km_private.comp_receipt(uuid, uuid, text, text, text), km_private.comp_log(uuid, uuid, text, bigint, text),
  km_private.comp_state(uuid), km_private.comp_unit(integer);
drop table if exists public.km_comp_ledger, public.km_consumable, public.km_comp_state, public.km_comp_item;
delete from km_private.config where key = 'companion';
