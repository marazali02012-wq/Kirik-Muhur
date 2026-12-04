import bpy, json, math, sys, random
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
from math import sin,cos,pi
P=Path(sys.argv[sys.argv.index('--')+1]); P.mkdir(parents=True,exist_ok=True)
def mat(name, color, metal=0):
 key=f"{name}-{color}"
 m=bpy.data.materials.get(key) or bpy.data.materials.new(key);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=.64;p.inputs['Metallic'].default_value=metal
 return m
def attach(o,parent):
 if parent:
  bpy.context.view_layer.update();mw=o.matrix_world.copy();o.parent=parent;o.matrix_world=mw
 return o
def j(n,p,par=None):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.location=p;o.empty_display_size=.12
 return attach(o,par)
def ico(n,p,s,m,par=None,sub=2):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=p)
 o=bpy.context.object;o.name=n;o.scale=s;o.data.materials.append(m);return attach(o,par)
def box(n,p,s,m,par=None,bev=.035,rotz=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=rotz
 if bev:
  b=o.modifiers.new('Döküm pahı','BEVEL');b.width=bev;b.segments=1;b.limit_method='ANGLE'
 o.data.materials.append(m);return attach(o,par)
def cone(n,p,r1,r2,dep,m,par=None,v=8):
 bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r1,radius2=r2,depth=dep,location=p)
 o=bpy.context.object;o.name=n;o.data.materials.append(m);return attach(o,par)
def rod(n,a,b,r1,r2,m,par=None,v=8):
 d=Vector(b)-Vector(a);o=cone(n,(Vector(a)+Vector(b))/2,r1,r2,d.length,m,None,v);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return attach(o,par)
