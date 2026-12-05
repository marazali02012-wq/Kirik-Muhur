from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='891132932804a7afe42d1fc43f926239a7f733b9bdbb45b2bbd3dfe269a18bd8','Wrong baseline';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep('function km3162Fuse(slot,tier,rar,ids){', '''// 3.238: reserve a free, safe identity across all equipment ownership locations.
function km238FusionSeq(w){if(!Number.isSafeInteger(w.gearSeq)||w.gearSeq<0)return null;const used=new Set([...Object.keys(itemdefs),...Object.keys(w.gear||{}),...(w.inv||[]),...(w.depot||[]),...(w.mail200||[]),...Object.values(w.equipment||{})]);let seq=w.gearSeq;while(seq<Number.MAX_SAFE_INTEGER){seq++;if(!used.has('g'+seq))return seq;}return null;}
function km3162Fuse(slot,tier,rar,ids){''')
rep('const plan=km213WalletPlan(state,"fusion",r.gold,r.dust);if(!plan)return null;', 'const plan=km213WalletPlan(state,"fusion",r.gold,r.dust),next=km238FusionSeq(state);if(!plan||next===null)return null;')
rep("let uid;try{while(itemdefs['g'+(state.gearSeq+1)]||state.gear['g'+(state.gearSeq+1)])state.gearSeq++;uid=km332Make",'let uid;try{state.gearSeq=next-1;uid=km332Make')
rep('const ready=open&&km3162Selected.length===r.need&&km209Funds(state,r.gold,r.dust);','const identityOK=km238FusionSeq(state)!==null;const ready=open&&identityOK&&km3162Selected.length===r.need&&km209Funds(state,r.gold,r.dust);')
rep("ready?'Başarı: %100':!open?'Kilitli':km3162Selected.length<r.need?'Malzeme eksik':'Kaynak eksik'","ready?'Başarı: %100':!open?'Kilitli':!identityOK?'Eşya kimliği kontrolü gerekli':km3162Selected.length<r.need?'Malzeme eksik':'Kaynak eksik'")
rep('Kırık Mühür 3.237 — Ekipman Savaş Etkisi TEST','Kırık Mühür 3.238 — Füzyon Güvenliği TEST')
rep(' · 3.237 TEST</p>',' · 3.238 TEST</p>')
p.write_bytes(s.encode())
