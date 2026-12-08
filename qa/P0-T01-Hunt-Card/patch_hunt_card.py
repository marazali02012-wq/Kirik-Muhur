"""Display an earned-state label, not a new estimate for a paid hunt order."""
from pathlib import Path
import sys
src,dst=map(Path,sys.argv[1:])
data=src.read_bytes()
a=b'r=km122Reward(o,i),done=o.n>=o.need;'
b=b'r=o.c?null:km122Reward(o,i),done=o.n>=o.need;'
x='<small>◆ ${r.gold} altın · ❖ ${r.dust} ruh tozu · ✦ ${r.xp} XP</small>'
y="<small>${o.c?'Ödül alındı':\x60◆ ${r.gold} altın · ❖ ${r.dust} ruh tozu · ✦ ${r.xp} XP\x60}</small>"
start=data.index(b'function km122Html(){')
end=data.index(b'function km3131Week',start)
section=data[start:end]
assert section.count(a)==1 and section.count(x.encode())==1
dst.write_bytes(data[:start]+section.replace(a,b).replace(x.encode(),y.encode())+data[end:])