def rings(n,data,m,par=None,v=10):
 verts=[(x+rx*cos(i*math.tau/v),y+ry*sin(i*math.tau/v),z) for z,x,y,rx,ry in data for i in range(v)]
 fs=[tuple(reversed(range(v))),tuple(range(len(verts)-v,len(verts)))]
 for k in range(len(data)-1):
  for i in range(v):
   a=k*v+i;b=k*v+(i+1)%v;fs.append((a,b,b+v,a+v))
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],fs);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);o.data.materials.append(m);return attach(o,par)
dark=mat('Derin gölge',(.058,.041,.034));eye=mat('Obsidyen göz',(.023,.016,.013));silver=mat('Kalay',(.54,.58,.55),.32);buck=mat('Oymalı pirinç',(.69,.44,.139),.35);boot=mat('Deri',(.22,.10,.052));bone=mat('Krem',(.83,.75,.59));jade=mat('Yeşim',(.10,.58,.418),.12)
cast={
 'elder':('elder',(.24,.43,.37),(.69,.49,.32)), 'smith':('smith',(.40,.208,.134),(.69,.42,.24)), 'groom':('groom',(.41,.33,.18),(.66,.478,.314)),
 'ranger':('ranger',(.26,.41,.18),(.76,.55,.36)), 'herbalist':('herbalist',(.39,.27,.49),(.69,.49,.34)), 'scribe':('scribe',(.31,.44,.52),(.67,.47,.33)),
 'keeper':('keeper',(.43,.21,.16),(.60,.39,.25)), 'hermit':('hermit',(.31,.34,.45),(.75,.55,.37)),
 'valeGuide':('ranger',(.22,.47,.48),(.62,.41,.24)), 'valeScribe':('scribe',(.42,.28,.43),(.81,.57,.40)),
 'crystalGuide':('keeper',(.22,.36,.51),(.76,.49,.31)), 'crystalKeeper':('herbalist',(.30,.48,.43),(.61,.42,.28)),
 'ironGuide':('groom',(.46,.33,.19),(.72,.50,.32)), 'ironSmith':('smith',(.25,.31,.36),(.65,.50,.39)),
 'ambient-guard':('keeper',(.39,.32,.17),(.68,.44,.24)), 'ambient-scout':('ranger',(.36,.44,.28),(.63,.48,.31))
}
female={'ranger','herbalist','scribe','hermit','valeScribe','crystalKeeper','ironGuide'}
def person(name):
 role,col,sk=cast[name]; slim=name in female
 c=mat('Boyalı kumaş',col);hi=mat('Dokuma kenarı',tuple(min(.86,v*1.28+.05) for v in col));skin=mat('Ten',sk);hair=mat('Saç',(.27,.23,.19) if role in ('elder','hermit') else (.15,.085,.046))
 wide=.60 if role=='smith' else .49 if role in ('keeper','groom') else .43
 root=j('Gövde kontrolü',(0,0,0));tor=j('Gövde salınımı',(0,0,.71),root)
 coat=role in ('elder','scribe','hermit','herbalist')
 rings('Katmanlı giysi',[(.37 if coat else .62,0,.02,wide*.55,.235),(.70,0,.01,wide*.38,.215),(1.08,0,0,wide*.53,.245),(1.29,0,.01,wide*.51,.212),(1.43,0,0,.157,.135)],c,tor,10)
 rings('Etek/ceket kenarı',[(.385 if coat else .61,0,.02,wide*.558,.241),(.427 if coat else .657,0,.017,wide*.556,.24)],hi,tor,10)
 box('Kemer',(0,-.116,.805),(.56 if role=='smith' else .465,.29,.078),boot,tor,.018)
 box('Tokası',(0,-.263,.804),(.107,.055,.092),buck,tor,.016)
 ico('Baş şekli',(0,-.02,1.67),(.275 if slim else .306,.248,.293 if slim else .316),skin,tor)
 ico('Saç üst hacmi',(0,.019,1.81),(.292,.258,.217),hair,tor,2)
 for x in (-.1,.1):
  ico('Göz',(x,-.226,1.70),(.032,.019,.036),eye,tor,1)
  rod('Kaş',(x-.026,-.219,1.754),(x+.027,-.218,1.760),.011,.009,hair,tor,5)
 ico('Burnun hacmi',(0,-.265,1.654),(.044,.036,.040),skin,tor,1)
 if role in ('elder','smith','hermit') and not slim:
  beard=mat('Sakal',(.44,.43,.36) if role=='elder' else (.22,.116,.061))
  ico('Sakal',(0,-.168,1.49),(.215,.139,.16 if role=='elder' else .099),beard,tor,2)
 if slim:
  ico('Saç örgü topuzu',(.02,.20,1.78),(.18,.176,.18),hair,tor,2)
 if role=='elder':
  cone('Dokuma bilge şapkası',(0,.01,1.886),.39,.37,.06,hi,tor,10);cone('Şapka tepesi',(0,.01,2.01),.287,.18,.28,c,tor,10)
 elif role=='smith':
  rings('Pas rengi baş bandı',[(1.762,0,.012,.284,.253),(1.835,0,.012,.294,.249)],hi,tor)
  box('Önlük ön levhası',(0,-.237,.986),(.465,.055,.552),boot,tor,.044);box('Önlük alet cebi',(.058,-.282,.776),(.21,.047,.145),hi,tor,.021)
 elif role in ('ranger','hermit'):
  ico('Yol başlığı',(0,.063,1.856),(.321,.29,.27),c,tor,2)
  if role=='ranger':box('Arkaya asılı çanta',(0,.261,.984),(.375,.24,.43),boot,tor,.049)
  else:rod('Baston',(.36,.035,.048),(.36,.035,1.61),.038,.04,boot,tor)
 elif role=='keeper':
  cone('Yassı kask',(0,.028,1.865),.335,.249,.185,mat('Nöbetçi kalayı',(.35,.4,.42),.37),tor,8)
  box('Alın mührü',(0,-.266,1.854),(.08,.045,.10),buck,tor,.009)
 elif role=='groom':
  cone('Seyis kırpılmış başlık',(0,.015,1.866),.36,.32,.055,c,tor,10)
  box('Omuzdaki yuvarlak erzak',(.10,.256,1.141),(.46,.185,.22),hi,tor,.068)
 elif role=='herbalist':
  cone('Hasır kenarlı başlık',(0,.01,1.877),.425,.36,.06,mat('Hasır',(.57,.37,.17)),tor,12)
  cone('Hasır tepe',(0,.01,1.99),.31,.18,.18,hi,tor,10)
  for k in range(4): ico('Kurutulmuş yaprak',(.165+(.055*k),.246,.91+.095*k),(.085,.047,.11),jade,tor,1)
 elif role=='scribe':
  box('Katlı yazman beresi',(0,.038,1.93),(.52,.46,.164),c,tor,.063)
  box('Yazıt kesesi',(-.29,-.11,.75),(.21,.14,.29),boot,tor,.026)
  rod('Rulo yazıt',(-.44,-.037,1.02),(-.44,-.41,1.02),.062,.062,bone,tor,8)
 if name in ('valeGuide','crystalGuide','ironGuide','ambient-scout'):
  box('Bölge işaretli omuz kuşağı',(.198,-.179,1.258),(.19,.106,.146),buck if name in ('valeGuide','ironGuide') else jade,tor,.032)
 if name in ('valeScribe','crystalKeeper','ironSmith'):
  box('Yan kayış çantası',(.243,-.147,.741),(.194,.145,.232),hi,tor,.043)
  ico('Bölge boncuğu',(.247,-.228,.757),(.056,.027,.059),buck if name=='ironSmith' else jade,tor,1)
 arms=[];legs=[]
 for sign in (-1,1):
  x=sign*(wide*.48+.046);pa=j('Kol '+str(sign),(x,0,1.248),tor);arms.append(pa)
  ico('Kıvrımlı kumaş kol',(x+sign*.020,0,1.16),(.126,.137,.182),hi,pa,2)
  rod('Kol',(x+sign*.063,0,1.07),(x+sign*.085,-.018,.826),.076,.084,c if coat else skin,pa)
  ico('El',(x+sign*.087,-.023,.815),(.084,.081,.085),skin,pa,2)
  if role=='smith' and sign==1:
   rod('Çalışma çekici sapı',(x+.086,.055,.80),(x+.086,-.315,.80),.026,.026,shadowish,pa);box('Örs çekici',(x+.086,-.307,.815),(.151,.119,.134),silver,pa,.019)
  if role=='keeper' and sign==-1: box('Siper plaka',(x-.17,-.067,.97),(.10,.31,.382),hi,pa,.044)
  xx=sign*.142;pl=j('Bacak '+str(sign),(xx,0,.69),root);legs.append(pl)
  rod('Pantolon',(xx,.005,.21),(xx,.009,.688),.101,.113,c,pl)
  box('Çizme tabanı',(xx,-.05,.087),(.221,.315,.177),boot,pl,.041)
 return root,{'tor':tor,'arms':arms,'legs':legs},2.35 if role=='elder' else 2.25
