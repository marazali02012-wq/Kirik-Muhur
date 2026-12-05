"""Hash-gated FBX15 P0/Q03 patch: keep a visible gate label inside the screen.

Root cause: kmQ03GateLabel only moved a gate label away from the quest panel. Every
other path drew it centred on the portal, so a portal at the camera edge cut the
label ("FENER KÖYÜ" -> "KÖYÜ"). Now, while any part of the label would be on screen, the
label is shifted horizontally into [4, width-4]; if that shift reaches the quest
panel, the existing panel-avoidance search places it. Labels fully off screen stay off.
usage: python3 patch_gate_edge.py <base 41671ace… index.html> <out index.html>"""
import hashlib, sys
from pathlib import Path
BASE = '41671ace6aaef0141776184a0b7730a12f8bd1ec7e445c8e42ab0892e58affbf'
src, out = map(Path, sys.argv[1:3]); b = src.read_bytes()
assert hashlib.sha256(b).hexdigest() == BASE, 'unexpected base HTML'
pairs = [
(""" if(py<quest.top-22*scy||py>quest.bottom+22*scy){badgeText(name,x,y,'#d8fff1');return;}
 ctx.save();ctx.font='bold 13px sans-serif';const t=ctx.measureText(name);ctx.restore();
 const half=(t.width/2+3)*scx,up=((t.actualBoundingBoxAscent||13)+3)*scy,down=((t.actualBoundingBoxDescent||3)+3)*scy;
 const box=(a,b)=>({left:a-half,right:a+half,top:b-up,bottom:b+down});
 const intersects=(a,b)=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top;
 if(!intersects(box(px,py),quest)){badgeText(name,x,y,'#d8fff1');return;}""",
""" ctx.save();ctx.font='bold 13px sans-serif';const t=ctx.measureText(name);ctx.restore();
 const half=(t.width/2+3)*scx,up=((t.actualBoundingBoxAscent||13)+3)*scy,down=((t.actualBoundingBoxDescent||3)+3)*scy;
 const box=(a,b)=>({left:a-half,right:a+half,top:b-up,bottom:b+down});
 const intersects=(a,b)=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top;
 // FBX15-Q03: a label that would be cut at a screen edge is moved fully inside it.
 const seen=px+half>0&&px-half<w,ex=seen&&2*half+8<=w?clamp(px,half+4,w-half-4):px,edge=()=>badgeText(name,x+(ex-px)/scx,y,'#d8fff1');
 if(py<quest.top-22*scy||py>quest.bottom+22*scy){edge();return;}
 if(!intersects(box(ex,py),quest)){edge();return;}"""),
]
for old, new in pairs:
    assert b.count(old.encode()) == 1, old[:80]; b = b.replace(old.encode(), new.encode(), 1)
back = b
for old, new in reversed(pairs): back = back.replace(new.encode(), old.encode(), 1)
assert back == src.read_bytes()
out.write_bytes(b); print(hashlib.sha256(b).hexdigest(), len(b))
