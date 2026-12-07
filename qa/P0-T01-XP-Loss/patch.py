from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='c7f16dd892b7177b0da4170a1e67a7e3587080423dd614c683157220b67ce8d3'
s=raw.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
# XP losses and arena timeouts must close the resume record durably before exit.
# Non-XP loss paths remain unchanged.
rep("r.status!=='won'||r.kmP0BossCommit", "(r.status!=='won'&&!(km3132IsXP(r.def)&&['lost','timeout'].includes(r.status)))||r.kmP0BossCommit")
rep("if(ok)notify(km3132IsXP(r.def)?'XP ödülünün güvenli kaydı doğrulandı':'Boss ödülünün güvenli kaydı doğrulandı');","if(ok)notify(km3132IsXP(r.def)?(r.status==='won'?'XP ödülünün güvenli kaydı doğrulandı':'XP mücadele sonucu güvenli kaydedildi'):'Boss ödülünün güvenli kaydı doğrulandı');")
rep("if(status!=='won'&&km3132IsXP(km388Run.def)){try{save(false,km388Run.snapshot,true)}catch(e){}}","if(status!=='won'&&km3132IsXP(km388Run.def)){km388Run.kmP0BossCommit='ready';kmP0BossPersist(km388Run);}")
rep("'Güvenli kayıt başarısız. Ödül bu oturumda korunuyor.'","(r.status==='won'?'Güvenli kayıt başarısız. Ödül bu oturumda korunuyor.':'Güvenli kayıt başarısız. Mücadele sonucu bu oturumda korunuyor.')")
out=s.encode('utf-8')
Path(sys.argv[2]).write_bytes(out)
print('XP loss candidate SHA256',hashlib.sha256(out).hexdigest())