shadowish=mat('Koyu meşe',(.29,.16,.074))
def animal(name):
 wolf=name=='diken-kurdu'
 fur=mat('Ana post',(.24,.26,.275) if wolf else (.70,.272,.084));shade=mat('Koyu post',(.115,.13,.15) if wolf else (.47,.145,.056));tip=mat('Göğüs postu',(.64,.67,.62) if wolf else (.91,.77,.57))
 root=j('Dört ayak kökü',(0,0,0));tor=j('Omurga',(0,0,.55),root)
 ico('Gövde silüeti',(0,.083,.57),(.27,.64,.31),fur,tor,2);ico('Göğüs',(0,-.35,.57),(.25,.28,.31),tip,tor,2)
 ico('Yanaklar',(0,-.526,.76),(.26,.27,.245),fur,tor);ico('Burun/muzul',(0,-.756,.698),(.155,.223,.122),tip,tor)
 ico('Burun ucu',(0,-.93,.727),(.087,.044,.055),eye,tor,2)
 for sign in (-1,1):
  ico('Yanak çizgisi',(sign*.149,-.678,.714),(.113,.118,.1),tip,tor)
  ico('Göz',(sign*.164,-.694,.8),(.048,.023,.038),eye,tor,2)
  ico('Göz parlaklığı',(sign*.158,-.714,.815),(.010,.009,.009),bone,tor,1)
  rod('Dik kulak',(sign*.15,-.475,.857),(sign*.255,-.453,1.222 if not wolf else 1.11),.139,.007,fur,tor,5)
  rod('İç kulak',(sign*.181,-.552,.907),(sign*.242,-.502,1.15 if not wolf else 1.052),.061,.004,shade,tor,5)
 joints=[]
 for ix,y in enumerate((-.374,.41)):
  for sign in (-1,1):
   x=sign*.16;leg=j('Ön/arka ayak', (x,y,.574),tor);joints.append(leg)
   rod('Pati kolu',(x,y,.53),(x,y+.052,.12),.105,.075,fur,leg,7)
   ico('Koyu pati',(x,y-.047,.082),(.087,.149,.079),shade,leg,2)
 tail=j('Kuyruk mafsalı',(0,.573,.611),tor)
 rod('Kuyruk kökü',(0,.563,.609),(.1,.99,.71),.108,.198,fur,tail,9)
 ico('Dolgun kuyruk',(.135,1.11,.792),(.188,.395,.20),fur if not wolf else shade,tail,2)
 rod('Kuyruk ucu',(.135,1.22,.84),(.273,1.5,.981),.164,.011,tip,tail,9)
 if wolf:
  for i in range(6):rod('Sırt dikeni',(0,-.21+i*.133,.80),(0,-.18+i*.133,1.04+(i%2)*.05),.10,.007,jade,tor,5)
 else:
  ring=cone('Yeşim boyun bağı',(0,-.384,.633),.221,.218,.062,jade,tor,11)
  ico('Boyun boncuğu',(0,-.49,.406),(.058,.054,.066),buck,tor,2)
 return root,{'tor':tor,'legs':joints,'tail':tail},3.13
