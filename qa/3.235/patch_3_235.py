from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]); b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='6640be377ff34134e4ab7593fb76d0a8f4a1d9168c90ba64ba7f567e56bd2113';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep("function km3133Gem(id){const m=", "function km3133Gem(id){if(typeof id!=='string')return null;const m=")
rep('function km3133Can(){', '''// 3.235: one recipe contract for existing gem acquisition, consumption and UI.
function km235GemRecipe(action,id){const g=km3133Gem(id);if(!g)return null;if(action==='craft'&&g.l===1)return {action,output:id,gold:60,dust:6,quantity:0,input:null};if(action==='merge'&&g.l<KM3133_MAX)return {action,output:g.k+(g.l+1),gold:0,dust:0,quantity:3,input:id};return null;}
function km235GemCanProduce(w,action,id){const r=km235GemRecipe(action,id);if(!r)return false;const bag=km3133San(w.gem133).bag;return (bag[r.output]||0)<KM3133_COUNT&&(r.action==='craft'?km209Funds(w,r.gold,r.dust):(bag[r.input]||0)>=r.quantity);}
function km3133Can(){''')
rep("if(action==='craft'){const plan=km213WalletPlan(state,'gem-craft',60,6);if(!g||g.l!==1||!plan||!add(id,1)||!km213WalletApply(state,plan))return false;}\n else if(action==='merge'){if(!g||g.l>=KM3133_MAX||!take(id,3)||!add(g.k+(g.l+1),1))return false;}","if(action==='craft'||action==='merge'){const r=km235GemRecipe(action,id);if(!r||!km235GemCanProduce(state,action,id))return false;if(action==='craft'){const plan=km213WalletPlan(state,'gem-craft',r.gold,r.dust);if(!plan||!add(r.output,1)||!km213WalletApply(state,plan))return false;}else if(!take(r.input,r.quantity)||!add(r.output,1))return false;}")
rep("locked||selected.l>=KM3133_MAX||(d.bag[km3133Stone]||0)<3||(d.bag[selected.k+(selected.l+1)]||0)>=KM3133_COUNT", "locked||!km235GemCanProduce(state,'merge',km3133Stone)")
rep("locked||!km209Funds(state,60,6)||(d.bag[k+'1']||0)>=KM3133_COUNT", "locked||!km235GemCanProduce(state,'craft',k+'1')")
rep('<small>Uygun taşlar: ${km214GemLabel(km3133Selected)}</small>', '''<small>Uygun taşlar: ${km214GemLabel(km3133Selected)}</small><small class="km235source">Kaynak: ${selected.l===1?`${km235GemRecipe('craft',selected.id).gold} altın + ${km235GemRecipe('craft',selected.id).dust} ruh tozu ile üretim`:`${km235GemRecipe('merge',selected.k+(selected.l-1)).quantity} × ${selected.name} ${selected.l-1} birleştirme`}</small>''')
rep('Her taş: 60 altın + 6 ruh tozu', "Her taş: ${km235GemRecipe('craft','atk1').gold} altın + ${km235GemRecipe('craft','atk1').dust} ruh tozu")
rep('Kırık Mühür 3.234 — Yükseltme Güvenliği TEST','Kırık Mühür 3.235 — Mücevher Kaynağı TEST')
rep(' · 3.234 TEST</p>',' · 3.235 TEST</p>')
p.write_bytes(s.encode())
