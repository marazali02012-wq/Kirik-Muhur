from pathlib import Path
import sys,hashlib
p=Path(sys.argv[1]);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='0d620615549009bfa90765c57e5420f03763d3227dcc6a1179588ceb65f8fbc1';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep('function km3162Fuse(slot,tier,rar,ids){','''// P0.5: reserve a free identity across all ownership locations.
function km238FusionSeq(w){if(!Number.isSafeInteger(w.gearSeq)||w.gearSeq<0)return null;const used=new Set([...Object.keys(itemdefs),...Object.keys(w.gear||{}),...(w.inv||[]),...(w.depot||[]),...(w.mail200||[]),...Object.values(w.equipment||{})]);let seq=w.gearSeq;while(seq<Number.MAX_SAFE_INTEGER){seq++;if(!used.has('g'+seq))return seq;}return null;}
function km3162Fuse(slot,tier,rar,ids){''')
rep('const plan=km213WalletPlan(state,"fusion",r.gold,r.dust);if(!plan)return null;', 'const plan=km213WalletPlan(state,"fusion",r.gold,r.dust),next=km238FusionSeq(state);if(!plan||next===null)return null;')
rep("let uid;try{while(itemdefs['g'+(state.gearSeq+1)]||state.gear['g'+(state.gearSeq+1)])state.gearSeq++;uid=km332Make",'let uid;try{state.gearSeq=next-1;uid=km332Make')
rep('const ready=open&&km3162Selected.length===r.need&&km209Funds(state,r.gold,r.dust);','const identityOK=km238FusionSeq(state)!==null;const ready=open&&identityOK&&km3162Selected.length===r.need&&km209Funds(state,r.gold,r.dust);')
rep("ready?'Başarı: %100':!open?'Kilitli':km3162Selected.length<r.need?'Malzeme eksik':'Kaynak eksik'","ready?'Başarı: %100':!open?'Kilitli':!identityOK?'Eşya kimliği kontrolü gerekli':km3162Selected.length<r.need?'Malzeme eksik':'Kaynak eksik'")
rep('!d||!d.slot||a.indexOf(id)<0||km332Equipped(id)','!d||!d.slot||a.filter(x=>x===id).length!==1||km200Mail().includes(id)||km332Equipped(id)')
rep('!km332Equipped(id)&&!km364Depot().includes(id)&&d.req<=state.level','!km332Equipped(id)&&!km364Depot().includes(id)&&!km200Mail().includes(id)&&d.req<=state.level')
rep('Kırık Mühür 3.231-P0.4 — Mücevher Güvenliği TEST','Kırık Mühür 3.231-P0.5 — Envanter Güvenliği TEST')
rep(' · 3.231-P0.4 TEST</p>',' · 3.231-P0.5 TEST</p>')
p.write_bytes(s.encode())
