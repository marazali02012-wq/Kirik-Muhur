"""Keep the paused side-quest HUD in sync with its existing resume action."""
from pathlib import Path
import argparse,hashlib
p=argparse.ArgumentParser()
p.add_argument('source',type=Path);p.add_argument('target',type=Path)
a=p.parse_args()
base=a.source.read_bytes()
assert hashlib.sha256(base).hexdigest()=="149c3fba207251d58e12077b9011b2cdac6f43707e4cf9737a3df8cb8146d6bb","Unexpected FBX15-P0 V2 base"
changes=(
 ("$('trackBtn').textContent=km3130Gate()?.kind==='growth'?'GELİŞİM ŞARTLARI ›':'▶ DEVAM ET';",
  "$('trackBtn').textContent=!side&&km3130Gate()?.kind==='growth'?'GELİŞİM ŞARTLARI ›':'▶ DEVAM ET';"),
 ("else if(km3156Manual()&&!km3130Gate()){p0.dataset.questAction='resume';",
  "else if(km3156Manual()&&(side||!km3130Gate())){p0.dataset.questAction='resume';")
)
result=base
for old,new in changes:
 old,new=old.encode(),new.encode()
 assert result.count(old)==1,old;result=result.replace(old,new)
proof=result
for old,new in reversed(changes):
 old,new=old.encode(),new.encode()
 assert proof.count(new)==1,new;proof=proof.replace(new,old)
assert proof==base
a.target.parent.mkdir(parents=True,exist_ok=True)
a.target.write_bytes(result)
print(hashlib.sha256(result).hexdigest(),len(result))
