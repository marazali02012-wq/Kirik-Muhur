from pathlib import Path
base=Path(__file__).with_name('base_builder.py').read_text()
exec(base.split("names=[(n,'npc')",1)[0])
import math,random
ivory=mat('Eskimiş kemik',(.82,.72,.47));moss=mat('Koyu yosun',(.25,.34,.141));tealglow=mat('Mühür madeninin iç ışığı',(.22,.89,.69))
def slab(n,at,dims,m,par,seed=1,r=0):
 """Eight-sided irregular cut stone; true bevel faces rendered as distinct rock facets."""
 rng=random.Random(seed);x,y,z=at;w,d,h=dims
 shape=[(-.32,-.5),(.32,-.5),(.5,-.29),(.5,.29),(.32,.5),(-.32,.5),(-.5,.29),(-.5,-.29)]
 vv=[]
 for k,(zz,vu) in enumerate(((-.5,.74),(-.35,1),(.30,1),(.50,.80))):
  for i,(u,v) in enumerate(shape):
   uu=u*vu*w+rng.uniform(-.033,.033);bb=v*vu*d+rng.uniform(-.026,.026)
   vv.append((x+uu*math.cos(r)-bb*math.sin(r),y+uu*math.sin(r)+bb*math.cos(r),z+zz*h+rng.uniform(-.027,.027)))
 fs=[tuple(reversed(range(8))),tuple(range(24,32))]
 for k in range(3):
  for i in range(8):
   a=k*8+i;b=k*8+(i+1)%8;c=b+8;d=a+8
   fs.extend([(a,b,d),(b,c,d)])
 me=bpy.data.meshes.new(n);me.from_pydata(vv,[],fs);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);o.data.materials.append(m);return attach(o,par)
