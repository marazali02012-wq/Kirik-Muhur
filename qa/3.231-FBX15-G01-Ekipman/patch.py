from pathlib import Path
import base64,hashlib,json,sys
src,dst,art=map(Path,sys.argv[1:4])
base='57fc452f2025ec33c9b218eb90455ac66d5576f3a3373359e5d5542a0bcf57df'
b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()==base
s=b.decode()
assets={p.stem:'data:image/webp;base64,'+base64.b64encode(p.read_bytes()).decode() for p in sorted(art.glob('*.webp'))}
assert len(assets)==36 and len([p for p in assets if p.startswith('kadin-')])==12
root=Path(__file__).parent
code=(root/'gear.js').read_text().replace('__ASSETS__',json.dumps(assets,separators=(',',':')))
def replace(a,b): 
 global s
 assert s.count(a)==1, (a[:180],s.count(a))
 s=s.replace(a,b,1)
replace('function km357Icon(d){const paths=',code+'\nfunction km357Icon(d){const next=kmGearNewIcon(d);if(next)return next;const paths=')
replace("return KM3164_STARS[km3164Star(d)]?.c||KM332_RAR[d?.rarity||1].c;", "return kmGearStar(km3164Star(d))?.color||KM332_RAR[d?.rarity||1].c;")
replace("return n?KM3164_STARS[n].n+' '+n+'★':KM332_RAR[d?.rarity||1].n;", "return n?kmGearStar(n).name+' '+n+'★':KM332_RAR[d?.rarity||1].n;")
replace('data-km364slot="${k}" aria-label="${n}"','data-km364slot="${k}" ${kmGearStarAttr(d)} aria-label="${n}"')
replace('data-km364item="${ix}" data-source="${source}"','data-km364item="${ix}" data-source="${source}" ${kmGearStarAttr(d)}')
replace("""style="border-color:${d.slot?km3164Color(d):'#e2b563'}!important" """.rstrip(), """${km3164Star(d)?'':`style="border-color:${d.slot?km3164Color(d):'#e2b563'}!important"`}""")
replace('class="km3162icon" style="--rare:${km3164Color(d)};position:relative"','class="km3162icon" ${kmGearStarAttr(d)} style="--rare:${km3164Color(d)};position:relative"')
replace('<div class="iconbox">${km357Icon(d)}</div>','<div class="iconbox" ${kmGearStarAttr(d)}>${km357Icon(d)}</div>')
replace('<span class="km3164stars">${km3164Star(d)}★</span>', '<span class="km3164stars">${kmGearPips(d)}</span>')
replace('<b class="km3164stars">${km3164Star(d)}★</b>', '<b class="km3164stars">${kmGearPips(d)}</b>')
replace("""<small>${d.slot?'K'+(d.tier||1)+(km3164Star(d)?' · '+km3164Star(d)+'★':''):'Görev'}</small>""",
"""<small>${d.slot?'R'+(d.tier||1)+(km3164Star(d)?' · '+kmGearPips(d):''):'Görev'}</small>""")
replace('</head>', '<style id="km-gear-stars-css">\n'+(root/'gear.css').read_text()+'</style>\n</head>')
dst.write_bytes(s.encode());print(hashlib.sha256(dst.read_bytes()).hexdigest())
