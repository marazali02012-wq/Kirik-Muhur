from pathlib import Path
import hashlib,sys
p,q=map(Path,sys.argv[1:]);r=p.read_bytes();s=r.decode();ed=[]
assert hashlib.sha256(r).hexdigest()=='c7ad561565113db16859a97687c7cb509242aa9061e0bac6b351585dc6f5b0c8'
def e(a,b,n=1):
 global s
 assert s.count(a)==n,(s.count(a),n,a)
 s=s.replace(a,b);ed.append((a,b))
e("r?.phase==='wave-boundary'||r?.phase==='wave-mid'","r?.phase==='wave-boundary'||r?.phase==='wave-mid'||r?.phase==='wave-third'")
e("x.phase==='wave-boundary'||x.phase==='wave-mid'","x.phase==='wave-boundary'||x.phase==='wave-mid'||x.phase==='wave-third'")
e("mid=x.phase==='wave-mid';","mid=x.phase==='wave-mid',third=x.phase==='wave-third',wave=third?3:2,hp=third?164:145,types=third?['wisp','shade','sentinel','wisp']:['sentinel','wisp','shade'];")
e("(x.phase!=='wave-boundary'&&!mid)||x.world!==world||x.wave!==2","(x.phase!=='wave-boundary'&&!mid&&!third)||x.world!==world||x.wave!==wave")
e("es.length!==3||es.some((a,i)=>!a||a.dead||a.id!=='km3132-2-'+i||a.type!==['sentinel','wisp','shade'][i]||","es.length!==types.length||es.some((a,i)=>!a||a.dead||a.id!=='km3132-'+wave+'-'+i||a.type!==types[i]||")
e("a.maxHp!==145","a.maxHp!==hp")
e("(!mid&&a.hp!==145)","(!mid&&a.hp!==hp)")
e("ai?.phase!==2||ai.cast","ai?.phase!==wave||ai.cast")
e("if(mid){\n   const n=m.pending;","if(third&&x.frame<=163)return false;\n  if(mid){\n   const n=m.pending;")
e("async function kmXpdCommitBoundary(mid=false){","async function kmXpdCommitBoundary(mid=false,third=false){")
e("r.wave!==(mid?2:1)","r.wave!==(mid||third?2:1)||mid&&third")
e("x.phase!==(mid?'wave-boundary':'initial')","x.phase!==(third?'wave-mid':mid?'wave-boundary':'initial')")
e("(mid&&(r.qaFrame","((mid||third)&&(r.qaFrame")
e("if(mid)kmXpdScan(400,true);else kmXpdScan(880);","if(third)kmXpdScan(880,false,true);else if(mid)kmXpdScan(400,true);else kmXpdScan(880);")
e("phase:mid?'wave-mid':'wave-boundary'","phase:third?'wave-third':mid?'wave-mid':'wave-boundary'")
z=s
for a,b in reversed(ed):z=z.replace(b,a)
assert z.encode()==r
q.write_text(s);print(hashlib.sha256(q.read_bytes()).hexdigest())
