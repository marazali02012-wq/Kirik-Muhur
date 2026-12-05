"""G01 Rol pilotu (V16 -> V17): closes the gaps of the existing km-g01-visual-pass on the hero screen.
Stat tiles get the G01 classes the pass already maps (atk/def/hp) plus mp/spd/gold/pow; Terfiler/Kostüm join the map;
the glyphs that repeated the icon (♜ ✦ ◇) are removed. D05 (tüy, Hız) is the only new art: the verified G01 KayKit-60
WebP, byte-exact (manifest sha256 below). Cosmetic only: no handler, save field or mechanic changes.
usage: patch_g01_role.py <v16.html> <d05.webp> <v17.html>; hash-locked, every anchor exactly once, reversible."""
import base64, hashlib, sys
from pathlib import Path
BASE = '29868a824f805e1fe961547202be4026fb3d4b3aa5b0f39778d7e5346881c3fe'
D05 = '05d82d3ef60b8650d2070cb450970adfd18aeb111bf142d5017eacd60a530cd6'
src, d05, out = map(Path, sys.argv[1:4]); b = src.read_bytes(); a = d05.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
assert hashlib.sha256(a).hexdigest() == D05, 'unexpected D05 art'
uri = 'data:image/webp;base64,' + base64.b64encode(a).decode()
pairs = [
 ("function km3127Stat(name,val){return `<div><small>${name}</small><b>${val}</b></div>`}",
  "function km3127Stat(name,val){const c={'Saldırı':'atk','Savunma':'def','Can':'hp','Mana':'mp','Hız':'spd','Altın':'gold','Güç':'pow','Ruh tozu':'dust'}[name];return `<div${c?' class=\"km-g01-'+c+'\"':''}><small>${name}</small><b>${val}</b></div>`}"),
 ("""links.innerHTML='<button id="km3143Rank">♜ Terfiler</button><button id="km3143Costume">✦ Kostüm</button><button id="km3143Wing">◇ Kanat</button>';""",
  """links.innerHTML='<button id="km3143Rank">Terfiler</button><button id="km3143Costume">Kostüm</button><button id="km3143Wing">Kanat</button>';"""),
 (" C01:'#characterBtn,#km3144Role',", " C01:'#characterBtn,#km3144Role,#km3143Costume',"),
 (" D07:'.km215attributes span:nth-child(2)',D08:'.km364power,.km324status>div:first-child',",
  " D05:'.km-g01-spd',D07:'.km215attributes span:nth-child(2)',D08:'.km364power,.km324status>div:first-child,.km-g01-pow,#km3143Rank',"),
 (" D09:'#resGold',D10:'#resDust,.km-g01-dust',D11:'.km-g01-gem',",
  " D09:'#resGold,.km-g01-gold',D10:'#resDust,.km-g01-dust',D11:'.km-g01-gem,.km-g01-mp',"),
 ("let scheduled=false;\nfunction art(id){return arts[id]||''}",
  "arts.D05=\"" + uri + "\";\nlet scheduled=false;\nfunction art(id){return arts[id]||''}"),
 ("#modalBody .km364power>.km-g01-icon{width:15px;height:15px}\\n",
  "#modalBody .km364power>.km-g01-icon{width:15px;height:15px}\\n#modalBody .km3127stats>div[data-kmg01]{position:relative}\\n#modalBody .km3127stats>div>.km-g01-icon{position:absolute;left:4px;top:50%;width:18px;height:18px;margin:0;transform:translateY(-50%)}\\n#modalBody .km3143links button[data-kmg01]>.km-g01-icon{width:20px;height:20px;max-width:none;vertical-align:-.3em;margin-right:4px}\\n"),
]
s = b.decode('utf-8')
for old, new in pairs:
    assert s.count(old) == 1, ('anchor', old[:80], s.count(old)); s = s.replace(old, new)
r = s
for old, new in reversed(pairs):
    assert r.count(new) == 1; r = r.replace(new, old)
assert hashlib.sha256(r.encode('utf-8')).hexdigest() == BASE, 'reverse mismatch'
out.write_bytes(s.encode('utf-8')); print(hashlib.sha256(s.encode('utf-8')).hexdigest())
