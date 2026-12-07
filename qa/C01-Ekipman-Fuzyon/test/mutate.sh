#!/usr/bin/env bash
# Mutasyon RED kanıtı: her kural tek tek bozulur, testlerin en az biri başarısız olmalı.
set -u
cd "$(dirname "$0")/.."
T=$(mktemp -d); cp -r test "$T/"; mkdir -p "$T/test"
pass=0; fail=0
mut(){ local name="$1" from="$2" to="$3"
  python3 -I - "$from" "$to" km_c01_core.js "$T/km_c01_core.js" <<'PY'
import sys;f,t,src,dst=sys.argv[1:];s=open(src).read();assert s.count(f)==1,f;open(dst,'w').write(s.replace(f,t))
PY
  if node --test "$T/test/core.test.js" >/dev/null 2>&1; then echo "MUTANT SURVIVED: $name"; fail=$((fail+1)); else echo "RED ok: $name"; pass=$((pass+1)); fi; }
mut colour "if (colorOf(d) !== r.input.color) return" "if (false) return"
mut slot "if (r.input.sameSlot && d.slot !== first.slot) return" "if (false) return"
mut tier "if (r.input.sameTier && d.tier !== first.tier) return" "if (false) return"
mut stars "if (starsOf(d) !== r.input.stars) return" "if (false) return"
mut count "if (ids.length !== r.input.count) return" "if (false) return"
mut dup "if (new Set(ids).size !== ids.length) return" "if (false) return"
mut equipped "if (ctx.equipped && ctx.equipped(id)) return" "if (false) return"
mut pending "if (!isActive(r)) return { ok: false, code: 'RECIPE_PENDING' };" ""
mut rollback "io.restore(snap);" ""
mut replay "if (token && guard.tokens.has(token))" "if (false)"
mut cap "const DIRECT_STAR_CAP = 2;" "const DIRECT_STAR_CAP = 3;"
mut no1star "s === 0 || s === DIRECT_STAR_CAP) return loot;" "s <= DIRECT_STAR_CAP) return loot;"
mut lowtier "const DIRECT_STAR_MIN_TIER = 4;" "const DIRECT_STAR_MIN_TIER = 1;"
mut legacy2 "'turuncu', 'kirmizi', 'kirmizi', 'pembe'" "'turuncu', 'turuncu', 'kirmizi', 'pembe'"
mut openparam "errs.push(r.id + ':active-with-open-parameter');" ""
echo "mutants killed=$pass survived=$fail"; rm -rf "$T"; [ $fail -eq 0 ]
