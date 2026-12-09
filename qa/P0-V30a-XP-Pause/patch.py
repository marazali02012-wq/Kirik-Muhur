"""V30a XP Dungeon pause label only; retains finite XP Arena label."""
import hashlib,sys
from pathlib import Path
source=Path(sys.argv[1]).read_bytes()
expected="a0e23986ffbbaef865fb95532195668046a86688256bd9509dd62578d91b3350"
if hashlib.sha256(source).hexdigest()!=expected: raise SystemExit("Unexpected V30a basis")
old="${a==='active'?`Dalga ${r.wave}/${d.waves}`:r.reward?.failed?".encode()
new="${a==='active'?(d.kind==='xpdungeon'?`Dalga ${r.wave} · ${km1106Kills(r)} öldürme`:`Dalga ${r.wave}/${d.waves}`):r.reward?.failed?".encode()
assert source.count(old)==1 and new not in source
candidate=source.replace(old,new,1)
assert candidate.replace(new,old,1)==source
Path(sys.argv[2]).write_bytes(candidate)
print(hashlib.sha256(candidate).hexdigest())
