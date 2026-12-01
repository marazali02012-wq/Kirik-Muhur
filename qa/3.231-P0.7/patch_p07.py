from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='3fa9ec11617c0eab5d03631a207e3325ef82db7715eb5752d7b9111bd7fda84d','Wrong baseline';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep('function km332Equip(id){', '''// 3.237: preview exactly the equipment state accepted by the combat rules, without changing inventory.
function km237Candidate(w,id){const d=typeof id==='string'&&Object.hasOwn(itemdefs,id)?itemdefs[id]:null;if(!d||!KM332_SLOT_ORDER.includes(d.slot))return null;const next={...w,equipment:{...w.equipment,[d.slot]:id}};return km209GemGear(next,d.slot)?next:null;}
function km237Compare(w,id){const next=km237Candidate(w,id);if(!next)return null;const slot=itemdefs[id].slot;const value=x=>{const gem=km3133Bonus(x),d=km209GemGear(x,slot)?itemdefs[x.equipment[slot]]:null,b=d?km3163Bonus(d,x.slotEn?.[slot]||0):{atk:0,def:0},combat=km215Stats(x);return {atk:(d?.atk||0)+b.atk+gem.atk,def:(d?.def||0)+b.def+gem.def,hp:gem.hp,crit:combat.crit,pierce:combat.pierce};};const a=value(w),b=value(next);return Object.fromEntries(Object.keys(a).map(k=>[k,b[k]-a[k]]));}
function km332Equip(id){''')
rep('state.equipment[d.slot]!==id&&!km381Allowed(id)){notify(d.req&&state.level<d.req?"Seviye "+d.req+" gerekir":"Bu silah sınıfına uygun değil");', 'state.equipment[d.slot]!==id&&!km237Candidate(state,id)){notify(d.req&&state.level<d.req?"Seviye "+d.req+" gerekir":"Ekipman sınıfı, yuvası veya sahipliği uygun değil");')
rep("delta=n=>n>0?'+'+n:String(n);const compare=d.slot&&!eq&&source==='bag'?", "delta=n=>n>0?'+'+n:String(n),diff=d.slot&&!eq&&source==='bag'?km237Compare(state,id):null;const compare=d.slot&&!eq&&source==='bag'?")
rep('''<span>Saldırı ${delta(km198Effective(d).atk-km198Effective(cur).atk)} · Savunma ${delta(km198Effective(d).def-km198Effective(cur).def)}</span><small>Etkin yuva bonusu karşılaştırmaya dahil.</small><small>Kritik olasılığı: ${delta(km215GearCrit(d)-km215GearCrit(cur))} yüzde puan</small>${!km381Allowed(id)?'<small>Kuşanma koşulları karşılanmıyor.</small>':''}''','''${diff?`<span>Saldırı ${delta(diff.atk)} · Savunma ${delta(diff.def)} · Can ${delta(diff.hp)}</span><small>Yuva, mücevher ve set bonusları dahil.</small><small>Kritik olasılığı: ${delta(diff.crit)} yüzde puan</small><small>Zırh kırma: ${delta(diff.pierce)} yüzde puan</small>`:'<small>Kuşanma koşulları karşılanmıyor. Bonus değişimi uygulanamaz.</small>'}''')
rep("${!eq&&!km381Allowed(id)?'disabled':''}","${!eq&&!km237Candidate(state,id)?'disabled':''}")
rep('Kırık Mühür 3.231-P0.6 — Ödül Güvenliği TEST','Kırık Mühür 3.231-P0.7 — Ekipman Savaş Etkisi TEST')
rep(' · 3.231-P0.6 TEST</p>',' · 3.231-P0.7 TEST</p>')
rep("source:'Görev ödülü · eşya eritme',use:'Demirci, mücevher üretimi, füzyon ve gelişim'", "source:'Görev ödülü · Av · Eşya eritme',use:'Demirci, mücevher üretimi, füzyon ve gelişim'")
rep("source:'Görev ödülü · eşya eritme',use:'Demirci, mücevher, füzyon, pet, binek ve kader geliştirme'", "source:'Görev ödülü · Dünya ganimeti · Eşya eritme',use:'Demirci, mücevher, füzyon, pet, binek ve kader geliştirme'")
p.write_bytes(s.encode())
