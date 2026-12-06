-- YEREL/TEST tohum verisi. Gerçek oyun içeriği değildir; değerler test içindir (gerçek görev tablosu N16'da HTML'den dışa aktarılacak).
insert into public.km_content_version(id, active) values ('test-v1', true) on conflict do nothing;
insert into public.km_content_mission(content_version, mission_id, prev_mission, req_level, xp, gold, item_code) values
  ('test-v1', 1, null, 1,   500,  100, 'kilic_t1'),
  ('test-v1', 2, 1,    1,  2000,  200, null),
  ('test-v1', 3, 2,   30,   100,   50, null),
  ('test-v1', 4, null, 1, 10000000, 0, null)   -- yalnız XP bankası/tavan testi için
on conflict do nothing;
insert into public.km_content_run(content_version, code, difficulty, req_level, daily_free, duration_s, xp_per_kill, kill_cap_per_min, victory_gold) values
  ('test-v1', 'xp_zindan', 1, 1, 2, 150, 50, 40, 20),
  ('test-v1', 'xp_arena',  1, 1, 2,  90, 0,   0, 80)
on conflict do nothing;
