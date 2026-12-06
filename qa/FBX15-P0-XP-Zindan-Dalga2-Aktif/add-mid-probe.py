from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]); raw=a.read_bytes(); s=raw.decode()
assert hashlib.sha256(raw).hexdigest()=='da74c961a18b00617e77dc6365b18a41a726b47b261e566ee0b0b13106b30546'
old='function kmXpdScan(budget){'
assert s.count(old)==1
s=s.replace(old,'function kmXpdScan(budget,pendingAt=false){')
old='   if(state.enemies.filter(x=>!x.dead).length!==alive||r.wave!==first.wave)timeline.push(sample());'
assert s.count(old)==1
s=s.replace(old,old+"\n   if(pendingAt&&r.wave===2&&kmNormalCast&&kmNormalValid(kmNormalCast)&&state.player.attackAnim>0)break;")
b.write_text(s); print(hashlib.sha256(b.read_bytes()).hexdigest())
