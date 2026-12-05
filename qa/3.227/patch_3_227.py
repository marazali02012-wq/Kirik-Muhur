from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='73e076104573921019a61c12159425ea9cc7ca2f2b49eca3c460ecef17382b63'
s=b.decode();css='''<style id="km227-equip-layout">
@media (orientation:portrait){
#app #km331Equip{width:min(270px,calc(100vw - min(142px,40vw) - 16px))!important;grid-template-columns:34px minmax(0,1fr) 44px!important;gap:3px!important}
#app #km331Equip .ic{grid-column:1;grid-row:1}
#app #km331Equip .ic+div{grid-column:2/4;grid-row:1;min-width:0}
#app #km331EqGo{grid-column:1/3;grid-row:2}
#app #km331EqX{grid-column:3;grid-row:2}
#app:has(#km331Equip:not([hidden])) #km331Gains{bottom:calc(238px + env(safe-area-inset-bottom,0px))!important}
}
</style>'''
assert s.count('</head>')==1;s=s.replace('</head>',css+'</head>');
for a,c in [('Kırık Mühür 3.226 — Ganimet Kayıt TEST','Kırık Mühür 3.227 — Kuşanma Düzeni TEST'),(' · 3.226 TEST</p>',' · 3.227 TEST</p>')]:
 assert s.count(a)==1;s=s.replace(a,c)
p.write_bytes(s.encode())