def plaque(n,center,plan,thick,m,par):
 x,y,z=center;v=[(x+a,y+side,z+b) for side in (0,thick) for a,b in plan];l=len(plan)
 f=[tuple(reversed(range(l))),tuple(range(l,l*2))]+[(i,(i+1)%l,(i+1)%l+l,i+l) for i in range(l)]
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);o.data.materials.append(m);return attach(o,par)
def golem(name):
 slate=mat('Katmanlı bazalt',(.19,.265,.27));rock=mat('Slate açık kırık',(.31,.40,.405));raw=mat('Kesik taş',(.26,.335,.342));black=mat('Mühür boşluğu',(.052,.099,.103))
 copper=mat('Oksitli bronz',(.46,.335,.18),.30);jasper=mat('Mühür yeşimi',(.12,.64,.47),.14)
 r=j('Kolos kök mafsalı',(0,0,0));body=j('Ağır gövde mafsalı',(0,.05,1.03),r);neck=j('Maske mafsalı',(0,-.255,1.93),body);core=j('Kırık çekirdek mafsalı',(0,-.535,1.456),body)
 rings('Kambur ana kaya gövdesi',[(.93,0,.12,.46,.33),(1.05,0,.18,.61,.43),(1.41,0,.145,.85,.535),(1.76,0,.095,.88,.53),(2.065,-.035,.15,.58,.34),(2.17,-.02,.16,.34,.25)],slate,body,12)
 slab('Bel bağlantı kayaçları',(0,.05,1.04),(.93,.69,.31),raw,body,23,.08)
 plaque('Derin göğüs yuvası',(0,-.438,1.485),[(-.47,-.07),(-.37,-.30),(.03,-.39),(.37,-.23),(.47,.13),(.26,.31),(-.26,.31)],.12,black,body)
 for n,(x,z,wx,h) in enumerate([(-.44,1.73,.25,.38),(.41,1.67,.25,.34),(-.405,1.335,.245,.38),(.385,1.32,.29,.34),(-.22,1.135,.30,.17),(.16,1.11,.22,.17)]):
  slab('Çekirdeği taşıyan döküm kaburga',(x,-.475,z),(wx,.207,h),copper if n in (0,1,4) else rock,body,80+n,.115*x)
 for n,(x,y,z,w) in enumerate([(-.15,-.537,1.586,.151),(.094,-.557,1.622,.167),(-.16,-.542,1.373,.145),(.118,-.56,1.367,.159),(.007,-.583,1.478,.084)]):
  q=ico('Birbirinden ayrılmış mühür kristali',(x,y,z),(w,.103,w*1.13),jasper if n!=4 else tealglow,core,1);q.rotation_euler=(.18*n,.13*n,.38*n)
 slab('Kama biçimli alın',(0,-.308,2.018),(.61,.56,.42),raw,neck,91,.012)
 plaque('Alın koruyucu',(0,-.593,2.009),[(-.285,.119),(-.18,.198),(.08,.195),(.295,.095),(.241,-.063),(.16,-.103),(0,-.155),(-.15,-.097),(-.23,-.058)],.136,stone:=rock,neck)
 for si in (-1,1):
  x=si*.124
  plaque('Yarık göz yatağı',(x,-.649,2.002),[(-.082,-.027),(.072,-.023),(.088,.028),(-.078,.048)],.067,black,neck)
  plaque('İç yeşim göz',(x,-.660,2.006),[(-.052,-.008),(.051,-.012),(.059,.016),(-.051,.026)],.031,tealglow,neck)
  slab('Alt maske mahmuzu',(si*.191,-.482,1.83),(.19,.25,.215),slate,neck,337+si,.17*si)
 # Broken temple arch incorporated into its back, not a carried borrowed weapon.
 for n,(x,z,w,h) in enumerate([(-.50,2.05,.42,.65),(-.63,2.41,.36,.28),(-.385,2.61,.36,.22),(-.12,2.71,.235,.22),(.48,2.37,.34,.37),(.29,2.56,.29,.23)]):
  slab('Ense üzeri kırık kemer bloğu',(x,.25,z),(w,.37,h),t:=copper if n in (1,4) else raw,body,110+n,.27*x)
 for n in range(4):
  slab('Sırt omurgası plakası',(0,.579,1.18+n*.218),(.405,.15,.203),rock if n%2 else raw,body,320+n,.028*n)
 arms=[];legs=[]
 for sign in (-1,1):
  xx=sign*.32;lp=j('Taş diz-kalça mafsalı',(xx,.09,1.00),r);legs.append(lp)
  slab('Kalın kaya uyluk',(xx,.083,.751),(.403,.464,.483),slate,lp,202+sign,.087*sign)
  slab('Köşeli diz kalkanı',(xx,-.165,.546),(.445,.26,.329),rock,lp,209+sign,.13*sign)
  slab('Katmanlı incik',(xx,.054,.329),(.416,.479,.538),raw,lp,211+sign,-.12*sign)
  slab('Ağır ayak',(xx,-.168,.147),(.549,.691,.294),rock,lp,212+sign,.05*sign)
  x=sign*.857;a=j('Omuz dönüş mafsalı',(x,.023,1.716),body);arms.append(a)
  slab('Asimetrik omuz silüeti',(x+sign*.058,.012,1.787),(.614,.717,.53 if sign<0 else .39),rock,a,220+sign,.10*sign)
  slab('Yontulmuş omuz bandı',(x+sign*.133,-.342,1.826),(.488,.167,.226),copper,a,223+sign,.21*sign)
  for n in range(3):slab('Omuz kırık basamağı',(x+sign*(.037+n*.10),.03+n*.02,1.954+n*.083 if sign<0 else 1.93-n*.065),(.264,.421,.199),raw if n%2 else slate,a,350+n+sign,.17*n)
  joint=mat('Kaya arası maden',(.14,.226,.213),.18)
  ico('Omuz zincir eklemi',(x+sign*.16,.04,1.457),(.219,.205,.252),joint,a,2)
  slab('İri ön kol',(x+sign*.207,-.02,1.261),(.594,.535,.518),slate,a,251+sign,.13*sign)
  slab('Kırık dış levha',(x+sign*.387,-.159,1.311),(.353,.313,.373),hi:=rock,a,253+sign,.17*sign)
  slab('Bakır kuşak',(x+sign*.182,-.178,1.213),(.55,.328,.131),copper,a,260+sign,.095*sign)
  for n in range(3):
   slab('Birleşik taş parmak',(x+sign*(.02+n*.178),-.198,.966-(n==1)*.055),(.184,.379,.292),raw if n%2 else slate,a,269+n+sign,.14*sign)
  for n in range(3):
   patch=rod('Rün çatlağı',(x+sign*(.07+n*.102),-.299,1.438-n*.04),(x+sign*(.116+n*.102),-.323,1.366-n*.031),.012,.01,jasper,a,5)
  if sign<0:
   for ix in range(4):ico('Omuz yosun cepleri',(x-sign*.049+ix*.077,.132+ix*.071,2.009+ix*.027),(.115,.060,.052),moss,a,1)
 return r,{'tor':body,'head':neck,'core':core,'arms':arms,'legs':legs},3.94
