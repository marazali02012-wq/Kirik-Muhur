from pathlib import Path
import base64,json,hashlib,sys
src,dst=map(Path,sys.argv[1:3]); b=src.read_bytes()
base='8f0eb4fefbfd4d918665c0a1be0a0f3a6c1eda13d72de22da6c2135f0d5a68a6'
assert hashlib.sha256(b).hexdigest()==base
s=b.decode();home=Path(__file__).parent
def uri(p,mime):return 'data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
im={p.stem.split('_')[0]:uri(p,'image/webp') for p in sorted((home/'art').glob('*.webp')) if not p.name.startswith('X-')}
n={int(p.stem.split('_')[1]):uri(p,'image/webp') for p in sorted((home/'art').glob('E*.webp'))}
fn=['weapon','helm','armor','gloves','legs','boots','necklace','ring','talisman','earring']
f={k:im['F%02d'%(i+1)] for i,k in enumerate(fn)}
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:180],s.count(a))
 s=s.replace(a,b,1)
css=(home/'theme.css').read_text()+':root{'+''.join('--g-'+k+':url("'+v+'");' for k,v in im.items() if k.startswith(('A','B')))+'}'
payload=(home/'theme.js').read_text().replace('__ARTS__',json.dumps({k:v for k,v in im.items() if k.startswith(('C','D')) and k not in ('D05','D06')},separators=(',',':'))).replace('__CSS__',json.dumps(css))
direct=(home/'direct.js').read_text().replace('__F__',json.dumps(f,separators=(',',':'))).replace('__E__',json.dumps(n,separators=(',',':'))).replace('__VIEWS__',json.dumps([uri(home/'art'/('X-'+k+'.webp'),'image/webp') for k in ('on','capraz','yan','arka')])).replace('__GLB__',uri(home.parent/'3d/Kirik_Muhur_Yesim_Muhur.glb','model/gltf-binary'))
rep('function km364Slots(k){',direct+'\nfunction km364Slots(k){')
rep("""${k==='weapon'?'⚔':KM332_ICON[k]}</span>""","""${kmG01Slot(k)||(k==='weapon'?'⚔':KM332_ICON[k])}</span>""")
rep("""${km3164Star(d)?'':`style="border-color:${d.slot?km3164Color(d):'#e2b563'}!important"`}>${km357Icon(d)}""","""${km3164Star(d)?'':kmG01Rarity(d)||'style="border-color:#e2b563!important"'}>${km357Icon(d)}""")
rep("""<span class="km364stats">SAL ${p.attack} • SAV ${p.def} • CAN ${p.maxHp}</span>""","""<span class="km364stats"><span class="km-g01-atk">SAL ${p.attack}</span> • <span class="km-g01-def">SAV ${p.def}</span> • <span class="km-g01-hp">CAN ${p.maxHp}</span></span>""")
rep("""Uygun mücevher: ${km214GemLabel(d.slot)}<br>""","""<span class="km-g01-gem">Uygun mücevher: ${km214GemLabel(d.slot)}</span><br>""")
rep("""</div><div class="sep">Özellikler</div>""","""</div>${d.slot?kmG01ModelPanel(d):''}<div class="sep">Özellikler</div>""")
rep("""body.append(shade);const re=()=>km332Bag(body);""","""body.append(shade);kmG01ModelBind(shade);const re=()=>km332Bag(body);""")
rep('</body>', '<script id="km-g01-visual-pass">\n'+payload+'\n</script>\n</body>')
dst.write_bytes(s.encode());print(hashlib.sha256(dst.read_bytes()).hexdigest())
