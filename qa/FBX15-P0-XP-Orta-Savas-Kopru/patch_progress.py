import hashlib,sys
from pathlib import Path
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes();s=raw.decode();ed=[]
assert hashlib.sha256(raw).hexdigest()=='2caf65b3467607968b633e4eaf31c7ace426256aaa2682fdee575fd53b53fa15'
def edit(x,y):
 global s
 assert s.count(x)==1,(s.count(x),x)
 s=s.replace(x,y,1);ed.append((x,y))
edit("let kmQaStatus={phase:'idle'},kmQaBootRow=null;","let kmQaStatus={phase:'idle'},kmQaBootRow=null;\n"+Path(__file__).with_name('progress.js').read_text())
edit("function kmQaValidRow(r,world){","function kmQaValidRow(r,world){\n if(r?.phase==='progress')return kmQaValidProgress(r,world);")
edit("if(!KM_QA_BRIDGE||km388Run?.def!==KM3132_XPA)return false;","if(!KM_QA_BRIDGE||kmQaStepping||km388Run?.def!==KM3132_XPA)return false;")
edit("if(KM_QA_BRIDGE&&kmQaBootRow)return null;","if(KM_QA_BRIDGE&&(kmQaBootRow||km388Run?.qaInitial||kmQaStepping))return null;")
edit("qaInitial:x.id,qaSeed:x.seed};","qaInitial:x.id,qaSeed:x.seed,qaFrame:x.frame||0};")
edit(" kmQaDisplay();kmQaStatus={phase:'restored',id:x.id};"," kmQaDisplay();if(x.phase==='progress'){state.autoBattle=x.scene.autoBattle;kmQaMotionRestore(x);}\n kmQaStatus={phase:'restored',id:x.id,frame:x.frame||0};")
edit("km388Run.qaInitial=x.id;km388Run.qaSeed=seed;kmQaDisplay();return true;","km388Run.qaInitial=x.id;km388Run.qaSeed=seed;km388Run.qaFrame=0;kmQaDisplay();return true;")
edit("function km388Finish(status){","function km388Finish(status){if(KM_QA_BRIDGE&&km388Run?.qaInitial)return false;")
z=s
for x,y in reversed(ed): z=z.replace(y,x,1)
assert z.encode()==raw
b.write_text(s);print(hashlib.sha256(b.read_bytes()).hexdigest())
