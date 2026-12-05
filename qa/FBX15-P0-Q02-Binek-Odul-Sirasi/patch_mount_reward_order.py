"""Defer the deer presentation until its committed quest and simultaneous level panels close."""
import hashlib,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:3]); b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='2002f2f1b7e13ef18d8c76bbb9937904f0f7e4e9e2d9adfe222d8f8b0440a507'
changes=[
 ("if(later&&km325RewardShown.includes(later.after)){",
  "if(later&&km325RewardShown.includes(later.after)&&(!later.waitFor||later.waitFor.every(id=>km325RewardShown.includes(id)))){"),
 ("if(waitsForMain&&args[1]===KM337.pet.name){km325CompanionAfterMission.push({after:rewardId,show:f,args});continue;}",
  "if(waitsForMain&&(args[1]===KM337.pet.name||args[1]===KM337.mount.name)){\n   const waitFor=args[1]===KM337.mount.name?km325RewardQueue.filter(r=>r.id.startsWith('lv335-')&&!queue.some(q=>q.id===r.id)).map(r=>r.id):[];\n   km325CompanionAfterMission.push({after:rewardId,waitFor,show:f,args});continue;\n  }")
]
out=b
for old,new in changes:
 a,z=old.encode(),new.encode();assert out.count(a)==1;out=out.replace(a,z)
test=out
for old,new in reversed(changes):test=test.replace(new.encode(),old.encode())
assert test==b
dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(out)
print(hashlib.sha256(out).hexdigest(),len(out))
