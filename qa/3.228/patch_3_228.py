from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='dda0ec9fce4c29878725eff0c1f8723b4aa3ab4cb4dbdbaeb0c3acc3ea0e4970','Wrong baseline'
s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep("'growth-reward','quest-reward'].includes(route)","'growth-reward','quest-reward','world-loot'].includes(route)")
rep("function pickDrop(d){if(d.taken)return;if(d.type==='gear'&&!km388Run)return km226PickWorldGear(d);",'''function km228PickWorldResource(d){
 if(km202Tx||!km3134Can()||!state.drops.includes(d)||performance.now()<(d.km226RetryAt||0))return false;
 const ok=km222Settle(()=>{
  if(d.type==='relic'&&!state.inv.includes('relic'))return !!addItem('relic');
  const plan=km213WalletPlan(state,'world-loot',0,1);
  if(!plan||!km213WalletApply(state,plan))return false;
  notify('Ruh tozu +1');return true;
 },false,'Ganimet kaydedilemedi. Ganimet yerde kaldı.');
 if(!ok){d.km226RetryAt=performance.now()+1500;return false;}
 d.taken=true;state.drops=state.drops.filter(x=>!x.taken);return true;
}
function pickDrop(d){if(d.taken)return;if(!km388Run)return d.type==='gear'?km226PickWorldGear(d):km228PickWorldResource(d);''')
rep('Kırık Mühür 3.227 — Kuşanma Düzeni TEST','Kırık Mühür 3.228 — Kaynak Ganimeti TEST')
rep(' · 3.227 TEST</p>',' · 3.228 TEST</p>')
p.write_bytes(s.encode())
