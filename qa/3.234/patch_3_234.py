from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='d5bbce7aa5004cdccf888891919b255d59352b65332dbdc3c967ab1f47d411fd','Wrong baseline';s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
rep('state.equipment[d.slot]!==id||state.inv.filter(x=>x===id).length!==1||(state.depot||[]).includes(id)||(state.mail200||[]).includes(id))return null;const k=d.slot,l=km335Lv(k)', 'state.equipment[d.slot]!==id||!km209GemGear(state,d.slot))return null;const k=d.slot,l=km335Lv(k)')
rep('!d||d.slot!==k||!w.inv?.includes(id)||seen.has(id)||!Number.isSafeInteger(l)||Math.min(l,km3163Cap(d))<level','!d||!km209GemGear(w,k)||seen.has(id)||!Number.isSafeInteger(l)||Math.min(l,km3163Cap(d))<level')
rep('<div class="km364section">Özellik bonusu</div><div class="km364bonus">','${!km209GemGear(state,k)?\'<p class="km3126note">Ekipman etkin değil. Seviye, sınıf ve eşya sahipliğini kontrol et. Yükseltme kapalı.</p>\':\'\'}<div class="km364section">Özellik bonusu</div><div class="km364bonus">')
rep('Kırık Mühür 3.233 — Ekipman Uygunluğu TEST','Kırık Mühür 3.234 — Yükseltme Güvenliği TEST')
rep(' · 3.233 TEST</p>',' · 3.234 TEST</p>')
p.write_bytes(s.encode())
