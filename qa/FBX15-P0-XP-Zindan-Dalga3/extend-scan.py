from pathlib import Path
import hashlib,sys
p,q=map(Path,sys.argv[1:]); raw=p.read_bytes();s=raw.decode()
assert hashlib.sha256(raw).hexdigest()=='ada787d4208f941a898ff9c875960d67a153a455ffc4dec18e9017e4bdd1e603'
def e(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a)
 s=s.replace(a,b,1)
e('function kmXpdScan(budget,pendingAt=false){','function kmXpdScan(budget,pendingAt=false,through=false){')
e("r.status!=='active'||r.wave>2||","r.status!=='active'||r.wave>(through?3:2)||")
e('if(r.wave===2&&alive<=1)break;','if(r.wave===2&&!through&&alive<=1)break;')
e("if(KM_QA_BRIDGE&&km388Run?.qaInitial)return false;","if(KM_QA_BRIDGE&&km388Run?.qaInitial){if(kmXpdStepping)km388Run.qaFinishObserved=status;return false;}")
e('death:kmQaCopy(deathFX)});','death:kmQaCopy(deathFX),terminalSeen:r.qaFinishObserved||null});')
e("r.status!=='active'||r.qaFrame>=1200","r.status!=='active'||r.qaFinishObserved||r.qaFrame>=1200")
q.write_text(s);print(hashlib.sha256(q.read_bytes()).hexdigest())
