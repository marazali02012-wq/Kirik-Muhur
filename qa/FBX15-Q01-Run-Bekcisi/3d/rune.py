"""Original animated amber inscribed receiver for the Iron Terrace."""
from pathlib import Path
src=Path(__file__).with_name('ancient.py').read_text()
exec(src[:src.index('def ancient(')])
def create(name):
    shell=mat('Gece lacivert mine',(.28,.40,.67),.32)
    jade=mat('Emaye katman',(.34,.68,.81),.23)
    ivory=mat('Parlak şampanya seramik',(.96,.89,.67),.14)
    gold=mat('Döküm bakır kabartma',(.99,.69,.36),.30)
    navy=mat('Derin oluk',(.075,.127,.225))
    amber=mat('Rün sarısı',(1,.92,.35))
    blue=mat('Açık mavi yazıt',(.68,.99,1))
    for matl,strength in [(amber,.86),(blue,.42)]:
        bs=matl.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=matl.diffuse_color;bs.inputs['Emission Strength'].default_value=strength
    r=j('Rün levhası süzülme kökü',(0,0,0))
    core=j('Katlı döngü ana mafsalı',(0,.02,1.27),r)
    front=[(-.37,-.49),(-.57,-.20),(-.55,.20),(-.37,.49),(0,.66),(.37,.49),(.55,.20),(.57,-.20),(.37,-.49),(0,-.61)]
    plaque('On yüzlü seramik dış plaka',(0,-.28,1.34),front,.235,ivory,core)
    plaque('Çift düzlemli sağ-sol zırh',(0,-.312,1.34),[(x*.87,y*.91) for x,y in front],.087,shell,core)
    plaque('Ön elmas oyuk',(0,-.336,1.34),[(0,-.34),(-.32,0),(0,.368),(.32,0)],.047,navy,core)
    diamond=j('Kilit taşı dönüşü',(0,-.465,1.34),core)
    ico('Kenarları kesilmiş canlı kilit',(0,-.482,1.34),(.200,.083,.248),amber,diamond,1)
    plaque('Sarı kilidin güç penceresi',(0,-.561,1.34),[(-.055,.019),(.049,.019),(.074,.066),(0,.151),(-.071,.071)],.042,ivory,diamond)
    for sg in (-1,1):
        for i,((x1,z1),(x2,z2)) in enumerate([((.15,1.79),(.22,1.71)),((.22,1.71),(.39,1.71)),((.39,1.71),(.455,1.57)),((.455,1.57),(.402,1.50)),((.405,1.21),(.405,1.04)),((.405,1.04),(.293,.94)),((.293,.94),(.16,.99))]):
            rod('Seramik üstü rün oyuğu',(sg*x1,-.351,z1),(sg*x2,-.352,z2),.015,.015,blue if i<4 else amber,core,5)
        slab('Yan tarafta dişli küp',(sg*.53,.027,1.34),(.238,.39,.376),gold,core,90+sg,.21*sg)
        slab('Arkadaki yatay pirinç kilit',(sg*.21,.261,1.34),(.26,.142,.67),shell,core,441+sg,.25*sg)
        for i in range(3):
            rod('Arka kinetik şerit',(sg*.135,.354,1.15+i*.18),(sg*.364,.356,1.195+i*.18),.017,.009,amber if i==1 else jade,core,5)
    fins=[]
    for idx,(x,y,z,sg) in enumerate([(-.57,-.065,.82,-1),(.58,-.065,.82,1),(-.53,.143,1.81,-1),(.54,.143,1.81,1)]):
        jnt=j('Manyetik delikli rün kanadı '+str(idx+1),(x,y,z),r);fins.append(jnt)
        # Four separate enamel fins. Negative space cut out around the inner corner.
        pol=[(0,-.158),(-.165,-.048),(-.14,.18),(.03,.292),(.177,.187),(.12,.062),(.023,.105),(-.009,.025),(.097,-.057)]
        if sg<0:pol=[(-xx,zz) for xx,zz in pol][::-1]
        plaque('Süzülen çentikli pirinç kanat',(x,y-.086,z),pol,.134,gold,jnt)
        plaque('Parlak emaye kapak',(x,y-.101,z),[(xx*.81,zz*.81) for xx,zz in pol],.053,jade,jnt)
        rod('Kanat yazıtı',(x+sg*.009,y-.115,z+.03),(x-sg*.057,y-.117,z+.179),.018,.011,blue,jnt,5)
    skirt=j('Ayrık alt kama',(0,.073,.59),r)
    plaque('Aşağı bakan çift kilit',(0,-.155,.58),[(-.25,.09),(0,.004),(.25,.09),(.208,-.045),(0,-.211),(-.208,-.045)],.288,shell,skirt)
    plaque('Görünen sıcak alt kenar',(0,-.169,.553),[(-.22,.05),(0,-.109),(.22,.05),(.164,-.025),(0,-.162),(-.164,-.025)],.024,gold,skirt)
    return r,{'core':core,'diamond':diamond,'fins':fins,'skirt':skirt},3.22
def setup_anim(role,v):
    r,b,d,k=v['root'],v['core'],v['diamond'],v['skirt'];nxt=1;clips={}
    for act,n in {'idle':29,'walk':29,'attack':31,'hit':15,'death':29}.items():
        clips[act]=(nxt,n)
        for i in range(13):
            t=i/12;w=sin(t*math.tau);drift=w if act=='walk' else 0
            pulse=sin(math.pi*t);atk=pulse if act=='attack' else 0;hit=pulse if act=='hit' else 0;dead=t if act=='death' else 0
            f=nxt+round((n-1)*t)
            r.location=(.035*drift,-.147*atk,.065*w-.57*dead)
            r.rotation_euler=(-.09*drift-.32*atk+.31*hit-.55*dead,.057*drift+.93*dead,.08*drift)
            b.rotation_euler=(.047*w+.14*atk,.08*atk-.21*hit,.325*dead)
            d.rotation_euler=(.27*atk,.33*w+.59*atk,.1*w);d.scale=(1+.28*atk-.32*dead,)*3
            k.rotation_euler=(.08*w-.24*atk,.09*hit,.31*dead)
            for jdx,o in enumerate(v['fins']):
                sg=-1 if jdx%2==0 else 1;up=1 if jdx>=2 else -1
                x0,z0=(.57,.82) if jdx<2 else (.535,1.81)
                y0=-.065 if jdx<2 else .143
                o.location=(sg*(x0+.059+.20*atk-.12*dead),y0-.117*atk,.045*up*w+z0+up*.175*atk-.14*dead)
                o.rotation_euler=(-.082*w-.21*atk,sg*(.13*w+.55*atk+.64*dead),.10*sg*drift-.45*sg*dead)
                for q in ('location','rotation_euler'):o.keyframe_insert(data_path=q,frame=f)
            for o in (r,b,d,k):o.keyframe_insert(data_path='rotation_euler',frame=f)
            r.keyframe_insert(data_path='location',frame=f);d.keyframe_insert(data_path='scale',frame=f)
        nxt+=n+1
    return clips
render=base.split('def run(',1)[1].split("names=[(n,'npc')",1)[0]
render=render.replace("r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)","r,rig,orth=create(name)").replace(".56 if role in ('pet','wolf')","1.09 if role in ('pet','wolf')")
exec('def run('+render)
run('run-bekcisi','wolf')
