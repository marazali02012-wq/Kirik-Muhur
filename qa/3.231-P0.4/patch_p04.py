from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='6cb5ea881b22dd85b68361350738796cd61573827bcca4622cf58b1155d43bd2';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep('function km3133Gem(id){const m=',"function km3133Gem(id){if(typeof id!=='string')return null;const m=")
rep('function km3133Can(){', '''// P0.4: one recipe contract for production, source and UI.
function km235GemRecipe(action,id){const g=km3133Gem(id);if(!g)return null;if(action==='craft'&&g.l===1)return {action,output:id,gold:60,dust:6,quantity:0,input:null};if(action==='merge'&&g.l<KM3133_MAX)return {action,output:g.k+(g.l+1),gold:0,dust:0,quantity:3,input:id};return null;}
function km236GemSource(g){const r=g.l===1?km235GemRecipe('craft',g.id):km235GemRecipe('merge',g.k+(g.l-1));return r.action==='craft'?`Mücevher üretimi: ${r.gold} altın + ${r.dust} ruh tozu`:`Mücevher birleştirme: ${r.quantity} × ${g.name} ${g.l-1}`;}
function km235GemCanProduce(w,action,id){const r=km235GemRecipe(action,id);if(!r)return false;const bag=km3133San(w.gem133).bag;return (bag[r.output]||0)<KM3133_COUNT&&(r.action==='craft'?km209Funds(w,r.gold,r.dust):(bag[r.input]||0)>=r.quantity);}
function km3133Can(){''')
rep("source:g.l===1?'Mücevher üretimi: 60 altın + 6 ruh tozu':'Alt kademeden 3 aynı taş birleştirme'",'source:km236GemSource(g)')
rep("if(action==='craft'){const plan=km213WalletPlan(state,'gem-craft',60,6);if(!g||g.l!==1||!plan||!add(id,1)||!km213WalletApply(state,plan))return false;}\n else if(action==='merge'){if(!g||g.l>=KM3133_MAX||!take(id,3)||!add(g.k+(g.l+1),1))return false;}","if(action==='craft'||action==='merge'){const r=km235GemRecipe(action,id);if(!r||!km235GemCanProduce(state,action,id))return false;if(action==='craft'){const plan=km213WalletPlan(state,'gem-craft',r.gold,r.dust);if(!plan||!add(r.output,1)||!km213WalletApply(state,plan))return false;}else if(!take(r.input,r.quantity)||!add(r.output,1))return false;}")
rep("!KM332_SLOT_ORDER.includes(slot)||!d.slots[slot]||!add(d.slots[slot],1)","!KM332_SLOT_ORDER.includes(slot)||!g||d.slots[slot]!==id||!add(id,1)")
rep('locked||selected.l>=KM3133_MAX||(d.bag[km3133Stone]||0)<3||(d.bag[selected.k+(selected.l+1)]||0)>=KM3133_COUNT',"locked||!km235GemCanProduce(state,'merge',km3133Stone)")
rep("locked||!km209Funds(state,60,6)||(d.bag[k+'1']||0)>=KM3133_COUNT", "locked||!km235GemCanProduce(state,'craft',k+'1')")
rep('<small>Uygun taşlar: ${km214GemLabel(km3133Selected)}</small>', '<small>Uygun taşlar: ${km214GemLabel(km3133Selected)}</small><small class="km235source">${km236GemSource(selected)}</small>')
rep('Her taş: 60 altın + 6 ruh tozu', "Her taş: ${km235GemRecipe('craft','atk1').gold} altın + ${km235GemRecipe('craft','atk1').dust} ruh tozu")
rep('>Çıkar</button><button data-gact="merge"', '>Çıkar${current?\' · \'+stoneLabel(current):\'\'}</button><button data-gact="merge"')
rep('km3133Change(b.dataset.gact,km3133Stone,km3133Selected);rerender()',"km3133Change(b.dataset.gact,b.dataset.gact==='remove'?current:km3133Stone,km3133Selected);rerender()")
rep('Kırık Mühür 3.231-P0.3 — Yükseltme Güvenliği TEST','Kırık Mühür 3.231-P0.4 — Mücevher Güvenliği TEST')
rep(' · 3.231-P0.3 TEST</p>',' · 3.231-P0.4 TEST</p>')
p.write_bytes(s.encode())
