"""Apply the Q03 NPC storage retry notice patch only to the verified FBX15 HTML."""
import hashlib,sys
from pathlib import Path
source,out=map(Path,sys.argv[1:3])
raw=source.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='36da3e8bff08d877dbe65d6ee380d459ee9a5f9de7ba02152494752b432888d7'
pairs=[
("km202Effects.syncUI();km202Effects.notify(failureMessage);return false;",
 "km202Effects.syncUI();if(failureMessage!==null)km202Effects.notify(failureMessage);return false;"),
("let km222SideRetry=0;",
 "let km222SideRetry=0,kmQ03SideNoticeId=null,kmQ03SideNoticeAt=-Infinity;"),
("const ok=km222Settle(()=>km222SideBase(q));if(!ok)km222SideRetry=performance.now()+1500;return ok;",
 "const now=performance.now(),announce=kmQ03SideNoticeId!==q.id||now-kmQ03SideNoticeAt>=8000;const ok=km222Settle(()=>km222SideBase(q),false,announce?'Görev ödülü kaydedilemedi. İlerleme korundu.':null);if(!ok){km222SideRetry=performance.now()+1500;if(announce){kmQ03SideNoticeId=q.id;kmQ03SideNoticeAt=now;}}else{kmQ03SideNoticeId=null;kmQ03SideNoticeAt=-Infinity;}return ok;")
]
for old,new in pairs:
 a,b=old.encode(),new.encode()
 assert raw.count(a)==1,old
 raw=raw.replace(a,b,1)
rev=raw
for old,new in reversed(pairs):
 assert rev.count(new.encode())==1
 rev=rev.replace(new.encode(),old.encode(),1)
assert rev==source.read_bytes()
out.write_bytes(raw)
print(hashlib.sha256(raw).hexdigest())
