"""Migration 0005 (V29: tavansız XP + seviye sıralaması) üreticisi. km_run_finish 0002'den birebir alınır; yalnız XP Zindanı
öldürme başına satırı değişir (tek eşleşme doğrulanır). usage: python3 tools/gen_0005_v29.py"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); MIG = os.path.join(HERE, '..', 'supabase', 'migrations')
M2 = open(os.path.join(MIG, '20261206000002_combat_weekly_peri_import_session.sql'), encoding='utf-8').read()
def fn(text, name):
    m = re.search(r'create (or replace )?function ' + re.escape(name) + r'\(', text); assert m, name
    end = text.index('end $$;', m.start()) + len('end $$;')
    return 'create or replace function ' + text[m.start():end].split('function ', 1)[1]
def sub(body, a, b):
    assert body.count(a) == 1, (a[:70], body.count(a)); return body.replace(a, b)
fin = fn(M2, 'public.km_run_finish')
fin = sub(fin, """      -- Önce çarp, sonra böl: NUMERIC ara yuvarlaması (ör. 3·95·0,8/9·1,5 = 37,99…) olmasın.
      xp := v_kills * greatest(1, floor(tier * 95 * (km_private.cfg('xpdungeon')->>'xp_num')::numeric
              * coalesce((c.rules->>'xp_mul')::numeric, 1) / (km_private.cfg('xpdungeon')->>'xp_den')::numeric))::bigint;""",
"""      -- V29: öldürme başına = Lt·95·0,8·zXP / K_z (K_z = ölçülen tipik zafer öldürmesi). Koşu tavanı yok.
      xp := v_kills * km_private.xpd_per_kill(c.rules, r.start_level, c.difficulty);""")
body = open(os.path.join(HERE, '0005_v29_govde.sql'), encoding='utf-8').read()
import json
need = json.load(open(os.path.join(HERE, '..', '..', 'qa', 'V29-XP-Siralama', 'v29_egri.json'), encoding='utf-8'))['need']
assert len(need) == 501 and all(need[i] > 0 for i in range(1, 500)) and need[500] == 0, 'need tablosu'
assert body.count('@@LEVEL_NEED@@') == 1 and body.count('-- @@KM_RUN_FINISH@@') == 1
sql = body.replace('-- @@KM_RUN_FINISH@@', fin).replace('@@LEVEL_NEED@@', json.dumps(need, separators=(',', ':')))
out = os.path.join(MIG, '20261206000005_v29_xp_siralama.sql'); open(out, 'w', encoding='utf-8').write(sql); print(out, len(sql))

# Geri alma (YALNIZ TEST/STAGING): 0004 durumuna döner. km_run_finish / level_cap / level_need özgün tanımları birebir alınır.
M1 = open(os.path.join(MIG, '20261206000001_foundation.sql'), encoding='utf-8').read()
def sqlfn(text, name):
    m = re.search(r'create or replace function ' + re.escape(name) + r'\(', text); assert m, name
    return text[m.start():text.index('$$;', text.index('$$', m.start()) + 2) + 3]
down = """-- YALNIZ TEST/STAGING: migration 0005'i (V29) geri alır. tools/gen_0005_v29.py üretir.
begin;
drop function if exists public.km_rank_level(integer), public.km_rank_level_me(uuid), public.km_rank_claim_reward(text, uuid, text);
drop function if exists km_private.rank_close(text), km_private.rank_items(text, integer), km_private.rank_live(),
  km_private.rank_eligible(uuid), km_private.rank_season_open(text, text, timestamptz, timestamptz, integer);
drop table if exists public.km_rank_claim, public.km_rank_snapshot, public.km_rank_season;
drop trigger if exists km_character_progress on public.km_character;
drop trigger if exists km_character_progress_log on public.km_character;
drop function if exists km_private.trg_progress(), km_private.trg_progress_log();
drop table if exists km_private.progress_log;
alter table public.km_character drop column if exists level_reached_at, drop column if exists rank_excluded;
alter table public.km_ledger alter column created_at set default now();
""" + fn(M2, 'public.km_run_finish') + "\n" + sqlfn(M1, 'km_private.level_cap') + "\n" + sqlfn(M1, 'km_private.level_need') + """
drop function if exists km_private.xpd_per_kill(jsonb, integer, integer);
delete from km_private.config where key in ('level_need', 'rank');
update km_private.config set value = value - 'rule' - 'status' || '{"status":"V26_TASLAK"}'::jsonb where key = 'level_cap';
update km_private.config set value = value - 'kref' - 'status' - 'note' where key = 'xpdungeon';
revoke all on all functions in schema km_private from public, anon, authenticated;
commit;
"""
dp = os.path.join(HERE, '..', 'db', '0005_down.sql'); open(dp, 'w', encoding='utf-8').write(down); print(dp, len(down))
