"""Hash-gated patch: fusion recipe menu uses the same star names as the rest of the game.

FACT CHECK on V7 (24c21db2...): bag, detail and quality labels name stars by the user's colour
rule through kmGearStar (1 Beyaz, 2 Turuncu, 3 Kırmızı, 4 Yeşil, 5 Çok renkli; R tier never picks
the colour). The fusion recipe <select> alone still read the legacy KM3164_STARS[].n names
(Altın, Kızıl, Kızıl, Pembe, Prizmatik), so a 1-star recipe read "Altın 1★" while its output
card read "Beyaz 1★". Text only; recipe numbers unchanged.
usage: python3 patch_star_names.py <V7 index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path
BASE = '24c21db2d508be520e4e8ab8ed302094f85640cb551b827617d03c345f61f1d6'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
pairs = [("KM3164_STARS[t-4].n+' '+(t-4)+'★ · K'", "kmGearStar(t-4).name+' '+(t-4)+'★ · K'")]
for old, new in pairs:
    assert b.count(old.encode()) == 1, old; b = b.replace(old.encode(), new.encode(), 1)
back = b
for old, new in reversed(pairs):
    assert back.count(new.encode()) == 1; back = back.replace(new.encode(), old.encode(), 1)
assert back == src.read_bytes(), 'patch is not reversible'
out.write_bytes(b); print(hashlib.sha256(b).hexdigest(), len(b))
