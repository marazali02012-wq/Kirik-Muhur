from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes();s=raw.decode();pairs=[]
assert hashlib.sha256(raw).hexdigest()=='32fd16c5312ba639db3980e9edc74d6e4220a0117a1089b8a1cfc0b4180ded32'
def e(x,y):
 global s
 assert s.count(x)==1,(s.count(x),x)
 s=s.replace(x,y,1);pairs.append((x,y))
e("function kmQaValidRow(r,world){","function kmQaValidRow(r,world){\n if(r?.phase==='wave-boundary')return kmXpdValidBoundary(r,world);")
e("async function kmQaResume(){",Path(__file__).with_name('wave-commit.js').read_text()+"\nasync function kmQaResume(){")
e("qaInitial:x.id,qaSeed:x.seed};","qaInitial:x.id,qaSeed:x.seed,qaFrame:x.frame||0};")
e(" kmQaDisplay();kmQaStatus={phase:'restored',id:x.id};"," kmQaDisplay();if(x.phase==='wave-boundary')kmXpdRestore(x);kmQaStatus={phase:'restored',id:x.id,frame:x.frame||0};")
z=s
for x,y in reversed(pairs):z=z.replace(y,x,1)
assert z.encode()==raw
b.write_text(s);print(hashlib.sha256(b.read_bytes()).hexdigest())
