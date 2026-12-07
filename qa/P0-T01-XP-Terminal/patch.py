from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e7ed5435323c4455178aaf8c2351b0c2cdaf1a268eb066485dd146958e28594f'
s=raw.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
# Reuse the boss native acknowledgement, not the synchronous local cache path.
rep("r.status!=='won'||km3132IsXP(r.def)||r.kmP0BossCommit", "r.status!=='won'||r.kmP0BossCommit")
rep("if(!raw){raw=save(false,r.snapshot,false,true);if(raw)r.kmP0BossRaw=raw;}", "if(!raw){try{raw=save(false,r.snapshot,false,true)}catch(e){raw=null;}if(raw)r.kmP0BossRaw=raw;}")
rep("if(ok)notify('Boss ödülünün güvenli kaydı doğrulandı');", "if(ok)notify(km3132IsXP(r.def)?'XP ödülünün güvenli kaydı doğrulandı':'Boss ödülünün güvenli kaydı doğrulandı');")
# Award once in the world snapshot, then serialize and persist it before victory.
# The original award calculation, first-clear reward and level transition remain intact.
rep("if(!save(false,w,true)){Object.assign(w,old);run.reward={xp:0,failed:true};return false;}\n run.reward={xp:result.xp,levels:result.levels,diff:di,first,kills,capped:!!result.capped};return true;",
    "run.reward={xp:result.xp,levels:result.levels,diff:di,first,kills,capped:!!result.capped};run.kmP0BossCommit='ready';kmP0BossPersist(run);return true;")
out=s.encode('utf-8')
assert hashlib.sha256(out).hexdigest()=='c7f16dd892b7177b0da4170a1e67a7e3587080423dd614c683157220b67ce8d3'
Path(sys.argv[2]).write_bytes(out)
print('XP candidate SHA256',hashlib.sha256(out).hexdigest())
