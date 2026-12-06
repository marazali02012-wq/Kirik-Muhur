"""Original low-standing lacquered tower duelist, unrelated to forest shades."""
from pathlib import Path
src=Path(__file__).with_name('ancient.py').read_text()
exec(src[:src.index('def ancient(')])
def vane(n,rows,material,accent,parent):
    verts=[];faces=[]
    for x,y,z,w in rows:verts.extend([(x-w,y,z),(x,y+.046,z+.017),(x+w,y,z)])
    for i in range(len(rows)-1):
        a=i*3;faces.extend([(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)])
    mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(o)
    o.data.materials.append(material);o.data.materials.append(accent)
    mod=o.modifiers.new('Kalın dokuma ve dış dikiş','SOLIDIFY');mod.thickness=.024;mod.material_offset_rim=1
    return attach(o,parent)
def create(name):
    ink=mat('Lacivert cilalı gölge',(.22,.31,.55),.28)
    obs=mat('Derin patlıcan tabakası',(.35,.25,.52),.30)
    silk=mat('Canlı orkide giysi',(.77,.45,.92))
    lining=mat('Mavi gri iç kumaş',(.41,.61,.81))
    pearl=mat('Kırık fildişi seramik',(.97,.93,.79))
    steel=mat('Soğuk gümüş kesit',(.82,.92,.99),.39)
    light=mat('Deniz mavisi göz ve çentik',(.45,1,.95))
    dark=mat('Maske girintisi',(.065,.10,.19))
    b=light.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=light.diffuse_color;b.inputs['Emission Strength'].default_value=.55
    root=j('Kule düellocusu kök mafsalı',(0,0,0))
    hip=j('Düşük kalça ve etek',(0,.051,.87),root)
    body=j('Öne eğik gövde hareketi',(0,.025,1.18),hip)
    rings('Dikişli iç savaş elbisesi',[(.79,0,.066,.20,.167),(.92,0,.072,.232,.185),(1.12,0,-.017,.248,.204),(1.38,0,-.013,.327,.205),(1.48,0,-.030,.282,.173),(1.56,0,-.051,.233,.147)],ink,body,9)
    rings('Seramik omuz yaka kenarı',[(1.39,0,-.024,.328,.204),(1.44,0,-.039,.346,.191),(1.49,0,-.051,.267,.152)],lining,body,11)
    for z,w in [(1.38,.25),(1.21,.22),(1.08,.20)]:
        plaque('Kabartmalı çapraz ipek zırh',(0,-.214,z),[(-w,.032),(-w+.033,.103),(w-.039,-.01),(w,-.074)],.071,silk,body)
    slab('Tokalı geniş pamuk kemer',(0,-.07,.92),(.52,.39,.139),obs,hip,113)
    plaque('Buz mavisi tek bel tokası',(.029,-.286,.937),[(-.106,.015),(-.064,.067),(.057,.078),(.103,.002),(.054,-.048),(-.052,-.04)],.05,steel,hip)
    face=j('Yana uzanan başlık yüzü',(0,-.108,1.62),body)
    slab('Keskin tepeli asimetrik başlık',(.015,-.071,1.801),(.466,.425,.43),obs,face,154,.04)
    slab('Arkaya süzülen kapüşon kaması',(.135,.106,1.929),(.313,.391,.296),ink,face,287,-.22)
    outline=[(-.226,.061),(-.15,.152),(.083,.141),(.184,.099),(.159,-.049),(.069,-.139),(-.114,-.11),(-.174,-.062)]
    plaque('Açılı beyaz maske',(0,-.355,1.793),outline,.07,pearl,face)
    plaque('Koyu kesik göz kanalı',(0,-.374,1.809),[(-.176,.024),(.131,.045),(.153,.009),(.116,-.018),(-.143,-.005)],.036,dark,face)
    for sg in (-1,1):
        rod('İki okunaklı göz çizgisi',(sg*.073-.044,-.398,1.817),(sg*.073+.043,-.398,1.826),.019,.014,light,face,6)
    cloth=[]
    for i,(x,y) in enumerate([(-.155,.035),(.014,.17),(.18,.024)]):
        o=j('Üç uçlu katlı kumaş '+str(i+1),(x,y,1.075 if i==1 else .93),hip);cloth.append(o)
        s=(-1,0,1)[i];drift=.10*s
        vane('Özgün uçuşan kumaş parçası',[(x,y,1.06,.095),(x+drift*.40,y+.06,.83,.135),(x+drift,y+.168,.54,.123),(x+drift*1.55,y+.263,.374+i*.056,.060),(x+drift*1.75+.03,y+.354,.29+i*.071,.011)],silk if i%2==0 else obs,lining,o)
        rod('Yırtmaç dokuma dikişi',(x-.064,y-.007,.86),(x+drift-.062,y+.157,.565),.015,.005,lining,o,5)
    # A tall diagonal banner, narrow near the shoulder and split at the far end.
    streamer=j('Diyagonal başlık kuşağı',(.142,.125,1.62),body);cloth.append(streamer)
    vane('Alından yana açılan katlı kurdele',[(.13,.117,1.627,.075),(.30,.228,1.695,.116),(.478,.275,1.726,.092),(.675,.347,1.697,.052),(.826,.421,1.661,.005)],silk,lining,streamer)
    legs=[];ankles=[];arms=[];elbows=[]
    for side in (-1,1):
        x=side*.168;l=j('Çapraz uyluk '+str(side),(x,.061,.88),hip);legs.append(l)
        rod('Gölge dokuması uyluk',(x,.06,.88),(side*.252,-.075,.499),.104,.078,ink,l,9)
        slab('Kalın dirsekli diz koruyucu',(side*.252,-.087,.499),(.196,.246,.195),lining,l,57+side,.15*side)
        f=j('İnce incik mafsalı '+str(side),(side*.252,-.051,.492),l);ankles.append(f)
        rod('Bileğe daralan kama',(side*.252,-.061,.459),(side*.231,.049,.151),.081,.066,obs,f,8)
        slab('Çentik uçlu yumuşak bot',(side*.236,-.068,.08),(.184,.335,.169),ink,f,201+side,.13*side)
        rod('Soluk ayak üstü bağı',(side*.244,-.125,.137),(side*.218,-.065,.155),.028,.018,steel,f,6)
        a=j('Esnek omuz '+str(side),(side*.314,-.002,1.416),body);arms.append(a)
        slab('Asimetrik çentikli omuz kabuğu',(side*.342,-.017,1.433),(.286 if side>0 else .325,.317,.255),steel if side>0 else silk,a,196+side,.30*side)
        rod('Eğik üst kol',(side*.348,.003,1.39),(side*.466,-.048,1.205),.101,.077,ink,a,9)
        e=j('İki bıçak kumandası '+str(side),(side*.443,-.066,1.205),a);elbows.append(e)
        slab('Geniş bilek bağı',(side*.505,-.17,1.102),(.172,.357,.176),lining,e,265+side)
        blade=[(-.076,-.092),(-.126,.196),(-.113,.405),(.11,.752),(.136,.448),(.109,.297),(.159,.15),(.061,-.092)]
        if side<0:blade=[(-xx*.8,zz*.81) for xx,zz in blade][::-1]
        xx=side*.655;zz=1.115 if side>0 else 1.033
        plaque('Tek hamle kristal kama',(xx,-.317,zz),blade,.084,ink,e)
        edge=[(.047,-.076),(.157,.152),(.112,.298),(.135,.446),(.110,.751),(.086,.49),(.065,.293),(.106,.146),(.008,-.067)]
        if side<0:edge=[(-xx*.8,z*.81) for xx,z in edge][::-1]
        plaque('Mavi bıçak ışık kenarı',(xx,-.336,zz),edge,.027,light if side>0 else steel,e)
    return root,{'hip':hip,'body':body,'face':face,'cloth':cloth,'legs':legs,'ankles':ankles,'arms':arms,'elbows':elbows},3.28
