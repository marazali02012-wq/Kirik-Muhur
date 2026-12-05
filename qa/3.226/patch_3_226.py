from pathlib import Path
import sys,hashlib
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='ad929ce0ab3b68e0fd09a6e9a4d40487f6cc99a3c4c029c7f7a79a336823e439','Wrong baseline'
s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep('function pickDrop(d){if(d.taken)return;d.taken=true;', '''function km226PickWorldGear(d){
 if(km202Tx||!km3134Can()||!state.drops.includes(d)||performance.now()<(d.km226RetryAt||0))return false;
 if(!Number.isSafeInteger(state.gearSeq)||state.gearSeq<0||state.gearSeq>=Number.MAX_SAFE_INTEGER||Object.hasOwn(itemdefs,'g'+(state.gearSeq+1))||Object.hasOwn(state.gear,'g'+(state.gearSeq+1))){d.km226RetryAt=performance.now()+1500;return false;}
 const ok=km222Settle(()=>!!km332Pick(d),false,'Eşya kaydedilemedi. Ganimet yerde kaldı.');
 if(!ok){d.km226RetryAt=performance.now()+1500;return false;}
 d.taken=true;state.drops=state.drops.filter(x=>!x.taken);return true;
}
function pickDrop(d){if(d.taken)return;if(d.type==='gear'&&!km388Run)return km226PickWorldGear(d);d.taken=true;''')
rep('function km222Settle(fn,main=false){','function km222Settle(fn,main=false,failureMessage="Görev ödülü kaydedilemedi. İlerleme korundu; tekrar dene."){')
rep("km202Effects.notify('Görev ödülü kaydedilemedi. İlerleme korundu; tekrar dene.');return false;","km202Effects.notify(failureMessage);return false;")
rep('Kırık Mühür 3.225 — Görev Paneli TEST','Kırık Mühür 3.226 — Ganimet Kayıt TEST')
rep(' · 3.225 TEST</p>',' · 3.226 TEST</p>')
p.write_bytes(s.encode())
