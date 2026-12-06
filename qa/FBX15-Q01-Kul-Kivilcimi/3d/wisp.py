from pathlib import Path
source=Path(__file__).with_name('ancient.py').read_text()
exec(source[:source.index('def ancient(')])
def ember(n):
    coal=mat('Kömür kabuğu',(.22,.064,.065))
    ash=mat('Soğuk kül uçları',(.39,.215,.216))
    red=mat('Kızıl lav',(.95,.235,.075))
    orange=mat('Bakır alev',(.99,.34,.077))
    gold=mat('Sarı köz', (1,.72,.17))
    white=mat('Açık sarı çekirdek',(1,.93,.64))
    # Small hovering cinder: no human skeleton or round flat billboard.
    root=j('Köz uçuş kontrolü',(0,0,0))
    body=j('Dönen köz merkezi',(0,0,1.02),root)
    r=rings('Çatlamış damla şeklinde gerçek taş hacim',[(.54,0,.16,.06,.07),(.70,0,.066,.20,.163),(.94,0,0,.315,.286),(1.17,0,.03,.301,.258),(1.36,0,.125,.189,.162),(1.54,.04,.26,.035,.05)],coal,body,9)
    r.data.materials.append(ash);r.data.materials.append(red)
    for p in r.data.polygons:
        p.material_index=1 if p.index%7 in (2,5) else 2 if p.index%13==0 else 0
    for m in [gold,white]:
        shader=m.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Emission Color'].default_value=m.diffuse_color
        shader.inputs['Emission Strength'].default_value=.48 if m==gold else .75
    ico('Karanlık yüz oyuğu',(0,-.225,1.095),(.232,.113,.202),coal,body,2)
    plaque('Kırık damla kor maske',(0,-.349,1.081),[(0,-.16),(-.175,-.052),(-.146,.068),(-.048,.117),(.013,.162),(.128,.103),(.189,.043),(.125,-.095)],.10,red,body)
    ico('Turuncu iç sıcak hacim',(.014,-.321,1.124),(.145,.055,.126),orange,body,2)
    for si in (-1,1):
        eyeOutline=[(-.081,-.028),(.058,-.022),(.066,.026),(-.063,.056)] if si==1 else [(-.058,-.023),(.08,-.028),(.062,.056),(-.063,.027)]
        plaque('Açık köz gözü',(si*.098,-.423,1.163),[(x*1.13,z*1.16) for x,z in eyeOutline],.028,white,body)
        rod('Yüz kırığı',(si*.17,-.332,1.105),(si*.239,-.174,1.024),.016,.009,gold,body,6)
    ico('Alt yanar çekirdek',(0,-.27,.806),(.102,.062,.094),gold,body,2)
    fins=[]
    for si in (-1,1):
        p=j('Alev kanadı '+str(si),(si*.21,.065,1.041),body)
        fins.append(p)
        points=[(si*.17,0,.87),(si*.42,.005,.875),(si*.72,.12,1.01),(si*.817,.28,1.289),(si*.613,.154,1.24),(si*.65,.15,1.514),(si*.408,.070,1.333),(si*.27,.055,1.49)]
        # Faceted wing with front ridge and closed reverse, not a paper quad.
        verts=[(x,y-.087,z) for x,y,z in points]+[(si*.45,-.151,1.16),(si*.45,.178,1.16)]
        fs=[(i,(i+1)%8,8) for i in range(8)]+[((i+1)%8,i,9) for i in range(8)]
        if si<0: fs=[f[::-1] for f in fs]
        mesh=bpy.data.meshes.new('Çatallı kor tüyü');mesh.from_pydata(verts,[],fs);mesh.update()
        ob=bpy.data.objects.new('Çatallı köz kanadı',mesh);bpy.context.collection.objects.link(ob)
        for matl in [red,orange,gold,ash]:ob.data.materials.append(matl)
        for face in mesh.polygons:face.material_index=[0,1,1,2,1,2,0,3,0,1,1,2,1,0,1,3][face.index]
        attach(ob,p)
        rod('Kanat boyunca sıcak damar',(si*.268,-.12,1.02),(si*.579,-.058,1.22),.032,.013,gold,p,6)
        ico('Kanattan ayrılan kıvılcım',(si*.78,.188,1.485 if si<0 else 1.418),(.058,.049,.092),orange,p,1)
    tail=j('Arka kıvılcım yayı',(0,.196,.87),body)
    for i,(p,s) in enumerate([((0,.29,.745),(.16,.145,.175)),((-.105,.463,.615),(.116,.127,.129)),((-.163,.592,.727),(.079,.089,.109)),((-.107,.718,.848),(.037,.042,.067))]):
        q=ico('Köz izi taşı '+str(i),p,s,[red,orange,gold,white][i],tail,2 if i<2 else 1)
        q.rotation_euler.y=-i*.21
    for i,(x,y,z) in enumerate([(-.23,.12,1.57),(.28,.225,1.676),(.11,.37,1.484)]):
        ico('Kırık küller '+str(i),(x,y,z),(.052,.044,.081),[red,orange,ash][i],body,1)
    return root,{'body':body,'fins':fins,'tail':tail},2.91

def setup_anim(role,rig):
    lengths={'idle':25,'walk':29,'attack':22,'hit':13,'death':24}
    start=1;clips={};r=rig['root'];b=rig['body'];v=rig['tail']
    for a,d in lengths.items():
        clips[a]=(start,d)
        for i in range(9):
            t=i/8; p=math.tau*t; pulse=math.sin(math.pi*t); fl=math.sin(p)
            r.location=(0,-(.31*pulse if a=='attack' else 0),.065*math.sin(p) if a=='idle' else .085*abs(fl) if a=='walk' else .10*pulse if a=='attack' else -.39*t if a=='death' else .02*pulse)
            r.rotation_euler=((-.53*pulse if a=='attack' else .26*pulse if a=='hit' else .12*fl if a=='walk' else .55*t if a=='death' else .035*fl),.93*t if a=='death' else .058*math.sin(p+.9), .055*fl)
            r.scale=((1-.52*t,)*3 if a=='death' else (1,1,1))
            b.rotation_euler=(.095*math.sin(p+.2),.13*fl,.048*fl)
            v.rotation_euler=(-.14*math.sin(p+.6),.17*fl,.22*math.sin(p+.44))
            for si,f in zip((-1,1),rig['fins']):
                f.rotation_euler=(.065*fl,si*(.13*math.sin(p+.32)+(.31*pulse if a=='attack' else .66*t if a=='death' else .19*fl if a=='walk' else 0)),si*(.10*fl-.38*pulse if a=='hit' else .06*fl))
            frame=start+round(t*(d-1))
            for o in [r,b,v,*rig['fins']]:o.keyframe_insert(data_path='rotation_euler',frame=frame)
            r.keyframe_insert(data_path='location',frame=frame);r.keyframe_insert(data_path='scale',frame=frame)
        start+=d+1
    return clips

renderer=base.split('def run(',1)[1].split("names=[(n,'npc')",1)[0]
renderer=renderer.replace("r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)","r,rig,orth=ember(name)").replace(".56 if role in ('pet','wolf')",".92 if role in ('pet','wolf')")
exec('def run('+renderer)
run('kul-kivilcimi','wolf')
