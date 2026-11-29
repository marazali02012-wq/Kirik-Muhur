from pathlib import Path
import sys,hashlib
p=Path(sys.argv[1]); b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()=='0a95256fa576a7f26c0aa3ec8146b3f038130e7d751600ba0c7f5b1ed21d3727'; s=b.decode()
extra='''<style id="km243-role-finish">
#modalBody .km242role .km3127model{position:relative;isolation:isolate}
#modalBody .km242role .km3127model:before{content:"";position:absolute;left:50%;bottom:0%;width:56%;height:9%;transform:translateX(-50%);border-radius:50%;border:2px solid #d9ba7b;background:radial-gradient(ellipse,#d8c69777 0%,#a88a5e55 56%,#554b3d 60%,#a88a5e 66%,#554b3d 75%);box-shadow:0 5px 8px #1116;z-index:-1;pointer-events:none}
#modalBody .km242role .km3127model canvas{position:relative;z-index:1}
#modalBody .km242role .km3127hero h2{overflow-wrap:anywhere}
#modalBody .km242role .km3127power{font-variant-numeric:tabular-nums}
@media(max-height:650px){
#modalBody .km242role{gap:3px!important}
#modalBody .km3127screen.km242role[data-domain=hero] .km3127hero{padding:3px!important}
#modalBody .km3127screen.km242role[data-domain=hero] .km3127model{height:140px!important}
#modalBody .km242role .km3127hero h2{font-size:16px!important;line-height:1.15}
#modalBody .km242role .km3127power{font-size:21px!important}
#modalBody .km242role .km3143links{margin:1px 0!important}
#modalBody .km242role .km3143links button{min-height:44px!important}
#modalBody .km242role .km3143xp{margin:0!important;padding:3px 7px!important}
#modalBody .km242role .km3127stats{grid-template-columns:repeat(3,minmax(0,1fr))!important;padding:2px 4px!important;margin:0!important}
#modalBody .km3127screen.km242role[data-domain=hero] .km3127stats div{display:grid!important;grid-template-columns:16px minmax(0,1fr);gap:1px 3px;min-height:36px!important;padding:3px!important;align-items:center!important}
#modalBody .km242role .km3127stats .km242icon{grid-row:1/3;width:15px;height:15px}
#modalBody .km242role .km3127stats small{font-size:10px!important;line-height:1.1;grid-column:2}
#modalBody .km242role .km3127stats b{margin:0!important;grid-column:2;font-size:13px!important;line-height:1.2}
#modalBody .km242role .km3127list .km3127item{min-height:44px!important}
#modalBody .km242role .km3127label{margin:0!important}
#modalBody .km242role .km3165role{margin:0!important}
}
</style>'''
assert s.count('</body>')==1;s=s.replace('</body>',extra+'</body>');s=s.replace('Kırık Mühür 3.242 — Görsel Standart Rol TEST','Kırık Mühür 3.243 — Rol Düzeni TEST').replace(' · 3.242 TEST</p>',' · 3.243 TEST</p>');p.write_bytes(s.encode())
