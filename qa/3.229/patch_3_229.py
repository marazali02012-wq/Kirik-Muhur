from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('index.html')
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='7f6d35a99ea702cab9e621bf19d9340c2d7964cae3382f81b151cc124ea04932','Wrong baseline'
s=b.decode()
css='''<style id="km229-preview-toast-spacing">
html[data-km220-preview=true] #app[data-km-screen=world] .hud #toast{max-width:calc(100vw - 128px)!important}
</style>'''
assert s.count('</head>')==1;s=s.replace('</head>',css+'</head>')
for a,c in [('Kırık Mühür 3.228 — Kaynak Ganimeti TEST','Kırık Mühür 3.229 — Bildirim Düzeni TEST'),(' · 3.228 TEST</p>',' · 3.229 TEST</p>')]:
 assert s.count(a)==1;s=s.replace(a,c)
p.write_bytes(s.encode())
