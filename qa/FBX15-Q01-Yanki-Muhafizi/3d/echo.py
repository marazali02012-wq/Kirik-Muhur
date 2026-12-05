from pathlib import Path
src=Path(__file__).with_name('ancient.py').read_text()
exec(src[:src.index('def ancient(')])
def tube_arc(n,center,rx,rz,start,end,rad,material,parent,parts=16,sides=6):
    x,y,z=center
    verts=[];idx=[]
    for i in range(parts+1):
        a=start+(end-start)*i/parts
        q=Vector((x+rx*cos(a),y,z+rz*sin(a)))
        normal=Vector((rz*cos(a),0,rx*sin(a))).normalized()
        verts += [tuple(q+normal*(rad*cos(k*math.tau/sides))+Vector((0,rad*sin(k*math.tau/sides),0))) for k in range(sides)]
    for i in range(parts):
        for k in range(sides):
            a=i*sides+k;b=i*sides+(k+1)%sides;idx.append((a,b,b+sides,a+sides))
    idx.extend([tuple(reversed(range(sides))),tuple(range(parts*sides,(parts+1)*sides))])
    me=bpy.data.meshes.new(n);me.from_pydata(verts,[],idx);me.update()
    o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);o.data.materials.append(material)
    for f in me.polygons:f.use_smooth=len(f.vertices)==4
    return attach(o,parent)
def fabric(n,sections,m,trim,par,sg):
    verts=[]
    for x,y,z,w,c in sections:
        verts.extend([(sg*(x-w),y,z),(sg*x,y-c,z+.02),(sg*(x+w),y+.005,z)])
    faces=[]
    for i in range(len(sections)-1):
        for k in range(2):faces.append((i*3+k,i*3+k+1,(i+1)*3+k+1,(i+1)*3+k))
    if sg<0:faces=[f[::-1] for f in faces]
    me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o)
    o.data.materials.append(m);o.data.materials.append(trim)
    for f in me.polygons:f.use_smooth=True
    mod=o.modifiers.new('Dokuma hacmi','SOLIDIFY');mod.thickness=.027;mod.material_offset_rim=1
    return attach(o,par)
def create(name):
    ink=mat('Gece moru dokuma',(.32,.205,.60))
    iris=mat('Canlı mavi-mor astar',(.43,.32,.75))
    stone=mat('Yontulmuş koyu pembe arduvaz',(.40,.31,.46))
    pale=mat('Ay taşı maske',(.86,.81,.71))
    gold=mat('Eskitilmiş şampanya pirinç',(.83,.61,.29),.35)
    mint=mat('Yankı çanı ışığı',(.27,.85,.84))
    snow=mat('Yankı paneli ışığı',(.73,1,.94))
    deep=mat('Oyuk-indigo',(.11,.07,.19))
    for m,p in [(mint,.46),(snow,.67)]:
        b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=m.diffuse_color;b.inputs['Emission Strength'].default_value=p
    root=j('Yankı süzülme mafsalı',(0,0,0))
    core=j('Zırh ve perde dönüşü',(0,.002,1.05),root)
    face=j('Maske hareket mafsalı',(0,-.13,1.68),core)
    rings('Omuzdan daralan rün pelerini',[(.67,0,.20,.137,.116),(.84,0,.12,.235,.145),(1.061,0,.032,.267,.198),(1.28,0,.044,.37,.231),(1.46,0,.045,.388,.229),(1.57,0,.035,.261,.18)],ink,core,12)
    rings('Pirinç oymalı gövde kenarı',[(1.42,0,.04,.398,.234),(1.485,0,.03,.397,.229),(1.51,0,.025,.322,.182)],gold,core,14)
    plaque('Dik elmas göğüs yuvası',(0,-.225,1.234),[(0,.23),(-.207,.105),(-.174,-.099),(0,-.25),(.174,-.10),(.207,.106)],.14,stone,core)
    plaque('Oyuk rün bölmesi',(0,-.266,1.24),[(0,.184),(-.133,.025),(0,-.183),(.138,.026)],.057,deep,core)
    gem=ico('Yüksek parlaklık yankı taşı',(0,-.29,1.243),(.076,.06,.126),mint,core,1);gem.rotation_euler.y=.5
    # A distinctly faceted closed mask. Fan-shaped crown is physical, not a painted overlay.
    slab('Mor baş kabuğu',(0,-.10,1.72),(.42,.36,.44),stone,face,28)
    outline=[(0,-.238),(-.16,-.126),(-.235,.03),(-.188,.181),(0,.257),(.182,.176),(.236,.028),(.155,-.126)]
    plaque('Ay taşı yüz perdesi',(0,-.351,1.743),outline,.13,pale,face)
    for sg in (-1,1):
        slit=[(-.078,.011),(-.059,.053),(.087,.012),(.068,-.031)] if sg<0 else [(-.088,.01),(.056,.052),(.079,.012),(-.067,-.03)]
        plaque('Oyulmuş göz yatağı',(sg*.107,-.378,1.765),slit,.041,deep,face)
        rod('Camgöbeği göz ışığı',(sg*.066,-.397,1.774),(sg*.147,-.396,1.786),.016,.011,snow,face,6)
        rod('Maskeden çıkan bronz çatal',(sg*.17,-.206,1.89),(sg*.283,-.157,2.133),.042,.022,gold,face,8)
        rod('Çatalın buz ucu',(sg*.283,-.157,2.133),(sg*.224,-.109,2.273),.027,.006,mint,face,7)
    for i in range(3):
        plaque('Oyuk çene sırası',(0,-.376,1.607-i*.026),[(-.049,-.009),(.049,-.009),(.037,.008),(-.037,.008)],.021,deep,face)
    ring=j('Asılı rezonans çanı',(.57,-.035,1.30),core)
    tube_arc('Bronz rezonans çanı dış yayı',(.62,-.147,1.28),.284,.284,math.radians(15),math.radians(329),.048,gold,ring,19)
    tube_arc('Çatallı iç halka',(.62,-.172,1.28),.185,.184,math.radians(25),math.radians(263),.026,mint,ring,13)
    stonePulse=ico('Asılı iç çan topuzu',(.62,-.184,1.284),(.092,.078,.112),snow,ring,1)
    for a in (55,158,243):
        c=math.radians(a)
        tip=ico('Halkaya perçinlenmiş katı maden',(.62+cos(c)*.285,-.141,1.28+sin(c)*.282),(.057,.071,.053),pale,ring,1)
    left=j('Ters omuz ve mühür pençesi',(-.34,.027,1.402),core)
    slab('Geniş çanlı sol omuz',(-.365,-.002,1.434),(.299,.324,.297),iris,left,40,-.17)
    rod('Sarkan yarı açık kol',(-.396,.02,1.376),(-.53,-.076,1.113),.112,.082,ink,left,10)
    slab('Pirinç bilek halkası',(-.528,-.085,1.121),(.184,.224,.130),gold,left,58)
    for i in range(3):
        xx=-.59+i*.06
        rod('Dar rün pençesi',(xx,-.119,1.071),(xx-.023,-.147, .929+abs(i-1)*.038),.025,.014,pale,left,6)
    tails=[]
    for sg in (-1,1):
        q=j('Uçuş kumaşı '+str(sg),(sg*.17,.087,.99),core);tails.append(q)
        fabric('İkiye ayrılan perdeli etek',[(.195,-.065,1.12,.135,.083),(.22,-.088,.90,.167,.10),(.255,-.051,.661,.164,.107),(.255,.058,.477,.145,.086),(.307,.196,.306 if sg<0 else .383,.120,.071),(.38,.379,.257 if sg<0 else .342,.012,.042)],iris if sg<0 else ink,gold,q,sg)
        fabric('Arkadaki iç rün perdesi',[(.087,.146,1.035,.105,.06),(.10,.272,.788,.15,.065),(.16,.334,.555,.113,.078),(.23,.431,.334,.009,.046)],ink,iris,q,sg)
        for i in range(3):
            rod('Dokuma ışıklı dikiş',(sg*(.15+.017*i),-.149,.82-i*.112),(sg*(.26+.037*i),-.116+i*.024,.786-i*.102),.019,.008,mint,q,5)
    return root,{'core':core,'face':face,'left':left,'ring':ring,'tails':tails,'pulse':stonePulse},3.38
