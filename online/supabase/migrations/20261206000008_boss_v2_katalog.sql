-- V30 TASLAK (O40): Sv151–500 ve Peri boss aileleri — ayrı katalog sürümü 'boss-v2'. CANLI KATALOG DEĞİŞMEZ:
-- km_private.config.boss.catalog_version 'boss-v1' kalır; 'boss-v2' yalnız onaydan sonra seçilir.
-- Adlar özgün (KFS adı yok). Yeniden doğma Sv150 3600 sn'den Sv400+ 7200 sn'ye (TASLAK, sim: V30-Ekonomi/plan_v30.json).
-- Her ailenin B2 havuzunda bir evrim özü (pet_evo/mount_evo/wing_essence) bulunur: yoldaş evrimi (O41) tüketicisi.
insert into public.km_boss_catalog(catalog_version, boss_id, family, name, level, respawn_s, region_id, b2_extras)
select 'boss-v2', boss_id, family, name, level, respawn_s, region_id, b2_extras from public.km_boss_catalog where catalog_version = 'boss-v1';

insert into public.km_boss_catalog(catalog_version, boss_id, family, name, level, respawn_s, region_id, b2_extras, in_b3) values
  ('boss-v2','KM-B160','embermaw', 'Kor Ağızlı',          160, 3600, 3, '{upgrade_stone,pet_evo}', true),
  ('boss-v2','KM-B175','ashwyrm',  'Kül Yılanı',          175, 3900, 3, '{gem,wing_essence}', true),
  ('boss-v2','KM-B190','cinderhulk','Kıvılcım Gövdesi',   190, 4200, 3, '{upgrade_stone,mount_evo}', true),
  ('boss-v2','KM-B200','plateau',  'Yayla Bekçisi',       200, 4500, 3, '{gem,pet_evo}', true),
  ('boss-v2','KM-B220','shardling','Kırık Kristal',       220, 4800, 4, '{upgrade_stone,wing_essence}', true),
  ('boss-v2','KM-B240','prism',    'Prizma Avcısı',       240, 5100, 4, '{gem,mount_evo}', true),
  ('boss-v2','KM-B260','geode',    'Jeot Kalkanı',        260, 5400, 4, '{upgrade_stone,pet_evo}', true),
  ('boss-v2','KM-B280','resonant', 'Yankı Taşı',          280, 5700, 4, '{gem,wing_essence}', true),
  ('boss-v2','KM-B300','deepheart','Derin Kalp',          300, 6000, 4, '{upgrade_stone,mount_evo}', true),
  ('boss-v2','KM-B320','fogwarden','Sis Muhafızı',        320, 6300, 5, '{gem,pet_evo}', true),
  ('boss-v2','KM-B340','mistlance','Pus Mızrağı',         340, 6600, 5, '{upgrade_stone,wing_essence}', true),
  ('boss-v2','KM-B360','rampart',  'Sur Hayaleti',        360, 6900, 5, '{gem,mount_evo}', true),
  ('boss-v2','KM-B380','bellward', 'Çan Nöbetçisi',       380, 7200, 5, '{upgrade_stone,pet_evo}', true),
  ('boss-v2','KM-B400','keepking', 'Kale Efendisi',       400, 7200, 5, '{gem,wing_essence}', true),
  ('boss-v2','KM-B420','sealbreak','Mühür Kıran',         420, 7200, 6, '{upgrade_stone,mount_evo}', true),
  ('boss-v2','KM-B440','lastrune', 'Son Rün',             440, 7200, 6, '{gem,pet_evo}', true),
  ('boss-v2','KM-B460','voidbind', 'Boşluk Bağı',         460, 7200, 6, '{upgrade_stone,wing_essence}', true),
  ('boss-v2','KM-B480','oathless', 'Yeminsiz',            480, 7200, 6, '{gem,mount_evo}', true),
  ('boss-v2','KM-B500','sealcore', 'Mühür Çekirdeği',     500, 7200, 6, '{upgrade_stone,pet_evo}', true),
  -- Peri Diyarı: bölge needs_peri; B3'e kapalı (B3 girişi Peri koşulunu denetlemez)
  ('boss-v2','KM-B501','fairyroot','Peri Kökü',           500, 7200, 7, '{wing_essence,pet_evo}', false),
  ('boss-v2','KM-B502','dewlight', 'Çiy Işığı',           500, 7200, 7, '{mount_evo,gem}', false),
  ('boss-v2','KM-B503','moonmoth', 'Ay Pervanesi',        500, 7200, 7, '{wing_essence,upgrade_stone}', false);

update km_private.config set value = value || '{"catalog_v2":"boss-v2","catalog_v2_status":"TASLAK O40 — onaysız seçilmez"}'::jsonb where key = 'boss';
