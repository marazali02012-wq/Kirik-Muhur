from pathlib import Path
import hashlib,sys
p,q=map(Path,sys.argv[1:3])
b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='0230affc6bff015471602542ebd91165bce6044bc41758f5fdb2ae966c0cbd72'
s=b.decode();patched=[]
def replace(a,b):
 global s
 assert s.count(a)==1,(a[:160],s.count(a));s=s.replace(a,b,1)
replace('function km359Paint(g,a,d,f,x,y,z){',Path(__file__).with_name('clarity.js').read_text()+'\nfunction km359Paint(g,a,d,f,x,y,z){')
for name in ['km359Paint','km360Paint','km361Paint','km370Paint','km371Paint','km372Paint','km377Paint','km378Paint','km379Paint','km380Paint']:
 a=s.index('function '+name+'(');b=s.index('\nfunction ',a+10);v=s[a:b]
 assert v.count('g.drawImage(')==1,(name,v.count('g.drawImage('))
 s=s[:a]+v.replace('g.drawImage(','kmClarityBlit(g,',1)+s[b:];patched.append(name)
replace("g.drawImage(model[1].idle,st.dir*2*", "kmClarityBlit(g,model[1].idle,st.dir*2*")
replace("function km364Hero(){const el=$('km364Hero');if(!el)return;const g=el.getContext('2d');g.clearRect(0,0,el.width,el.height);const x=el.width/2,y=el.height-10;",
        "function km364Hero(){const el=$('km364Hero');if(!el)return;const w=260,h=225,scale=km188Display==='lite'?1:Math.min(2,Math.max(1,window.devicePixelRatio||1));const rw=Math.round(w*scale),rh=Math.round(h*scale);if(el.width!==rw||el.height!==rh){el.width=rw;el.height=rh;}const g=el.getContext('2d');g.setTransform(rw/w,0,0,rh/h,0,0);g.clearRect(0,0,w,h);const x=w/2,y=h-10;")
# Retain all artist source bytes exactly; only change the crop rendering.
q.write_bytes(s.encode());print(hashlib.sha256(q.read_bytes()).hexdigest(),patched)
