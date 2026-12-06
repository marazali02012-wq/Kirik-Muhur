"""Hash-gated 08.1/KFS-E04 patch: Turkish decimal comma for advanced attribute values.
The bag header printed 'Zırh kırma %0.5' and the compare box '+0.5 yüzde puan'.
usage: python3 patch_tr_percent.py <V5 82b30d82… index.html> <out>"""
import hashlib, sys
from pathlib import Path
BASE = '82b30d82b68bd84c8029afe12dd0de5359371313b4e81ce778e5add1683061f3'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
pairs = [
("""Kritik <b>%${km215Stats().crit}</b></span><span>Zırh kırma <b>%${km215Stats().pierce}</b>""",
 """Kritik <b>%${km215Pct(km215Stats().crit)}</b></span><span>Zırh kırma <b>%${km215Pct(km215Stats().pierce)}</b>"""),
("""delta=n=>n>0?'+'+n:String(n),diff=d.slot""", """delta=n=>(n>0?'+':'')+km215Pct(n),diff=d.slot"""),
("""function km215GemPierce(id){""", """function km215Pct(n){n=Number(n);return Number.isFinite(n)?n.toLocaleString('tr-TR',{maximumFractionDigits:2,useGrouping:false}):'0';}
function km215GemPierce(id){"""),
]
for old, new in pairs:
    assert b.count(old.encode()) == 1, old[:70]; b = b.replace(old.encode(), new.encode(), 1)
back = b
for old, new in reversed(pairs): back = back.replace(new.encode(), old.encode(), 1)
assert back == src.read_bytes()
out.write_bytes(b); print(hashlib.sha256(b).hexdigest(), len(b))
