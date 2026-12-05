from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='411ac92991e03038e89f19ecf6e1fa37c52e7f9e2f58b2929555982355927f58','Wrong baseline';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep("if(r.gear&&(!Number.isSafeInteger(state.gearSeq)||state.gearSeq<0||state.gearSeq>=Number.MAX_SAFE_INTEGER||Object.hasOwn(itemdefs,'g'+(state.gearSeq+1))))return false;", "if(r.gear&&km238FusionSeq(state)!==state.gearSeq+1)return false;")
rep("if(!Number.isSafeInteger(state.gearSeq)||state.gearSeq<0||state.gearSeq>=Number.MAX_SAFE_INTEGER||Object.hasOwn(itemdefs,'g'+(state.gearSeq+1))||Object.hasOwn(state.gear,'g'+(state.gearSeq+1))){d.km226RetryAt=performance.now()+1500;return false;}","if(km238FusionSeq(state)!==state.gearSeq+1){d.km226RetryAt=performance.now()+1500;notify('Eşya kimliği kontrolü gerekli. Ganimet yerde kaldı.');return false;}")
rep('Kırık Mühür 3.238 — Füzyon Güvenliği TEST','Kırık Mühür 3.239 — Ganimet ve Ödül Kimliği TEST')
rep(' · 3.238 TEST</p>',' · 3.239 TEST</p>')
p.write_bytes(s.encode())
