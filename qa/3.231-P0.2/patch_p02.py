from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]); b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()=='949b760d21e7099877df919667ff3f9c327932d702484d2f93610ebe1e80defa'; s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep('for(let id of Object.values(state.equipment)){const e=itemdefs[id];if(e){p.attack+=e.atk;p.def+=e.def}}','for(const slot of KM332_SLOT_ORDER){if(km209GemGear(state,slot)){const e=itemdefs[state.equipment[slot]];p.attack+=e.atk;p.def+=e.def}}')
rep('function km335Bonus(k){return km3163Bonus(itemdefs[state.equipment[k]],km335Lv(k));}','function km335Bonus(k){return km209GemGear(state,k)?km3163Bonus(itemdefs[state.equipment[k]],km335Lv(k)):{atk:0,def:0};}')
rep('return !!(KM332_SLOT_ORDER.includes(slot)&&d&&d.slot===slot&&Array.isArray(w.inv)&&w.inv.includes(id));','return !!(KM332_SLOT_ORDER.includes(slot)&&d&&d.slot===slot&&Array.isArray(w.inv)&&w.inv.filter(x=>x===id).length===1&&!(w.depot||[]).includes(id)&&!(w.mail200||[]).includes(id)&&km381Allowed(id,w.classId,w.level,w.inv));')
rep('Kırık Mühür 3.231-P0.1 — Görev Kontrolü TEST','Kırık Mühür 3.231-P0.2 — Ekipman Uygunluğu TEST')
rep(' · 3.231-P0.1 TEST</p>',' · 3.231-P0.2 TEST</p>')
p.write_bytes(s.encode())
