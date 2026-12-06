from pathlib import Path
import hashlib,sys
a,b=map(Path,sys.argv[1:]);raw=a.read_bytes();s=raw.decode();ed=[]
assert hashlib.sha256(raw).hexdigest()=='59206fe764e60c678eabb049185edf87b01ca8e20d67f4a0c450ad0734405d0d'
def e(x,y):
 global s
 assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y,1);ed.append((x,y))
e('async function kmQaResume(){',Path(__file__).with_name('terminal.js').read_text()+'\nasync function kmQaResume(){')
e('function kmQaValidRow(r,world){','function kmQaValidRow(r,world){\n if(r?.phase==="terminal")return kmXpdValidTerminal(r,world);')
e('previous.reset||!kmQaValidRow(x,previous.world)','previous.reset||x?.phase==="terminal"||!kmQaValidRow(x,previous.world)')
e(" if(a.entry){b.disabled=false;b.textContent='QA: Aynı sahneyi göster';b.onclick=()=>kmQaResume();}"," if(a.entry?.phase==='terminal'){b.disabled=true;b.onclick=null;b.textContent='QA: Zafer kaydedildi · +304 XP';return;}\n if(a.entry){b.disabled=false;b.textContent='QA: Aynı sahneyi göster';b.onclick=()=>kmQaResume();}")
e("if($('km3132Retry'))$('km3132Retry').onclick=()=>{if(km388Exit(true))km388Start(d);};","if($('km3132Retry')){if(KM_QA_BRIDGE&&r.qaInitial)$('km3132Retry').remove();else $('km3132Retry').onclick=()=>{if(km388Exit(true))km388Start(d);};}")
e("return !!km388Run.qaInitial;}","return !!km388Run.qaInitial&&km388Run.status==='active';}")
z=s
for x,y in reversed(ed):z=z.replace(y,x,1)
assert z.encode()==raw
b.write_text(s);print(hashlib.sha256(b.read_bytes()).hexdigest())
