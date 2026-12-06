"""V17 -> V18: Mühür Devi (Kule büyük boss'u, görsel 'tower') için 8 yönlü 3D atlas.
Yalnız savaş çizimi; denge, kayıt, ödül, portre ve diğer bosslar değişmez. Hash kilitli, geri dönüşlü."""
import sys,json,hashlib,base64,io
from pathlib import Path
from PIL import Image
BASE='f45f98a810e49968011df0c2a0516d96bb3b590075183afafab8c813501653cb'
def build_art(frames):
 m=json.loads((frames/'meta.json').read_text());dd=m['size'];acts={};clipped=[];cells=0
 for name,f in m['actions'].items():
  sheet=Image.new('RGBA',(8*dd,dd*f))
  for d in range(8):
   for j in range(f):
    img=Image.open(frames/f'{name}-{d}-{j}.png').convert('RGBA');a=img.getchannel('A').point(lambda v:255 if v>=110 else 0).getbbox()
    if not a:raise ValueError((name,d,j))
    if min(a[0],a[1],dd-a[2],dd-a[3])<1:clipped.append([name,d,j,list(a)])
    sheet.paste(img,(d*dd,j*dd));cells+=1
  buf=io.BytesIO();sheet.save(buf,'WEBP',method=5,quality=92,exact=True)
  acts[name]=[f,'data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()]
 assert not clipped,clipped
 art={'role':'boss','w':dd,'o':[[round(x,6) for x in p] for p in m['anchor']],'a':acts,'do':[[round(x,6) for x in p] for p in m['deathAnchor']],'dz':m['deathZoom']}
 return art,cells
OLD_HOOK="return km355Draw(e,type);} const pose=km3111Pose(e);if(kmCastBoss(e,k,pose))return true;"
NEW_HOOK="return km355Draw(e,type);} const pose=km3111Pose(e);if(e.id==='km388-boss'&&(e.boss||e.deathPreview)&&k==='tower'&&kmGiantTowerDef(km388Run?.def)&&kmCastDraw(ctx,'muhur-devi',pose.action,pose.dir,pose.frame*(pose.action==='idle'?1:.5),e.x,e.y,229,24,pose.action==='death'?clamp(e.t/e.life*3,0,1):1))return true;if(kmCastBoss(e,k,pose))return true;"
ANCHOR="function km3111Paint(e,type){"
HELPER="function kmGiantTowerDef(def){return def?.kind==='tower'&&def.large===true&&def.visual==='tower'&&KM3105_TOWER[def.floor-1]===def;}\n"
KEY='const KM_CAST_ART='
def apply(s,art):
 assert s.count(KEY)==1 and s.count(OLD_HOOK)==1 and s.count(ANCHOR)==1 and 'muhur-devi' not in s
 a=s.index(KEY)+len(KEY);cur,end=json.JSONDecoder().raw_decode(s[a:]);n0=len(cur);cur['muhur-devi']=art
 s=s[:a]+json.dumps(cur,separators=(',',':'))+s[a+end:]
 return s.replace(OLD_HOOK,NEW_HOOK).replace(ANCHOR,HELPER+ANCHOR),n0
def revert(s):
 a=s.index(KEY)+len(KEY);cur,end=json.JSONDecoder().raw_decode(s[a:]);del cur['muhur-devi']
 s=s[:a]+json.dumps(cur,separators=(',',':'))+s[a+end:]
 assert s.count(NEW_HOOK)==1 and s.count(HELPER+ANCHOR)==1
 return s.replace(NEW_HOOK,OLD_HOOK).replace(HELPER+ANCHOR,ANCHOR)
if __name__=='__main__':
 src,frames,dst=Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3])
 b=src.read_bytes();assert hashlib.sha256(b).hexdigest()==BASE,'temel V17 değil'
 s=b.decode();art,cells=build_art(frames)
 # KM_CAST_ART JSON round-trip must be byte-identical before we touch it
 a=s.index(KEY)+len(KEY);cur,end=json.JSONDecoder().raw_decode(s[a:]);assert json.dumps(cur,separators=(',',':'))==s[a:a+end],'KM_CAST_ART bayt eşleşmesi yok'
 out,n0=apply(s,art);dst.write_bytes(out.encode())
 assert revert(out).encode()==b,'ters çevirme V17 vermiyor'
 print(json.dumps({'base':BASE,'candidate':hashlib.sha256(out.encode()).hexdigest(),'bytes':len(out.encode()),'castModelsBefore':n0,'frames':cells,'atlasBytes':{k:len(v[1]) for k,v in art['a'].items()}},indent=1))
