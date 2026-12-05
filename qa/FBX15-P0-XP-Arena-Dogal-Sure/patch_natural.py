from pathlib import Path
import hashlib,sys
src,out=map(Path,sys.argv[1:]);raw=src.read_bytes();s=raw.decode();ed=[]
assert hashlib.sha256(raw).hexdigest()=='d0db8cc9e4e821563df01f2abfc504fdfcb28818afcaabf2a8e16d6c8b04a1ce'
def e(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:140])
 s=s.replace(a,b,1);ed.append((a,b))
a="async function kmQaCheckpointProgress(max){"
e(a,"""async function kmQaCheckpointProgress(max,ticket){
 const natural=ticket===KM_QA_NATURAL;
 if(natural&&(!kmQaNaturalAvailable()||!kmQaNaturalOn||max!==1))return false;
""")
# Preserve existing progress validator for legacy rows. Only marked rows may exceed the manual limit.
e("r.frame<=0||r.frame>400||","r.frame<=0||r.frame>(r.natural===true?2249:400)||")
e("  kmQaStepCore(max);","""  if(natural){
   if(!kmQaNaturalAvailable()||!kmQaNaturalOn)return false;
   const observed=kmQaTerminalRun(run,true,1);
   if(observed)return await kmQaSettle(x,run,observed);
   km388Hud();syncUI();
  }else kmQaStepCore(max);""")
e("  const next={...x,phase:'progress',frame:run.qaFrame,clock:run.left,seed:run.qaSeed,scene:kmQaCopy(state),","""  const next={...x,phase:'progress',...(natural?{natural:true}:{}),frame:run.qaFrame,clock:run.left,seed:run.qaSeed,scene:kmQaCopy(state),""")
e("function kmQaTerminalRun(r,auto){","function kmQaTerminalRun(r,auto,budget=2252){")
e("  for(;!r.qaIntent&&r.qaFrame<2252;){","  for(let i=0;i<budget&&!r.qaIntent&&r.qaFrame<2252;i++){")
e("  const observed=kmQaTerminalRun(r,auto);\n  if(!observed)throw Error('No terminal outcome');\n  const out=JSON.parse(prior.world),view=kmQaCopy(r.snapshot);","""  const observed=kmQaTerminalRun(r,auto);
  if(!observed)throw Error('No terminal outcome');
  return await kmQaSettle(x,r,observed);
 }catch(_){if(km388Run)km388Run.qaTainted=true;kmQaStatus={phase:'terminal-refused'};return false;}
 finally{kmQaWorking=false;}
}
async function kmQaSettle(x,r,observed){
  const out=JSON.parse(x.world),view=kmQaCopy(r.snapshot);""")
e("oldLocal:x.oldLocal,world,reservedAt:x.reservedAt,used:x.used,fromFrame:x.frame,at,observed,reward};",
  "oldLocal:x.oldLocal,world,reservedAt:x.reservedAt,used:x.used,fromFrame:x.frame||0,at,observed,reward};")
e("""  km388Panel();km398SyncGuard();return true;
 }catch(_){if(km388Run)km388Run.qaTainted=true;kmQaStatus={phase:'terminal-refused'};return false;}
 finally{kmQaWorking=false;}
}""","""  km388Panel();km398SyncGuard();return true;
}""")
a="km391LogRestore({lines:[],title:'✧ DENEYİM ARENASI / QA'});km391ToastClear();"
e(a,a+"\n kmQaNaturalInstall();")
a="function kmQaCopy(x){return JSON.parse(JSON.stringify(x))}"
e(a,(Path(__file__).parent/'natural.js').read_text()+"\n"+a)
z=s
for a,b in reversed(ed):z=z.replace(b,a,1)
assert z.encode()==raw
out.write_text(s)
print(hashlib.sha256(out.read_bytes()).hexdigest())
