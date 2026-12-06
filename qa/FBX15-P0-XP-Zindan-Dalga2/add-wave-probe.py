import hashlib,sys
from pathlib import Path
a,b=map(Path,sys.argv[1:]); raw=a.read_bytes();s=raw.decode();ed=[]
assert hashlib.sha256(raw).hexdigest()=='75bbfb1b1c422a4ab19ac27070a2c6f950c59e4e2a2ae11924800081c6d9d36b'
def v(x,y):
 global s
 assert s.count(x)==1,(x,s.count(x))
 s=s.replace(x,y,1);ed.append((x,y))
q="new URL(location.href).searchParams.get('qa')==='xp-dungeon-initial',KM_QA_SLOT=SAVE_V32+'.xpDungeonSyntheticInitial.v1'"
v(q,"new URL(location.href).searchParams.get('qa')==='xp-dungeon-wave-fixture',KM_QA_SLOT=SAVE_V32+'.xpDungeonSyntheticWaveFixture.v1'")
v("let kmQaStatus={phase:'idle'},kmQaBootRow=null;","let kmQaStatus={phase:'idle'},kmQaBootRow=null;\n"+Path(__file__).with_name('wave-probe.js').read_text())
v("if(!KM_QA_BRIDGE||km388Run?.def!==KM3132_XPD)return false;","if(!KM_QA_BRIDGE||kmXpdStepping||km388Run?.def!==KM3132_XPD)return false;")
v("if(KM_QA_BRIDGE&&kmQaBootRow)return null;","if(KM_QA_BRIDGE&&(kmQaBootRow||km388Run?.qaInitial||kmXpdStepping))return null;")
v("function km388Finish(status){","function km388Finish(status){if(KM_QA_BRIDGE&&km388Run?.qaInitial)return false;")
z=s
for a1,b1 in reversed(ed):z=z.replace(b1,a1,1)
assert z.encode()==raw
b.write_text(s);print(hashlib.sha256(b.read_bytes()).hexdigest())
