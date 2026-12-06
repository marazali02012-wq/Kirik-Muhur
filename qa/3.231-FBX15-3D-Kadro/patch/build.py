from pathlib import Path
import sys,json,hashlib,base64
a,b=map(Path,sys.argv[1:3]);raw=a.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='0b6478a2c353ffb70ff7785e3f525badc97ff4e68a40bc950785e67320ca382a'
p=Path(__file__).parent;s=raw.decode()
meta=json.loads((p/'manifest.json').read_text()); d={}
for k,m in meta.items():
 d[k]={'role':m['role'],'w':m['size'],'o':[[round(x,6) for x in pos] for pos in m['anchor']],'a':{},'do':[[round(x,6) for x in pos] for pos in m.get('deathAnchor',[])],'dz':m.get('deathZoom',1)}
 for act,f in m['webp'].items():d[k]['a'][act]=[m['actions'][act],'data:image/webp;base64,'+base64.b64encode((p/'art'/f).read_bytes()).decode()]
def rep(x,y):
 global s
 assert s.count(x)==1,(x[:150],s.count(x));s=s.replace(x,y,1)
rep('function km3111Paint(e,type){', (p/'runtime.js').read_text().replace('__CAST__',json.dumps(d,separators=(',',':')))+'\nfunction km3111Paint(e,type){')
rep("const {action,frame,dir}=km3111Pose(e),im=km3111Model(k,action,frame,dir)", "const pose=km3111Pose(e);if(kmCastBoss(e,k,pose))return true;const {action,frame,dir}=pose,im=km3111Model(k,action,frame,dir)")
rep("function sprite(ent,type){", "function sprite(ent,type){\n if(kmCastNpc(ent,type))return;")
rep("const scout=a.role==='scout';const ready=scout?", "if(kmCastDraw(ctx,a.id,motion,a.dir,a.moving?Math.floor(f/2):f,a.x,a.y,87,13))return;const scout=a.role==='scout';const ready=scout?")
rep("const {a,m,dir,f}=km376Pose(ent,type),im=km376Load(type,a);","const {a,m,dir,f}=km376Pose(ent,type);if(type==='thorn'&&kmCastDraw(ctx,'diken-kurdu',a,Math.round(dir/2),Math.floor(f*KM_CAST_ART['diken-kurdu'].a[a][0]/m.n),ent.x,ent.y,118,17,a==='death'?clamp(ent.t/ent.life*2.8,0,1):1))return true;const im=km376Load(type,a);")
rep("function km3155Paint(g,k,x,y,size,dir=0,frame=0){if(!km3155Ready(k))","function km3155Paint(g,k,x,y,size,dir=0,frame=0){if(k==='pet'&&kmCastDraw(g,'ruh-tilkisi',size<100&&state.moving?'walk':'idle',dir,Math.floor(frame/2),x,y,size*1.15))return true;if(!km3155Ready(k))")
rep("function km330DrawNpc(r){const c=$('km330Npc');if(!c)return;","function km330DrawNpc(r){const c=$('km330Npc');if(!c)return;if(r.npcId&&kmCastPortrait(c,r.npcId,1))return;")
rep("function km3106Portrait(def,cv=$('km3106Portrait')){if(!cv)return;","function km3106Portrait(def,cv=$('km3106Portrait')){if(!cv)return;if(kmCastPortrait(cv,kmCastBossName(def.kind),1))return;")
b.write_bytes(s.encode());print(hashlib.sha256(b.read_bytes()).hexdigest(),len(d))
