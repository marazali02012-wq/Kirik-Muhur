"""Place obstructed world gate labels outside the unchanged transparent quest HUD."""
import sys,hashlib
from pathlib import Path
source,dest=map(Path,sys.argv[1:3]);base=source.read_bytes()
assert hashlib.sha256(base).hexdigest()=="4c6e5bd0cbd73dd78e41dd2fc0e98fd674047d88cf7e295c49709710fcaf8084"
prior="ctx.restore();badgeText(name,x,y-61,'#d8fff1')}\nfunction km323DrawMissionMarkers()"
new="""ctx.restore();kmQ03GateLabel(name,x,y-61)}
// Use the existing cached HUD geometry; portal visuals, hit radii and routes are unchanged.
function kmQ03GateLabel(name,x,y){
 const hud=km3172HudRects(),quest=hud.find(r=>r.id==='questPanel');
 if(!quest||typeof ctx.getTransform!=='function'){badgeText(name,x,y,'#d8fff1');return;}
 const w=canvas.clientWidth,h=canvas.clientHeight,m=ctx.getTransform();
 if(!w||!h||m.b||m.c||m.a<=0||m.d<=0){badgeText(name,x,y,'#d8fff1');return;}
 const sx=w/canvas.width,sy=h/canvas.height,scx=m.a*sx,scy=m.d*sy;
 const px=(m.a*x+m.e)*sx,py=(m.d*y+m.f)*sy;
 if(py<quest.top-22*scy||py>quest.bottom+22*scy){badgeText(name,x,y,'#d8fff1');return;}
 ctx.save();ctx.font='bold 13px sans-serif';const t=ctx.measureText(name);ctx.restore();
 const half=(t.width/2+3)*scx,up=((t.actualBoundingBoxAscent||13)+3)*scy,down=((t.actualBoundingBoxDescent||3)+3)*scy;
 const box=(a,b)=>({left:a-half,right:a+half,top:b-up,bottom:b+down});
 const intersects=(a,b)=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top;
 if(!intersects(box(px,py),quest)){badgeText(name,x,y,'#d8fff1');return;}
 const pad=4,top=86,bottom=h-78;
 if(2*half+8>w||up+down+top>bottom)return;
 const cx=clamp(px,half+4,w-half-4),cy=clamp(py,top+up,bottom-down);
 const candidates=[[cx,quest.top-down-pad],[quest.right+half+pad,cy],[cx,quest.bottom+up+pad],[quest.left-half-pad,cy]];
 candidates.sort((a,b)=>Math.abs(a[0]-px)+Math.abs(a[1]-py)-Math.abs(b[0]-px)-Math.abs(b[1]-py));
 for(const [nx,ny] of candidates){const r=box(nx,ny);
  if(r.left<4||r.right>w-4||r.top<top||r.bottom>bottom||hud.some(s=>intersects(r,s)))continue;
  badgeText(name,x+(nx-px)/scx,y+(ny-py)/scy,'#d8fff1');return;
 }
}
function km323DrawMissionMarkers()"""
changes=[(prior,new),("return {left:r.left-b.left-3,right:r.right-b.left+3,top:r.top-b.top-3,bottom:r.bottom-b.top+3};}).filter(Boolean);km3172HudCache=", "return {id,left:r.left-b.left-3,right:r.right-b.left+3,top:r.top-b.top-3,bottom:r.bottom-b.top+3};}).filter(Boolean);km3172HudCache=")]
out=base
for old,new in changes:
 a,b=old.encode(),new.encode();assert out.count(a)==1;out=out.replace(a,b)
check=out
for old,new in reversed(changes): check=check.replace(new.encode(),old.encode())
assert check==base
dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(out);print(hashlib.sha256(out).hexdigest(),len(out))