def fur_loft(n,points,m,accent=None,par=None,ventral=False,tip_at=999,v=12):
 """Connected rings along the anatomical axis, with defined patch edges."""
 verts=[]
 for i,(x,y,z,rx,rz) in enumerate(points):
  prev=Vector(points[max(i-1,0)][:3]);after=Vector(points[min(i+1,len(points)-1)][:3]);u=(after-prev).normalized()
  right=Vector((1,0,0));up=u.cross(right).normalized()
  verts.extend([tuple(Vector((x,y,z))+right*rx*math.cos(a*math.tau/v)+up*rz*math.sin(a*math.tau/v)) for a in range(v)])
 fs=[tuple(reversed(range(v))),tuple(range(len(verts)-v,len(verts)))]; inds=[0,1 if tip_at<len(points) else 0]
 for i in range(len(points)-1):
  for a in range(v):
   b=i*v+a;c=i*v+(a+1)%v
   fs.append((b,c,c+v,b+v));inds.append(1 if i>=tip_at or ventral and math.sin((a+.5)*math.tau/v)<-.48 else 0)
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],fs);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 if accent:o.data.materials.append(accent)
 for f,idx in zip(me.polygons,inds):
  f.material_index=idx if accent else 0
  f.use_smooth=len(f.vertices)==4
 return attach(o,par)
