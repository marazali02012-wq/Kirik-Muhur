-- YEREL/TEST tohum verisi (yalnız `supabase db reset` ve test/local-db.sh). Canlıya uygulanmaz.
-- Görev satırları test içindir (gerçek görev tablosu N16'da HTML'den dışa aktarılacak).
-- XP Zindanı / Arenası satırları oyundaki V25 KM3132_DIFF + V26 değerleridir (V26 TASLAK, onay O1/O2 bekliyor).
insert into public.km_content_version(id, active) values ('test-v1', true) on conflict do nothing;
insert into public.km_content_mission(content_version, mission_id, prev_mission, req_level, xp, gold, item_code) values
  ('test-v1', 1, null, 1,   500,  100, 'kilic_t1'),
  ('test-v1', 2, 1,    1,  2000,  200, null),
  ('test-v1', 3, 2,   30,   100,   50, null),
  ('test-v1', 4, null, 1, 10000000, 0, null)   -- yalnız XP bankası/tavan testi için
on conflict do nothing;
-- xp_zindan: 150 sn sürekli dalga, günde 2 hak (dört zorluk ortak hak). kill_cap_per_min artık kullanılmaz (0).
insert into public.km_content_run(content_version, code, difficulty, req_level, daily_free, duration_s, xp_per_kill, kill_cap_per_min, victory_gold, kind, rules) values
  ('test-v1', 'xp_zindan', 1,   1, 2, 150, 0, 0,    0, 'xpdungeon', '{"hp_mul":1,"xp_mul":1,"tier_lv":30}'),
  ('test-v1', 'xp_zindan', 2,  30, 2, 150, 0, 0,  400, 'xpdungeon', '{"hp_mul":1.6,"xp_mul":1.25,"tier_lv":80}'),
  ('test-v1', 'xp_zindan', 3,  80, 2, 150, 0, 0, 1500, 'xpdungeon', '{"hp_mul":2.4,"xp_mul":1.5,"tier_lv":150}'),
  ('test-v1', 'xp_zindan', 4, 150, 2, 150, 0, 0, 4000, 'xpdungeon', '{"hp_mul":3.5,"xp_mul":1.8}'),
  ('test-v1', 'xp_arena',  1,   1, 3,  90, 0, 0,    0, 'xparena',   '{"hp_mul":1,"xp_mul":1,"tier_lv":30}')   -- oyunda KM3132_XPA.daily = 3
on conflict do nothing;
-- Haftalık sınır testi için (gerçek içerik değil): günde 5, haftada 3.
insert into public.km_content_run(content_version, code, difficulty, req_level, daily_free, weekly_free, duration_s, xp_per_kill, kill_cap_per_min, victory_gold, kind, rules) values
  ('test-v1', 'haftalik_test', 1, 1, 5, 3, 90, 0, 0, 10, 'xparena', '{"hp_mul":1,"xp_mul":1}')
on conflict do nothing;