def golem(name):
 ash=name=='kul-lordu';world=name=='kadim-kolos'
 stone=mat('Yoğun blok yüzeyi',(.35,.243,.194) if ash else (.25,.265,.332) if world else (.20,.295,.298))
 hi=mat('Aşınmış keskin yüzey',(.48,.344,.223) if ash else (.32,.351,.435) if world else (.31,.424,.415))
 core=mat('Mühür taşı',(.93,.23,.067) if ash else (.53,.53,.94) if world else (.26,.82,.634))
 trim=mat('Yapı kuşağı',(.52,.357,.173) if ash else (.24,.19,.303) if world else (.25,.24,.173),.33)
 root=j('Kolos kök',(0,0,0));tor=j('Göğüs pivotu',(0,0,1),root)
 ww=1.03 if world else .87 if not ash else .71
 rings('Kemer biçimli göğüs',[(.93,0,.05,.54,.34),(1.32,0,.01,ww,.40),(1.72,0,0,ww*.86,.4),(1.85,0,0,.42,.34)],stone,tor,8)
 box('Kilitli göğüs taşı',(0,-.395,1.428),(.571,.12,.417),trim,tor,.070,rotz=.05)
 for px,zz,angle in [(-.147,1.535,.78),(.15,1.327,-.62),(0,1.435,-.785)]:
  unit=box('Kırık mühür çizgisi',(px,-.477,zz),(.23,.065,.068),core,tor,.012);unit.rotation_euler.y=angle
 cone('Ağır boyun halkası',(0,0,1.90),.272,.234,.15,trim,tor,8)
 box('Kesik taş maske',(0,-.044,2.10),(.62,.51,.417),hi,tor,.087)
 for x in (-.141,.141):
  box('Karanlık göz yatağı',(x,-.321,2.154),(.185,.074,.107),dark,tor,.021)
  box('İnce ışık gözü',(x,-.366,2.154),(.092,.029,.034),core,tor,.005)
 if ash or world:
  for q in (-1,1):rod('Kırık taç boynuzu',(q*.249,.02,2.235),(q*(.61 if world else .47),.148,2.61),.142,.016,hi,tor,7)
 else:
  box('Yıpranmış kaş taşı',(0,-.129,2.307),(.55,.36,.101),stone,tor,.029)
 legs=[];arms=[]
 for sign in (-1,1):
  xx=sign*.34;z=j('Taş ayak pivotu',(xx,0,.96),root);legs.append(z)
  box('Bacak blok',(xx,.021,.576),(.374,.472,.70),stone,z,.062)
  box('Alçak zırh kenarı',(xx,-.198,.559),(.275,.087,.23),hi,z,.035)
  box('Taş ayak',(xx,-.151,.153),(.493,.70,.302),hi,z,.074)
  x=sign*(ww+.245);a=j('Omuz döneri',(x,.015,1.648),tor);arms.append(a)
  box('Omuz kemer taşı',(x,.018,1.666),(.579,.635,.37),hi,a,.091,rotz=sign*.14)
  box('Omuz mühür izi',(x,-.317,1.706),(.244,.071,.117),core,a,.012)
  box('Köşeli kol',(x+sign*.115,.051,1.280),(.377,.394,.589),stone,a,.062)
  box('Yontu yumruk',(x+sign*.154,-.096,.954),(.494,.432,.353),hi,a,.067)
 if ash:
  for si in (-1,1):
   for i in range(3):
    rod('Lav diken plakası',(si*(.61+i*.19),.05,1.73),(si*(.70+i*.22),.116,2.05+((i+1)%2)*.125),.147,.006,core if i==1 else hi,tor,5)
  rings('Kızgın alt gövde kuşağı',[(.94,0,.017,.56,.355),(1.002,0,.017,.57,.359)],core,tor,8)
 if world:
  for n in range(9):
   a=math.radians(16+n*18);b=math.radians(16+(n+1)*18)
   u=(math.cos(a)*.735,.205,1.956+math.sin(a)*.735);v=(math.cos(b)*.735,.205,1.956+math.sin(b)*.735)
   rod('Göksel yayın parçaları',u,v,.077,.071,trim if n%3 else core,tor,6)
  for q in (-1,1):
   ico('Kolos omuz kristali',(q*.73,-.43,1.624),(.18,.105,.209),core,tor,1)
 return root,{'tor':tor,'arms':arms,'legs':legs},3.78 if world else 3.54
