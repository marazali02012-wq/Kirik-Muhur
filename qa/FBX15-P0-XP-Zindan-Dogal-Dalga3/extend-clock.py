from pathlib import Path
from hashlib import sha256
import sys
src,out=map(Path,sys.argv[1:]); raw=src.read_bytes(); s=raw.decode()
assert sha256(raw).hexdigest()=='de29be5d9cd55d85c435a18a83aa955d24b6a0aacdb23be3506870d69c9f44f5'
changes=[]
def edit(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1);changes.append((a,b))
edit('first scene through native wave 1→2','first scene through native wave 2→3')
edit('[1,2].includes(x.wave)','[1,2,3].includes(x.wave)')
edit('r.def!==KM3132_XPD||r.wave!==1','r.def!==KM3132_XPD||![1,2].includes(r.wave)')
edit('state.player.hp<=20||r.wave>2','state.player.hp<=20||r.wave>3')
edit("if(km388Run?.wave===2){kmXpdClockStop('QA: Dalga 2 kaydedildi');return;}","if(km388Run?.wave===3){kmXpdClockStop('QA: Dalga 3 kaydedildi');return;}")
edit("km388Run.qaTainted||km388Run.wave!==1","km388Run.qaTainted||![1,2].includes(km388Run.wave)")
edit("kmXpdClockPaint(km388Run.wave===2?'QA: Dalga 2 kaydedildi':'');","kmXpdClockPaint(km388Run.wave===3?'QA: Dalga 3 kaydedildi':'');")
edit("const sec=Math.max(0,Math.ceil(km388Run.left));","const sec=Math.max(0,Math.ceil(km388Run.left-(typeof KM_XPD_CLOCK!=='undefined'&&KM_XPD_CLOCK&&km388Run.qaInitial?1e-9:0)));")
z=s
for a,b in reversed(changes):
 assert z.count(b)==1
 z=z.replace(b,a,1)
assert z.encode()==raw
out.write_text(s);print(sha256(out.read_bytes()).hexdigest())
