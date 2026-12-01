from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='177067db2adc9f1b33626723b23d42d3861a9f42a92b866d293a8ed95cba9963';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep('state.equipment[d.slot]!==id||state.inv.filter(x=>x===id).length!==1||(state.depot||[]).includes(id)||(state.mail200||[]).includes(id))return null;const k=d.slot,l=km335Lv(k)', 'state.equipment[d.slot]!==id||!km209GemGear(state,d.slot))return null;const k=d.slot,l=km335Lv(k)')
rep('!d||d.slot!==k||!w.inv?.includes(id)||seen.has(id)||!Number.isSafeInteger(l)||Math.min(l,km3163Cap(d))<level','!d||!km209GemGear(w,k)||seen.has(id)||!Number.isSafeInteger(l)||Math.min(l,km3163Cap(d))<level')
rep('<div class="km364section">Özellik bonusu</div><div class="km364bonus">','${!km209GemGear(state,k)?\'<p class="km3126note" style="color:#64251c!important;background:#fff0dc;border:1px solid #b88763;padding:6px 8px;border-radius:4px;line-height:1.3">Ekipman etkin değil. Seviye, sınıf ve eşya sahipliğini kontrol et. Yükseltme kapalı.</p>\':\'\'}<div class="km364section">Özellik bonusu</div><div class="km364bonus">')
rep('old=km364BonusAt(d,l),next=km364BonusAt(d,Math.min(l+1,cap)),batch=km218ForgePlan(id,10)', 'eligible=km209GemGear(state,k),old=eligible?km364BonusAt(d,l):{atk:0,def:0},next=eligible?km364BonusAt(d,Math.min(l+1,cap)):{atk:0,def:0},batch=km218ForgePlan(id,10)')
rep("max?'—':c.gold+' altın'", "!eligible?'Kilitli':max?'—':c.gold+' altın'")
rep("max?'':c.toz+' ruh tozu'", "!eligible||max?'':c.toz+' ruh tozu'")
rep(":'Yükseltme için kaynak veya kademe yetersiz'}</div><div class=\"km364uprow\">", ":!eligible?'Ekipman uygun değil':'Yükseltme için kaynak veya kademe yetersiz'}</div><div class=\"km364uprow\">")
rep('Kırık Mühür 3.231-P0.2 — Ekipman Uygunluğu TEST','Kırık Mühür 3.231-P0.3 — Yükseltme Güvenliği TEST')
rep(' · 3.231-P0.2 TEST</p>',' · 3.231-P0.3 TEST</p>')
p.write_bytes(s.encode())
