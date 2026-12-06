from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes();s=raw.decode();ed=[]
assert hashlib.sha256(raw).hexdigest()=='14cefa266a5f826bc45959cc2b9e725bba424281e6955c5c806be5475786e335'
def e(x,y):
 global s
 assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y,1);ed.append((x,y))
e('async function kmQaResume(){',Path(__file__).with_name('negative.js').read_text()+'\nasync function kmQaResume(){')
e('function kmQaValidRow(r,world){','function kmQaValidRow(r,world){\n if(r?.phase==="terminal-negative")return kmXpdNegValid(r,world);')
e('previous.reset||x?.phase==="terminal"||!kmQaValidRow','previous.reset||x?.phase==="terminal"||x?.phase==="terminal-negative"||!kmQaValidRow')
e(" if(a.entry?.phase==='terminal'){"," if(a.entry?.phase==='terminal-negative'){b.disabled=true;b.onclick=null;b.textContent=a.entry.status==='lost'?'QA: Yenilgi kaydedildi · +0 XP':'QA: Süre doldu · +0 XP';return;}\n if(a.entry?.phase==='terminal'){")
z=s
for x,y in reversed(ed):z=z.replace(y,x,1)
assert z.encode()==raw
b.write_text(s);print(hashlib.sha256(b.read_bytes()).hexdigest())
