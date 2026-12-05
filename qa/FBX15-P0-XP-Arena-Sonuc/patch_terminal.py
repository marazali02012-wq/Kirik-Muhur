import hashlib,sys
from pathlib import Path
p,q=map(Path,sys.argv[1:]);raw=p.read_bytes();s=raw.decode();ed=[]
assert hashlib.sha256(raw).hexdigest()=='4d57ef554acec5b174a40365c6e0098c8348cbab1372dd76a2543879f3825a61'
def e(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a)
 s=s.replace(a,b,1);ed.append((a,b))
a='function kmQaCopy(x){return JSON.parse(JSON.stringify(x))}'
e(a,Path(__file__).with_name('terminal.js').read_text()+'\n'+a)
e(" if(r?.phase==='progress')return kmQaValidProgress(r,world);"," if(r?.phase==='terminal')return kmQaValidTerminal(r,world);\n if(r?.phase==='progress')return kmQaValidProgress(r,world);")
e(" if(!previous||previous.reset||!kmQaValidRow(x,previous.world))return false;"," if(!previous||previous.reset||x?.phase==='terminal'||!kmQaValidRow(x,previous.world))return false;")
e(" if(a.entry){b.disabled=false;b.textContent='QA: Aynı sahneyi göster';b.onclick=()=>kmQaResume();}"," if(a.entry?.phase==='terminal'){b.disabled=true;b.textContent='QA: Bu mücadele sonuçlandı';return;}\n if(a.entry){b.disabled=false;b.textContent='QA: Aynı sahneyi göster';b.onclick=()=>kmQaResume();}")
e("function km388Finish(status){if(KM_QA_BRIDGE&&km388Run?.qaInitial)return false;","function km388Finish(status){if(KM_QA_BRIDGE&&km388Run?.qaInitial)return kmQaTerminalIntent(km388Run,status);")
e("return !!km388Run.qaInitial;}","return !!km388Run.qaInitial&&km388Run.status==='active';}")
e(" if($('km3132Resume'))$('km3132Resume').onclick=closeModal;if($('km3132Retry'))"," if(KM_QA_BRIDGE&&r.qaInitial&&a!=='active')$('km3132Retry')?.remove();\n if($('km3132Resume'))$('km3132Resume').onclick=closeModal;if($('km3132Retry'))")
z=s
for a,b in reversed(ed): z=z.replace(b,a,1)
assert z.encode()==raw
q.write_text(s);print(hashlib.sha256(q.read_bytes()).hexdigest())