def setup_anim(role,rig):
 human='arms' in rig; actions={'idle':26,'walk':38,'attack':28,'cast':31,'hit':15,'death':28}
 if role=='npc': actions={'idle':26,'walk':38}
 if role=='pet': actions={'idle':26,'walk':38}
 start=1;clips={}
 def key(n, deg):
  for k in ['root','tor','tail']:
   o=rig.get(k)
   if o:
    o.keyframe_insert('rotation_euler',frame=n);o.keyframe_insert('location',frame=n)
  for k in ['arms','legs']:
   for o in rig.get(k,[]):o.keyframe_insert('rotation_euler',frame=n)
 for a,length in actions.items():
  clips[a]=[start,length]
  for k in range(9):
   t=k/8;ang=t*math.tau
   rt=rig['root'];rt.rotation_euler=(0,0,0);rt.location=(0,0,0)
   tor=rig['tor'];tor.rotation_euler=((.025*sin(ang) if a=='idle' else .045*sin(ang) if a=='walk' else .16*sin(pi*t)), .023*sin(ang),0)
   if a=='walk':rt.location.z=.033*abs(sin(ang*2))
   if a=='hit':tor.rotation_euler.x=-.30*sin(pi*t)
   if a=='death':rt.rotation_euler.x=-(.52 if human else .26)*sin(pi/2*t);rt.rotation_euler.y=(.20 if human else .43)*t;rt.location.z=-.22*t
   if a=='attack' and not human:rt.location.y=-.15*sin(pi*t);rt.location.z=.15*sin(pi*t)
   for l,o in enumerate(rig['legs']):
    p=([1,-1,-1,1][l] if len(rig['legs'])==4 else (-1)**l)
    o.rotation_euler=(.43*sin(ang)*p if a=='walk' else .18*sin(pi*t)*p if a=='attack' else .025*cos(ang+l),0,0)
   for l,o in enumerate(rig.get('arms',[])):
    v=((-.42 if l else .42)*sin(ang) if a=='walk' else -.95*sin(pi*t) if a=='cast' else -1.31*sin(pi*t)*(1 if l else .52) if a=='attack' else .044*cos(ang+l))
    o.rotation_euler=(v,0,.065*sin(ang)*(1 if l else -1))
   if 'tail' in rig:rig['tail'].rotation_euler=(.14*sin(ang),0,.22*sin(ang))
   key(start+round(t*(length-1)),t)
  start+=length+1
 return clips
