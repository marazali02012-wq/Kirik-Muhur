"""V18 -> V19: Mühür Devi atlası KayKit Knight (CC0) tabanlı yeni atlasla değişir.
Yalnız KM_CAST_ART['muhur-devi'] ve çizim boyu (229 -> 294, gölge 24 -> 31: 256 px kare, daha geniş kadraj;
ekrandaki boy V18 ile aynı kalır). Hash kilitli, geri dönüşlü."""
import sys,json,hashlib,importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('p18',Path(__file__).resolve().parent.parent/'FBX18-Kule-Muhur-Devi'/'patch_muhur_devi.py');p18=importlib.util.module_from_spec(spec);spec.loader.exec_module(p18)
BASE='2b259175d786bfd874f0426fd19ebebc90ce6963bbad2bb96aec0db169987de1'
KEY='const KM_CAST_ART='
OLD="kmCastDraw(ctx,'muhur-devi',pose.action,pose.dir,pose.frame*(pose.action==='idle'?1:.5),e.x,e.y,229,24,"
NEW="kmCastDraw(ctx,'muhur-devi',pose.action,pose.dir,pose.frame*(pose.action==='idle'?1:.5),e.x,e.y,294,31,"
# KÖK NEDEN düzeltmesi: önbellek bir hareket atlasını atıp yenisini çözerken kmCastDraw false dönüyor ve çağıran
# eski kod modeline düşüyordu (gerçek savaşta 12 sn'de 4 kare). Hazır değilse aynı modelin son hazır karesi çizilir.
DRAW_OLD="function kmCastDraw(g,k,a,d,f,x,y,sz,shadow=null,opacity=1){\n const s=kmCastGet(k,a);if(!s?.ready)return false;\n"
DRAW_NEW="const KM_CAST_LAST=new Map();\nfunction kmCastDraw(g,k,a,d,f,x,y,sz,shadow=null,opacity=1){\n let s=kmCastGet(k,a);if(s?.ready){const act=s.m.a[a]?a:'idle';KM_CAST_LAST.delete(k);KM_CAST_LAST.set(k,{s,act});while(KM_CAST_LAST.size>4)KM_CAST_LAST.delete(KM_CAST_LAST.keys().next().value);}else{const L=KM_CAST_LAST.get(k);if(!L||!L.s.img.complete||!L.s.img.naturalWidth)return false;s=L.s;a=L.act;f=0;}\n"
def swap(s,art):
 a=s.index(KEY)+len(KEY);cur,end=json.JSONDecoder().raw_decode(s[a:]);assert json.dumps(cur,separators=(',',':'))==s[a:a+end]
 old=cur['muhur-devi'];cur['muhur-devi']=art;return s[:a]+json.dumps(cur,separators=(',',':'))+s[a+end:],old
if __name__=='__main__':
 src,frames,dst=Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3])
 b=src.read_bytes();assert hashlib.sha256(b).hexdigest()==BASE,'temel V18 değil';s=b.decode()
 assert s.count(KEY)==1 and s.count(OLD)==1 and NEW not in s and s.count(DRAW_OLD)==1 and 'KM_CAST_LAST' not in s
 art,cells=p18.build_art(frames);out,old=swap(s,art);out=out.replace(OLD,NEW).replace(DRAW_OLD,DRAW_NEW);dst.write_bytes(out.encode())
 back,_=swap(out.replace(NEW,OLD).replace(DRAW_NEW,DRAW_OLD),old);assert back.encode()==b,'ters çevirme V18 vermiyor'
 print(json.dumps({'base':BASE,'candidate':hashlib.sha256(out.encode()).hexdigest(),'bytes':len(out.encode()),'frames':cells,'w':art['w'],'atlasBytes':{k:len(v[1]) for k,v in art['a'].items()}},indent=1))