def animal(name):
 fur=mat('Kızıl kehribar post',(.71,.275,.067));ridge=mat('Kestane uçlar',(.458,.118,.040));cream=mat('Boyun ve kuyruk kremi',(.88,.722,.48));sock=mat('Koyu pati',(.203,.105,.069));pink=mat('Kulak içi',(.565,.241,.165));rim=mat('Tarçın kaş',(.32,.113,.039));leather=mat('Lacivert yol kumaşı',(.045,.27,.265));gold=mat('Pirinç rozet',(.73,.49,.198),.33)
 root=j('Tilki kök mafsalı',(0,0,0));tor=j('Tilki omurgası',(0,0,.59),root);hd=j('Baş dönüş mafsalı',(0,-.444,.662),tor)
 fur_loft('Esnek gövde',[(0,.69,.58,.04,.075),(0,.572,.563,.203,.211),(0,.346,.553,.255,.259),(0,.086,.599,.238,.263),(0,-.166,.635,.275,.278),(0,-.383,.64,.234,.238),(0,-.50,.668,.132,.147)],fur,cream,tor,ventral=True,v=14)
 fur_loft('Boyun-boyunluk postu',[(0,-.258,.538,.179,.193),(0,-.391,.647,.23,.258),(0,-.515,.754,.219,.21),(0,-.571,.827,.159,.13)],fur,cream,tor,ventral=True,v=12)
 fur_loft('Kama burun ve yüz',[(0,-.427,.86,.153,.18),(0,-.565,.86,.238,.215),(0,-.707,.804,.231,.17),(0,-.824,.747,.151,.117),(0,-.955,.739,.094,.068),(0,-1.029,.739,.063,.048)],fur,cream,hd,ventral=True,v=14)
 ico('Islak küçük burun',(0,-1.037,.75),(.068,.043,.043),eye,hd,2)
 for si in (-1,1):
  # pointed ears with visible depth and their own internal patch
  x=si*.16
  e=j('Kulak mafsalı '+str(si),(x,-.511,.973),hd)
  tri=[(-.125,.02),(-.083,.168),(.082,.432),(.137,.233),(.118,.005)] if si==1 else [(.125,.02),(.083,.168),(-.082,.432),(-.137,.233),(-.118,.005)]
  front=[(x+u,-.574+v*.183,.975+v) for u,v in tri]
  back=[(x+u,-.467-v*.073,.975+v) for u,v in tri]
  l=len(tri);faces=[tuple(reversed(range(l))),tuple(range(l,l*2))]+[(i,(i+1)%l,(i+1)%l+l,i+l) for i in range(l)]
  me=bpy.data.meshes.new('İncelen dış kulak');me.from_pydata(front+back,[],faces);me.update();q=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(q);q.data.materials.append(fur);attach(q,e)
  inside=[(a*.72,b*.76+.042) for a,b in tri]
  ip=plaque('Kulak içi fitil',(x,-.583,1.005),inside,.019,pink,e)
  for v in ip.data.vertices:v.co.y+=(v.co.z-.975)*.181
  # Slight outward cant; clear dark iris and light corner in thumbnail.
  ob=ico('Koyu göz konturu',(si*.175,-.751,.852),(.079,.059,.048),rim,hd,2);ob.rotation_euler.z=si*.25
  ico('Göz parlak iris',(si*.183,-.771,.849),(.053,.041,.036),eye,hd,2)
  ico('Ufak göz yansıması',(si*.173,-.804,.866),(.017,.010,.013),bone,hd,2)
  rod('Belirgin kaş postu',(si*.124,-.774,.921),(si*.219,-.720,.930),.024,.018,ridge,hd,6)
  for n in range(2):
   rod('Ayrık krem yanak tutamı',(si*(.158+n*.029),-.683+n*.035,.746-n*.053),(si*(.312+n*.024),-.598+n*.04,.716-n*.053),.059,.009,cream,hd,7)
  rod('Krem göğüs tüyü',(si*.116,-.454,.627),(si*.121,-.548,.358),.092,.012,cream,tor,7)
 tail=j('Kuyruk mafsalı',(0,.565,.60),tor)
 fur_loft('S kıvrımlı tek parça dolgun kuyruk',[(0,.546,.598,.097,.112),(.027,.728,.568,.111,.123),(.069,.909,.641,.172,.159),(.125,1.113,.807,.205,.199),(.181,1.256,1.010,.212,.195),(.241,1.295,1.208,.182,.181),(.306,1.220,1.362,.121,.139),(.401,1.131,1.422,.055,.037),(.441,1.063,1.419,.003,.008)],fur,cream,tail,tip_at=4,v=14)
 # Narrow collar and an original jade charm visually readable near the chest.
 ring=cone('Örgülü boyun atkısı',(0,-.477,.698),.234,.225,.077,leather,tor,12);ring.rotation_euler.x=.51
 rod('Katlanan atkı ucu',(.167,-.511,.695),(.248,-.441,.469),.073,.017,leather,tor,7)
 plaque('Pirinç kolye plakası',(0,-.612,.568),[(0,.085),(-.073,.011),(0,-.078),(.073,.011)],.046,gold,tor)
 ico('Kolye yeşim parçası',(0,-.623,.574),(.041,.017,.049),jade,tor,1)
 legs=[];knees=[]
 for n,y in enumerate((-.364,.435)):
  for si in (-1,1):
   x=si*.151;f=n==0;top=j('Bacak üstü',(x,y,.583),tor);legs.append(top)
   high=(x,y-.023 if f else y+.115,.294 if f else .326)
   joint=j('Doğal dirsek-diz mafsalı',high,top);knees.append(joint)
   ico('Omuz-kalça hacmi',(x,y,.482),(.114,.166,.183) if f else (.145,.201,.193),fur,top,2)
   rod('Uzun çizme postu',high,(x,y+.011 if f else y+.037,.112),.076,.064,sock,joint,9)
   ico('Ayrık pati parmakları',(x,y-.048 if f else y-.005,.074),(.089,.137,.078),sock,joint,2)
 return root,{'tor':tor,'head':hd,'legs':legs,'knees':knees,'tail':tail},3.15
