"""Original tripodal amethyst guardian. All geometry is built in Blender."""
from pathlib import Path
src=Path(__file__).with_name('ancient.py').read_text()
exec(src[:src.index('def ancient(')])
def mineral(name,a,b,width,depth,mats,seed,phase=0):
    """Asymmetric, off-axis crystal with separate cut planes and offset tip."""
    a,b=Vector(a),Vector(b); h=b-a; z=h.normalized(); x=z.cross(Vector((0,1,0))).normalized()
    if x.length<.02:x=Vector((1,0,0))
    y=z.cross(x);rng=random.Random(seed);sides=5; verts=[]
    for t,k in ((0,.60),(.19,.99),(.64,1),(.83,.67)):
        for i in range(sides):
            g=phase+math.tau*i/sides
            q=a+h*(t+rng.uniform(-.035,.035))+x*width*cos(g)*k+y*depth*sin(g)*k
            verts.append(tuple(q))
    verts.append(tuple(b+x*width*.29-y*depth*.15))
    faces=[tuple(reversed(range(sides)))]
    for k in range(3):
        for i in range(sides):
            p=k*sides+i;q=k*sides+(i+1)%sides
            faces.extend(((p,q,q+sides),(p,q+sides,p+sides)))
    faces += [(3*sides+i,3*sides+(i+1)%sides,4*sides) for i in range(sides)]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o)
    for m in mats:o.data.materials.append(m)
    for f in mesh.polygons:
        f.material_index=rng.choices(range(len(mats)),([9,6,2] if len(mats)==3 else [1]*len(mats)))[0]
    return o
def create(name):
    basalt=mat('Mürdüm volkanik cam',(.13,.082,.24),.16)
    slate=mat('Ametist gölgesi',(.32,.15,.49),.10)
    ruby=mat('Yoğun mor mineral',(.67,.28,.94),.15)
    violet=mat('Işıklı ametist kesiti',(.80,.56,.99),.10)
    snow=mat('Kırık beyaz-lila yüzey',(.96,.89,1.0))
    mint=mat('Çekirdek ve yüz feri',(.40,1,.91))
    foam=mat('Mineral damar ışığı',(.82,1,.99))
    for m,p in [(mint,.50),(foam,.72)]:
        b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=m.diffuse_color;b.inputs['Emission Strength'].default_value=p
    def k(n,a,b,w,d,m,par,seed,ph=0):return attach(mineral(n,a,b,w,d,m,seed,ph),par)
    dark=[basalt,slate,ruby]; bright=[ruby,violet,snow]
    root=j('Kristal Bekçisi · üç ayak kökü',(0,0,0))
    thorax=j('Mineral taç esnemesi',(0,.01,1.13),root)
    k('Kabuğun beş yüzlü asimetrik gövdesi',(0,.045,.60),(.04,.01,1.86),.61,.46,dark,thorax,6)
    # Crown leans backward; side silhouette is a crystal crown, not a humanoid helmet.
    tips=[((-.30,.115,1.11),(-.90,.20,2.01),.235,.23),((-.17,.17,1.25),(-.42,.39,2.48),.235,.24),((.10,.18,1.29),(.21,.35,2.70),.265,.27),((.32,.14,1.22),(.72,.22,2.32),.23,.24),((.38,.06,1.05),(.99,.015,1.86),.20,.19),((-.10,.33,1.25),(.02,.78,2.02),.23,.23)]
    for i,(a,b,w,d) in enumerate(tips):k('Arka sıradaki yontulmuş taç '+str(i+1),a,b,w,d,bright,thorax,88+i,.40*i)
    # Crystal heart is inset between angular cheek plates, with a low narrow turquoise slit.
    plaque('Kırık yüzün koyu yatağı',(0,-.482,1.38),[(-.38,.03),(-.27,-.19),(0,-.32),(.30,-.19),(.365,.055),(.20,.26),(-.18,.21)],.15,basalt,thorax)
    heart=j('Boşluk içinde parlayan prizma',(0,-.609,1.27),thorax)
    k('Çekirdek mızrağı',(-.031,-.603,1.06),(.025,-.626,1.46),.154,.094,[mint,foam,violet],heart,20)
    for side in (-1,1):
        k('Kıvrımlı elmas yanak',(side*.22,-.40,1.13),(side*.435,-.32,1.787),.162,.19,bright,thorax,31+side)
        plaque('Eğik turkuaz göz yarığı',(side*.167,-.645,1.54),[(-.093,-.014),(.097,-.020),(.072,.035),(-.073,.033)],.024,foam,thorax)
        for i in range(2):
            off=.058*i
            rod('Ön cephede açık mineral damarı',(side*(.32+off),-.462,1.39-off),(side*(.41+off),-.398,1.52-off),.013,.007,snow,thorax,5)
    legs=[]; feet=[]
    for i,g in enumerate((-.69*math.pi,-.31*math.pi,.50*math.pi)):
        x,y=cos(g),sin(g)
        def c(dist,z):return (x*dist,y*dist,z)
        l=j('Mineral mafsal '+str(i+1),c(.34,.94),root);legs.append(l)
        k('Saf ametist diz kapağı',c(.36,.60),c(.86,1.15),.205,.20,bright,l,120+i)
        k('Kısa bazalt eklem',c(.47,.84),c(.76,.30),.176,.164,dark,l,41+i)
        f=j('Eklemli üç pençeli ayak '+str(i+1),c(.72,.30),l);feet.append(f)
        k('Ayrışmış topuk',c(.65,.12),c(.82,.47),.24,.22,dark,f,113+i)
        for u in (-1,0,1):
            def toe(dist,z,cross):return (dist*x-cross*y,dist*y+cross*x,z)
            k('Kesik kuvars ayak pençesi',toe(.71,.135,u*.102),toe(1.16-abs(u)*.085,.045,u*.174),.090,.074,bright,f,147+u+i*8)
    return root,{'thorax':thorax,'heart':heart,'legs':legs,'feet':feet},3.67
