"""P4 kişisel boss doğrulaması (V23 -> V24). The verification test found two defects on the boss screen; no rule changes.
 1. Boss screen says "Çanta doluysa ekipman altın ve toza dönüşür." but the reward (km3107Grant -> km200Place) sends the
    item to Ödül postası when the bag is full (V23 test: helm mailed, converted=false). Text now states the real rule.
 2. MÜCADELE ET / YENİLE (1 KART) / MÜHÜR KULESİ → buttons were 42 px tall at 360 px; minimum touch target is 44 px.
usage: patch_boss_screen.py <v23.html> <v24.html>; hash-locked, every anchor exactly once, reversible."""
import hashlib, sys
from pathlib import Path
BASE = '82211a0f051f236066f05224f45d7117b920993cd0d59fbc2e35ae6164059268'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
pairs = [
 ('<p class="km3106note">Çanta doluysa ekipman altın ve toza dönüşür.</p>',
  '<p class="km3106note">Çanta doluysa ekipman Ödül postasına gider.</p>'),
 ('.km3106body button:disabled{opacity:.48}',
  '.km3106body button:disabled{opacity:.48}.km3106body #km3106Challenge,.km3106body #km3103Reset,.km3106body #km3106GoTower{min-height:44px}'),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor', old[:90], s.count(old)); s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1; r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8')); print(hashlib.sha256(s.encode('utf-8')).hexdigest())