def setup_anim(role,rig):
 human='arms' in rig; actions={'idle':25,'walk':33}
 if role=='boss':actions.update(attack=27,cast=32,hit=14,death=26)
 starts={};offset=1
 pos={k:v.location.copy() for k,v in rig.items() if hasattr(v,'location')}
 def apply(n):
  for key in ('root','tor','head','tail','core'):
   if key in rig:
    rig[key].keyframe_insert('rotation_euler',frame=n);rig[key].keyframe_insert('location',frame=n)
  for key in ('arms','legs','knees'):
   for a in rig.get(key,[]):a.keyframe_insert('rotation_euler',frame=n)
 for act,ln in actions.items():
  starts[act]=(offset,ln)
  for f in range(13):
   t=f/12;s=t*math.tau
   for k,v in rig.items():
    if hasattr(v,'rotation_euler'):v.rotation_euler=(0,0,0);v.location=pos[k]
   r=rig['root'];body=rig['tor'];head=rig['head']
   body.rotation_euler.x=.034*sin(s);head.rotation_euler.x=.029*cos(s)
   head.rotation_euler.z=.012*sin(s)
   if act=='walk':r.location.z=.033*abs(sin(2*s));body.rotation_euler.y=.046*sin(s);head.rotation_euler.x+=.047*sin(2*s)
   if act=='hit':body.rotation_euler.x=-.26*sin(pi*t);head.rotation_euler.y=.17*sin(pi*t)
   if act=='attack':body.rotation_euler.x=-.17*sin(pi*t)+.20*sin(2*pi*t);head.rotation_euler.x=-.15*sin(pi*t)
   if act=='cast':body.rotation_euler.x=-.14*sin(pi*t);head.rotation_euler.x=.15*sin(pi*t)
   if act=='death':r.location.z=-.268*t;r.rotation_euler.x=-.48*sin(pi*t/2);r.rotation_euler.y=.18*t
   if 'core' in rig:
    rig['core'].rotation_euler.y=.048*sin(s);rig['core'].location.y-=.061*sin(pi*t) if act=='cast' else .019*sin(s)
   if 'tail' in rig:rig['tail'].rotation_euler=(.11*sin(s),.075*cos(s),.24*sin(s))
   for k,o in enumerate(rig['legs']):
    ph=(1,-1,-1,1)[k] if not human else (-1)**k
    o.rotation_euler.x=.47*ph*sin(s) if act=='walk' else -.112*sin(pi*t) if act=='death' else .026*cos(s+k)
   for k,o in enumerate(rig.get('knees',[])):
    ph=(1,-1,-1,1)[k]
    o.rotation_euler.x=.36*max(0,-ph*sin(s)) if act=='walk' else .012
   for k,o in enumerate(rig.get('arms',[])):
    a=.22*(-1)**k*sin(s) if act=='walk' else -.95*sin(pi*t)*(1 if k==0 else .54) if act=='attack' else -.82*sin(pi*t) if act=='cast' else -.21*t if act=='death' else .038*sin(s+k)
    o.rotation_euler=(a,0,.039*sin(s+k))
   apply(offset+round(t*(ln-1)))
  offset+=ln+1
 return starts
