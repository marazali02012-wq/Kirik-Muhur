"""C02 sunucu göç ADAYINI üretir (online/ DIŞINDA; ChatGPT alanı değişmez).
Kaynak: online/supabase/migrations/20261206000004_boss.sql içindeki km_boss_fight_start ve km_boss_fight_finish.
Her fonksiyona tek satır eklenir (çapa doğrulamalı); down dosyası özgün metni birebir geri yazar.
Kullanım: python3 -I gen_c02_sql.py   → c02_peri_boss.sql ve c02_peri_boss.down.sql
"""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / '../../../online/supabase/migrations/20261206000004_boss.sql'
SRC_SHA = None  # aşağıda yazdırılır; değişirse adayı yeniden üret ve test et

RULES = '{"KM-B501":{"peri":1,"tiers":[[1,25]]},"KM-B502":{"peri":25,"tiers":[[25,26],[50,27]]},"KM-B503":{"peri":75,"tiers":[[75,28]]}}'


def fn(src, name):
    i = src.index('create or replace function public.' + name + '(')
    j = src.index('end $$;', i) + len('end $$;')
    return src[i:j]


def main():
    raw = SRC.read_bytes(); src = raw.decode('utf-8')
    start, finish = fn(src, 'km_boss_fight_start'), fn(src, 'km_boss_fight_finish')
    a1 = "  if not found then raise exception 'KM_INPUT: boss yok' using errcode = '22023'; end if;\n"
    assert start.count(a1) == 1
    start2 = start.replace(a1, a1 + "  if km_private.peri_boss_need(p_boss_id) > ch.peri_level then  -- C02 ADAY: Peri boss kapısı\n"
                           "    raise exception 'KM_LOCKED: Peri % gerekir', km_private.peri_boss_need(p_boss_id) using errcode = 'P0403';\n  end if;\n")
    a2 = "  loot := km_private.loot_roll(f.dungeon, c->>'loot_version', f.boss_level, case when f.dungeon = 'b2' then b.b2_extras end, u);\n"
    assert finish.count(a2) == 1
    finish2 = finish.replace(a2, a2 + "  loot := km_private.peri_loot(loot, f.boss_id, ch.peri_level);  -- C02 ADAY: Peri kademesi\n")
    head = f"""-- C02 ADAY (online/ DIŞINDA): Peri boss kapısı ve Peri ganimet kademesi. Kesin değil: O-C02-P1.
-- Kaynak 0004 SHA256 {hashlib.sha256(raw).hexdigest()}; üretici qa/C02-Boss-Zindan/server/gen_c02_sql.py.
-- Kural: Peri bossu (boss-v2 KM-B501/502/503) savaşı Peri eşiği ister; düşen ekipman kademesi boss'a bağlı Peri kademesi
-- (K25–K28). Yıldız/nadirlik/yuva/altın/malzeme loot_roll'dan aynen gelir. Peri dışı bosslar birebir değişmez.
begin;
update km_private.config set value = value || jsonb_build_object('peri_rules', '{RULES}'::jsonb,
  'peri_rules_status', 'ADAY O-C02-P1: Peri eşikleri ve kademe eşlemesi kullanıcı onayı bekler') where key = 'boss';
update km_private.config set value = value || '{{"peri_tier_req":{{"25":25,"26":50,"27":75,"28":100}}}}'::jsonb where key = 'gear_rules';

create or replace function km_private.peri_boss_need(p_boss text) returns integer
language sql stable security definer set search_path = '' as $$
  select coalesce((km_private.cfg('boss')->'peri_rules'->p_boss->>'peri')::int, 0)
$$;
create or replace function km_private.peri_boss_tier(p_boss text, p_peri integer) returns integer
language sql stable security definer set search_path = '' as $$
  select coalesce(max((t->>1)::int) filter (where (t->>0)::int <= p_peri), 0)
  from jsonb_array_elements(coalesce(km_private.cfg('boss')->'peri_rules'->p_boss->'tiers', '[]'::jsonb)) t
$$;
create or replace function km_private.peri_loot(p_loot jsonb, p_boss text, p_peri integer) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare t integer;
begin
  if km_private.peri_boss_need(p_boss) = 0 or p_loot->'gear' is null or p_loot->'gear' = 'null'::jsonb then return p_loot; end if;
  t := km_private.peri_boss_tier(p_boss, p_peri);
  if t = 0 then return jsonb_set(jsonb_set(p_loot, '{{gear}}', 'null'::jsonb), '{{tier}}', '0'::jsonb); end if;
  return jsonb_set(jsonb_set(p_loot, '{{tier}}', to_jsonb(t)), '{{gear,tier}}', to_jsonb(t));
end $$;
revoke all on function km_private.peri_boss_need(text), km_private.peri_boss_tier(text, integer),
  km_private.peri_loot(jsonb, text, integer) from public, anon, authenticated;

"""
    (HERE / 'c02_peri_boss.sql').write_text(head + start2 + '\n\n' + finish2 + '\ncommit;\n', 'utf-8')
    down = ("-- C02 ADAY geri alma: 0004 özgün fonksiyon metni ve yapılandırma.\nbegin;\n" + start + '\n\n' + finish +
            "\ndrop function if exists km_private.peri_loot(jsonb, text, integer);\n"
            "drop function if exists km_private.peri_boss_tier(text, integer);\ndrop function if exists km_private.peri_boss_need(text);\n"
            "update km_private.config set value = value - 'peri_rules' - 'peri_rules_status' where key = 'boss';\n"
            "update km_private.config set value = value - 'peri_tier_req' where key = 'gear_rules';\ncommit;\n")
    (HERE / 'c02_peri_boss.down.sql').write_text(down, 'utf-8')
    print('0004', hashlib.sha256(raw).hexdigest())


if __name__ == '__main__':
    main()
