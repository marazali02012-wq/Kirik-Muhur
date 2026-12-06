from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes();s=raw.decode();ed=[]
assert hashlib.sha256(raw).hexdigest()=='b69245141951999643cec62160e2c03a42147d7c89d3cdee70b1e9515574798c'
def e(x,y):
 global s
 assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y,1);ed.append((x,y))
e("function kmQaValidRow(r,world){","function kmQaValidRow(r,world){\n if(r?.phase==='clock-active')return kmXpdClockValid(r,world);")
e("async function kmQaResume(){",Path(__file__).with_name('clock.js').read_text()+"\nasync function kmQaResume(){")
e("const previous=await kmQaRead(),x=previous?.entry;\n if(!previous||previous.reset","const previous=await kmQaRead();let x=previous?.entry;\n if(!previous||previous.reset")
e(" let local;try{local=localStorage.getItem(SAVE_V32);}catch(_){return false}"," const clock=x.phase==='clock-active'?x:null;if(clock){if(!await kmXpdClockAttackReady()||!kmXpdClockVisible()||km388Run)return false;x=clock.start;}\n let local;try{local=localStorage.getItem(SAVE_V32);}catch(_){return false}")
e("kmQaStatus={phase:'restored',id:x.id,frame:x.frame||0};","if(clock){try{kmXpdClockRestore(clock);}catch(_){kmQaRollback(old,runtime,old.paused);kmQaStatus={phase:'clock-replay-refused'};return false;}}\n kmXpdClockInstall();kmQaStatus={phase:'restored',id:x.id,frame:clock?.frame??x.frame??0};")
e("km388Run.qaInitial=x.id;km388Run.qaSeed=seed;kmQaDisplay();return true;","km388Run.qaInitial=x.id;km388Run.qaSeed=seed;kmQaDisplay();if(KM_XPD_CLOCK)kmQaBootRow=x;kmXpdClockInstall();return true;")
e("SAVE_V32+'.xpDungeonSyntheticWaveFixture.v1'","SAVE_V32+'.xpDungeonSyntheticWaveFixture.v1'+(new URL(location.href).searchParams.get('clock')==='natural'?'.clock':'')")
e("if(!KM_QA_NEG||!['lost','timeout'].includes(kind)","if(KM_XPD_CLOCK||!KM_QA_NEG||!['lost','timeout'].includes(kind)")
e("if(kmXpdWorking||!kmQaEligible()","if(KM_XPD_CLOCK||kmXpdWorking||!kmQaEligible()")
z=s
for x,y in reversed(ed):z=z.replace(y,x,1)
assert z.encode()==raw
b.write_text(s);print(hashlib.sha256(b.read_bytes()).hexdigest())
