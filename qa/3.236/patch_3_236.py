from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='c81880df88904dfed42371472dc704328ab816dfddbcc6b8e200ab43cf473ea9';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep("source:'Görev ödülü · eşya eritme',use:'Demirci, mücevher üretimi, füzyon ve gelişim'", "source:'Görev ödülü · Av · Eşya eritme',use:'Demirci, mücevher üretimi, füzyon ve gelişim'")
rep("source:'Görev ödülü · eşya eritme',use:'Demirci, mücevher, füzyon, pet, binek ve kader geliştirme'", "source:'Görev ödülü · Dünya ganimeti · Eşya eritme',use:'Demirci, mücevher, füzyon, pet, binek ve kader geliştirme'")
rep("source:g.l===1?'Mücevher üretimi: 60 altın + 6 ruh tozu':'Alt kademeden 3 aynı taş birleştirme'", "source:km236GemSource(g)")
rep('function km235GemCanProduce(w,action,id){', '''function km236GemSource(g){const r=g.l===1?km235GemRecipe('craft',g.id):km235GemRecipe('merge',g.k+(g.l-1));return r.action==='craft'?`Mücevher üretimi: ${r.gold} altın + ${r.dust} ruh tozu`:`Mücevher birleştirme: ${r.quantity} × ${g.name} ${g.l-1}`;}
function km235GemCanProduce(w,action,id){''')
rep("!KM332_SLOT_ORDER.includes(slot)||!d.slots[slot]||!add(d.slots[slot],1)","!KM332_SLOT_ORDER.includes(slot)||!g||d.slots[slot]!==id||!add(id,1)")
rep('>Çıkar</button><button data-gact="merge"', '>Çıkar${current?\' · \'+stoneLabel(current):\'\'}</button><button data-gact="merge"')
rep("km3133Change(b.dataset.gact,km3133Stone,km3133Selected);rerender()", "km3133Change(b.dataset.gact,b.dataset.gact==='remove'?current:km3133Stone,km3133Selected);rerender()")
rep('Kırık Mühür 3.235 — Mücevher Kaynağı TEST','Kırık Mühür 3.236 — Malzeme Bağlantısı TEST')
rep(' · 3.235 TEST</p>',' · 3.236 TEST</p>')
p.write_bytes(s.encode())