def setup_anim(role,v):
    lengths={'idle':29,'walk':29,'attack':25,'hit':15,'death':29}
    r,b,h=v['root'],v['thorax'],v['heart'];s=1;clips={}
    for act,n in lengths.items():
        clips[act]=(s,n)
        for i in range(13):
            t=i/12; a=math.tau*t; wave=sin(a); impact=sin(math.pi*t)
            w=impact if act=='walk' else 0; atk=impact if act=='attack' else 0
            hit=impact if act=='hit' else 0; dead=t if act=='death' else 0
            f=s+round((n-1)*t)
            r.location=(.035*wave*w,-.27*atk+.11*hit,.064*w-.30*dead)
            r.rotation_euler=(-.27*atk+.24*hit+.28*dead,.21*dead,.07*wave*w+.62*dead)
            b.rotation_euler=(.031*wave-.13*atk+.32*dead,.05*wave+.42*dead,.038*wave+.19*hit)
            h.scale=(1+.31*atk+.07*wave-.51*dead,)*3
            for idx,(leg,foot) in enumerate(zip(v['legs'],v['feet'])):
                cycle=sin(a+idx*math.tau/3) if act=='walk' else 0;splay=1 if idx==0 else -1 if idx==1 else 0
                leg.rotation_euler=(.29*cycle+.15*atk-.19*dead,.23*cycle*splay+.22*dead*splay,.15*cycle*splay+.19*dead*splay)
                foot.rotation_euler=(-.36*cycle-.18*atk+.32*dead,.058*cycle*splay,0)
                leg.keyframe_insert(data_path='rotation_euler',frame=f);foot.keyframe_insert(data_path='rotation_euler',frame=f)
            for o,p in [(r,'location'),(r,'rotation_euler'),(b,'rotation_euler'),(h,'scale')]:o.keyframe_insert(data_path=p,frame=f)
        s+=n+1
    return clips
render=base.split('def run(',1)[1].split("names=[(n,'npc')",1)[0]
render=render.replace("r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)","r,rig,orth=create(name)").replace(".56 if role in ('pet','wolf')","1.31 if role in ('pet','wolf')")
exec('def run('+render)
run('kristal-bekcisi','wolf')