def run(name,role):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for marker in list(bpy.context.scene.timeline_markers):bpy.context.scene.timeline_markers.remove(marker)
 r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)
 rig['root']=r;clips=setup_anim(role,rig)
 scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=max(a+b-1 for a,b in clips.values());scene.render.fps=24;scene.frame_set(1)
 for k,(a,b) in clips.items():scene.timeline_markers.new(k,frame=a)
 bpy.ops.object.select_all(action='SELECT')
 bpy.ops.export_scene.gltf(filepath=str(P/(name+'.glb')),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE')
 bpy.ops.wm.save_as_mainfile(filepath=str(P/(name+'.blend')))
 scene.render.engine='BLENDER_WORKBENCH';sh=scene.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_shadows=True
 scene.render.film_transparent=True;dim=144 if role=='boss' else 114;scene.render.resolution_x=scene.render.resolution_y=dim;scene.render.resolution_percentage=100
 bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam;cam.data.ortho_scale=orth
 only_idle=role=='npc' and not name.startswith('ambient')
 bake={'idle':2 if role=='npc' else 4,**({} if only_idle else {'walk':4}),**({'attack':4,'cast':4,'hit':2,'death':4} if role=='boss' else {'attack':4,'hit':2,'death':4} if role=='wolf' else {})}
 loc=P/name;loc.mkdir(exist_ok=True)
 meta={'role':role,'size':dim,'dirs':8,'actions':bake,'anchor':[],'deathAnchor':[],'deathZoom':1.38}
 for d in range(8):
  angle=-d*math.tau/8;target=Vector((0,0,.56 if role in ('pet','wolf') else 1.22 if role=='boss' else .98))
  cam.location=(sin(angle)*6,-cos(angle)*6,4.12);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
  cam.data.ortho_scale=orth;z=world_to_camera_view(scene,cam,Vector((0,0,0)));meta['anchor'].append([z.x,1-z.y])
  for act,cnt in bake.items():
   if act not in clips:continue
   start,t=clips[act]
   cam.data.ortho_scale=orth*(meta['deathZoom'] if act=='death' else 1)
   if act=='death':
    v=world_to_camera_view(scene,cam,Vector((0,0,0)));meta['deathAnchor'].append([v.x,1-v.y])
   for k in range(cnt):
    scene.frame_set(start+round((k/(cnt-1) if act in ('death','hit','attack','cast') else k/cnt)*(t-1)))
    scene.render.filepath=str(loc/f'{act}-{d}-{k}.png');bpy.ops.render.render(write_still=True)
 (loc/'meta.json').write_text(json.dumps(meta))
names=[(n,'npc') for n in cast]+[('ruh-tilkisi','pet'),('diken-kurdu','wolf'),('muhur-kolosu','boss'),('kul-lordu','boss'),('kadim-kolos','boss')]
target=set(sys.argv[sys.argv.index('--')+2:])
for n,r in names:
 if not target or n in target:run(n,r)
