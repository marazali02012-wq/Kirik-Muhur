"""Hash-gated 08.1 patch: material table text matches the real producers and consumers.

FACT CHECK on V6 (887ed0ec...): km213Resource listed gold as 'Görev ödülü · Av · Eşya eritme'
and dust as 'Görev ödülü · Dünya ganimeti · Eşya eritme'. The code also grants both from
boss/tower victories (km3107Grant), event rewards (km3131, route 'event-reward') and growth
rewards (km3142, route 'growth-reward'), and spends both on skills (km333Up), costumes/wings
(km3134, 'appearance'), İlahi Mühür (km3148Upgrade) and Ruh Donanımı (km3151). Text only.

usage: python3 patch_material_truth.py <V6 index.html> <out index.html>
"""
import hashlib, sys
from pathlib import Path

BASE = '887ed0ecac9042441f78040f17e00ddd2a6042fdf18ebe53165fea04e2c57cac'
src, out = map(Path, sys.argv[1:3])
b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
USE = 'Demirci, mücevher üretimi, füzyon, beceri, pet/binek, kostüm/kanat, kader, İlahi Mühür ve Ruh Donanımı'
pairs = [
("source:'Görev ödülü · Av · Eşya eritme',use:'Demirci, mücevher üretimi, füzyon ve gelişim'",
 "source:'Görev ödülü · Av · Boss ve kule zaferi · Eşya eritme · Etkinlik ve gelişim ödülü',use:'%s'" % USE),
("source:'Görev ödülü · Dünya ganimeti · Eşya eritme',use:'Demirci, mücevher, füzyon, pet, binek ve kader geliştirme'",
 "source:'Görev ödülü · Dünya ganimeti · Boss ve kule zaferi · Eşya eritme · Etkinlik ve gelişim ödülü',use:'%s'" % USE),
]
for old, new in pairs:
    a, c = old.encode(), new.encode()
    assert b.count(a) == 1, old[:90]
    b = b.replace(a, c, 1)
back = b
for old, new in reversed(pairs):
    assert back.count(new.encode()) == 1, new[:90]
    back = back.replace(new.encode(), old.encode(), 1)
assert back == src.read_bytes(), 'patch is not reversible'
out.write_bytes(b)
print(hashlib.sha256(b).hexdigest(), len(b))