def setup_anim(role,rig):
    lens={'idle':29,'walk':29,'attack':25,'hit':15,'death':27}
    root=rig['root'];core=rig['core'];face=rig['face'];ring=rig['ring'];left=rig['left'];pulse=rig['pulse']
    clips={};start=1
    for act,length in lens.items():
        clips[act]=(start,length)
        for i in range(9):
            t=i/8;turn=math.sin(2*math.pi*t);spring=math.sin(math.pi*t); death=t if act=='death' else 0; atk=spring if act=='attack' else 0;hit=spring if act=='hit' else 0;walk=turn if act=='walk' else 0
            f=start+round((length-1)*t)
            root.location=(.04*walk,-.225*atk,.078*turn-.46*death);root.rotation_euler=(-.23*atk+.31*hit,.78*death+.115*walk, .13*hit)
            core.rotation_euler=(.036*turn-.13*atk, .052*turn+.04*walk,.08*walk)
            face.rotation_euler=(.09*hit-.073*atk,0,-.055*turn)
            ring.rotation_euler=(-.26*atk,0,.12*turn+.55*atk-1.18*death);ring.scale=(1+.23*atk,)*3
            left.rotation_euler=(.31*walk-.65*atk+.36*death,.14*hit,.21*atk)
            pulse.scale=(.092*(1+.32*atk),.078*(1+.32*atk),.112*(1+.32*atk))
            for sg,o in zip((-1,1),rig['tails']):
                o.rotation_euler=(.11*turn+.22*atk-.39*death,.12*sg*walk-.16*sg*atk,.13*sg*turn)
                o.keyframe_insert(data_path='rotation_euler',frame=f)
            for o in [root,core,face,left,ring]:o.keyframe_insert(data_path='rotation_euler',frame=f)
            for o in [pulse,ring]:o.keyframe_insert(data_path='scale',frame=f)
            root.keyframe_insert(data_path='location',frame=f)
        start+=length+1
    return clips
render=base.split('def run(',1)[1].split("names=[(n,'npc')",1)[0]
render=render.replace("r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)","r,rig,orth=create(name)").replace(".56 if role in ('pet','wolf')","1.14 if role in ('pet','wolf')")
exec('def run('+render)
run('yanki-muhafizi','wolf')
