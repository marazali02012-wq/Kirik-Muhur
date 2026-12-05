from pathlib import Path
import sys,hashlib
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='df9636b689333633cd4ef12d502d45a10bae1e1d571d80d420b2a3109fd87ed8','Wrong baseline'
s=b.decode()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:80],s.count(a));s=s.replace(a,b)
rep("const both=!side.hidden&&!guide.hidden;km188More.hidden=!both;", "const short=matchMedia('(orientation:portrait) and (max-height:650px)').matches,skip=$('km185Skip');const both=!side.hidden&&(!guide.hidden||(short&&!skip.hidden));km188More.hidden=!both;")
rep('#app .hud #questPanel #km188More[hidden],#app .hud #questPanel.km188Compact #km329Side,#app .hud #questPanel.km188Compact #km186Guide{display:none!important}', '#app .hud #questPanel #km188More[hidden],#app .hud #questPanel.km188Compact #km329Side,#app .hud #questPanel.km188Compact #km186Guide{display:none!important}\n@media(orientation:portrait) and (max-height:650px){#app .hud #questPanel.km188Compact #km185Skip{display:none!important}#app .hud #questPanel #km188More{min-height:44px!important}}')
rep('Kırık Mühür 3.224 — Ödül Görsel Düzeni TEST','Kırık Mühür 3.225 — Görev Paneli TEST')
rep(' · 3.224 TEST</p>',' · 3.225 TEST</p>')
p.write_bytes(s.encode())