def ancient(name):
 deep=mat('Derin kayrak',(.14,.20,.26))
 slate=mat('Göksel mineral zırh',(.25,.37,.44))
 shell=mat('Soluk masmavi kireç taşı',(.37,.54,.59))
 mail=mat('Kömür mavisi kaya aralığı',(.065,.115,.16))
 gilt=mat('Soluk altın mineral damarı',(.57,.441,.204),.38)
 glint=mat('Safir yıldız damarı',(.08,.58,.83),.26)
 ice=mat('En parlak gök taşı',(.39,.91,.88),.28)
 r=j('Dört ayaklı kolos kökü',(0,0,0))
 tor=j('Sfenks omurga pivotu',(0,.10,1.29),r)
 hd=j('Hükmün baş pivotu',(0,-.58,1.79),tor)
 core=j('Dikili göktaşı mafsalı',(0,.44,1.54),tor)
 fur_loft('Sfenks ana kütlesi',[(0,1.08,1.08,.34,.34),(0,.82,1.16,.61,.48),(0,.44,1.28,.67,.45),(0,-.03,1.35,.695,.485),(0,-.40,1.46,.68,.57),(0,-.69,1.54,.46,.44)],deep,shell,tor,ventral=True,v=16)
 fur_loft('Meyilli boyun',[(0,-.33,1.39,.52,.43),(0,-.54,1.61,.53,.55),(0,-.69,1.86,.46,.51),(0,-.87,2.03,.35,.40),(0,-1.02,2.04,.28,.265)],slate,shell,tor,ventral=True,v=14)
 fur_loft('Kedigiller kaya maskesi',[(0,-.68,2.04,.27,.28),(0,-.85,2.097,.43,.394),(0,-1.13,2.051,.41,.35),(0,-1.34,1.972,.34,.257),(0,-1.52,1.958,.19,.149)],slate,mail,hd,ventral=True,v=16)
 for s in (-1,1):
  plaque('Safir göz oyuğu',(s*.213,-1.463,2.120),[(-.12,.025),(.106,.065),(.12,-.012),(-.103,-.051)],.075,mail,hd)
  plaque('Kısa buz göz izi',(s*.214,-1.481,2.123),[(-.083,.011),(.078,.045),(.086,.011),(-.060,-.024)],.02,ice,hd)
  slab('Alın çıkıntısı',(s*.198,-1.176,2.266),(.350,.484,.134),gilt,hd,40+s,s*.24)
  rod('Dik üçgen kulak',(s*.29,-.91,2.24),(s*.44,-.72,2.644),.146,.008,shell,hd,7)
  fur_loft('Sfenks yanağı',[(s*.296,-.89,2.04,.187,.25),(s*.38,-1.005,1.968,.198,.216),(s*.333,-1.234,1.881,.138,.13)],screen:=slate,gilt,hd,v=10)
  for k in range(3):
   rod('Çene saçak taşı',(s*(.131+k*.097),-1.401,1.943-k*.014),(s*(.187+k*.101),-1.425,1.763-k*.009),.046,.012,shell,hd,6)
  for k,(x,y,z) in enumerate([( .55,-.43,1.89),(.63,-.12,1.81),(.62,.21,1.73),(.57,.52,1.64),(.54,.78,1.55)]):
   slab('Katlı eğik omuz kalkanı',(s*x,y,z),(.37,.43,.265),shell if k==0 else slate,tor,73+k+s,s*(.29-k*.046))
   rod('Kalkan yaldız kenarı',(s*(x+.13),y-.13,z+.038),(s*(x+.179),y+.158,z-.055),.025,.018,gilt,tor,6)
  for k in range(4):
   y=-.36+k*.333;z=1.36-k*.046
   slab('Yan kaburga yüzeyi',(s*.625,y,z),(.263,.295,.29),slate if k%2 else shell,tor,160+k+s,s*.24)
   rod('Yan zırh yıldız damarı',(s*.749,y-.071,z-.055),(s*.753,y+.035,z+.041),.019,.014,glint,tor,5)
 for k,(y,h) in enumerate([(-.04,.35),(.34,.69),(.72,.48),(.97,.27)]):
  z=1.78 if k<3 else 1.60
  slab('Göksel dikilitaş yuvası',(0,y,z),(.47,.30,.14),gilt,tor,85+k)
  for s in (-1,0,1):
   x=s*.14; dh=h*(.7 if s else 1)
   rod('İşlenmiş göktaşı kristali',(x,y,z+.02),(x+s*.08,y+.056,z+dh),.129 if not s else .079,.014,glint if s else ice,core,7)
 tail=j('Kayanın denge kuyruğu',(0,.90,1.09),tor)
 fur_loft('Segmanlı taş kuyruk',[(0,.91,1.10,.17,.139),(.026,1.14,1.01,.16,.12),(.069,1.39,.913,.128,.11),(.119,1.62,.915,.08,.089),(.21,1.75,1.007,.023,.05)],deep,gilt,tail,tip_at=3,v=9)
 for k in range(3):
  y=1.06+k*.196;x=.024+k*.038;z=1.04-k*.051
  slab('Kuyruk halkası',(x,y,z),(.24-k*.035,.108,.22-k*.033),slate,tail,291+k)
 legs=[];knees=[]
 for kind in (0,1):
  for s in (-1,1):
   x=s*(.50 if kind else .53);y=.66 if kind else -.48;u=j('Yük taşıyan omuz mafsalı',(x,y,1.318),tor);legs.append(u)
   ico('Küreli taş eklem',(x,y,1.221),(.259,.254,.347),mail,u,2)
   slab('Uyluk ve dirsek örtüsü',(x+s*.037,y,1.02),(.41,.43,.405),slate,u,320+kind+s,.085*s)
   yy=y+(.12 if kind else -.031)
   l=j('Ön ayak dirseği',(x,yy,.807),u);knees.append(l)
   slab('Yük taşıyan incik',(x,yy,.52),(.352,.417,.54),deep,l,340+kind+s,.035)
   plaque('İncik mavi zırhı',(x,yy-.235,.55),[(-.16,.17),(0,.226),(.16,.17),(.14,-.12),(0,-.181),(-.14,-.12)],.09,shell,l)
   for toe in (-1,0,1):
    xx=x+toe*.098;zz=.15+(.016 if toe else 0)
    slab('Geniş sfenks tırnağı',(xx,yy-.148,zz),(.126,.43,.241),gilt if not toe else slate,l,360+toe+kind+s,.11*toe)
 # Star-shaped forehead set in a distinct external crown bracket.
 plaque('Alın ok başı tacı',(0,-1.243,2.354),[(0,.172),(-.14,.03),(-.077,-.104),(.077,-.104),(.14,.031)],.121,gilt,hd)
 ico('Taç safir yuvası',(0,-1.294,2.358),(.078,.047,.098),ice,hd,1)
 return r,{'tor':tor,'head':hd,'core':core,'legs':legs,'knees':knees,'tail':tail},4.78
golem=ancient
run('kadim-kolos','boss')