def setup_anim(role,v):
    r=v['root'];h=v['hip'];b=v['body'];m=v['face'];start=1;clips={}
    for act,n in {'idle':29,'walk':29,'attack':25,'hit':15,'death':29}.items():
        clips[act]=(start,n)
        for i in range(13):
            t=i/12;wave=sin(math.tau*t);pulse=sin(math.pi*t)
            walk=wave if act=='walk' else 0;atk=pulse if act=='attack' else 0
            swing=math.cos(math.pi*t)*atk;hit=pulse if act=='hit' else 0;dead=t if act=='death' else 0
            f=start+round((n-1)*t)
            r.location=(.070*walk+.17*atk,-.255*atk+.13*hit,.053*abs(walk)-.40*dead)
            r.rotation_euler=(-.185*atk+.24*hit+.79*dead,.43*dead,.109*walk-.47*dead)
            h.rotation_euler=(.051*wave,.099*walk,.20*walk)
            b.rotation_euler=(-.10-.29*atk+.18*hit,.29*swing+.22*dead,.18*walk+.45*swing)
            m.rotation_euler=(.06*wave+.16*hit,.12*walk,-.12*swing+.31*dead)
            for idx,c in enumerate(v['cloth']):
                d=(idx-1) if idx<3 else .85;c.rotation_euler=(.06*wave-.21*atk+.36*dead,.14*d*walk+.16*d*atk,.125*d*wave+.37*swing)
                c.keyframe_insert(data_path='rotation_euler',frame=f)
            for sg,l,ft,a,e in zip((-1,1),v['legs'],v['ankles'],v['arms'],v['elbows']):
                l.rotation_euler=(.53*sg*walk-.26*atk*sg+.27*dead,.23*sg*dead,.063*sg*walk)
                ft.rotation_euler=(-.32*abs(walk)+.37*dead,0,.045*sg*dead)
                a.rotation_euler=(-.43*sg*walk-.87*atk*sg+.29*hit,.78*swing*sg+.36*dead,.45*atk*sg-.35*dead*sg)
                e.rotation_euler=(-.12*sg*walk-.69*atk+.21*dead,.55*swing*sg,.14*atk*sg)
                for o in (l,ft,a,e):o.keyframe_insert(data_path='rotation_euler',frame=f)
            for o in (r,h,b,m):o.keyframe_insert(data_path='rotation_euler',frame=f)
            r.keyframe_insert(data_path='location',frame=f)
        start+=n+1
    return clips
render=base.split('def run(',1)[1].split("names=[(n,'npc')",1)[0]
render=render.replace("r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)","r,rig,orth=create(name)").replace(".56 if role in ('pet','wolf')","1.02 if role in ('pet','wolf')")
exec('def run('+render)
run('kule-golge-bicagi','wolf')
