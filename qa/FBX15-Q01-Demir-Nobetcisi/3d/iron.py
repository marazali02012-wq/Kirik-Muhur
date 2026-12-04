"""Original Iron Terrace clockwork sentry, built from scratch."""
from pathlib import Path
src=Path(__file__).with_name('ancient.py').read_text()
exec(src[:src.index('def ancient(')])
def create(name):
    ink=mat('Ocak karası dökme demir',(.19,.24,.32),.38)
    pewter=mat('Çekiçlenmiş açık çelik',(.75,.80,.86),.40)
    white=mat('Keskin kalay yüzü',(.93,.97,1.0),.26)
    russet=mat('Kızgın bakır',(.94,.47,.20),.34)
    gold=mat('Döküm sarı pirinç',(.95,.66,.28),.34)
    lit=mat('Fırın alevi',(1,.84,.35))
    nd=lit.node_tree.nodes.get('Principled BSDF')
    nd.inputs['Emission Color'].default_value=lit.diffuse_color;nd.inputs['Emission Strength'].default_value=.63
    r=j('Otomat kök mafsalı',(0,0,0))
    hip=j('Döner kalça yatakları',(0,.02,.91),r)
    torso=j('Üç parçalı demir zırh',(0,.045,1.18),hip)
    rings('Divit göğüs dökümü',[(.99,0,.02,.25,.19),(1.12,0,.05,.29,.21),(1.32,0,.05,.41,.23),(1.59,0,.06,.38,.22),(1.70,0,.06,.28,.18)],ink,torso,8)
    for i in range(3):
        plaque('Yel değirmeni göğüs levhası',(0,-.196-i*.012,1.14+i*.147),[(-.29-i*.021,.039),(-.22-i*.029,.11),(0,.065),(.29+i*.028,.110),(.316+i*.020,.026),(0,-.078)],.053,pewter if i%2==0 else russet,torso)
    for side in (-1,1):
        rod('Yükselen pirinç gövde dikişi',(side*.24,-.256,1.10),(side*.306,-.22,1.554),.019,.009,gold,torso,5)
        rod('Arka demir piston',(side*.235,.259,1.13),(side*.29,.35,1.67),.045,.029,russet,torso,7)
        rod('Baca ucundaki sıcak açık metal',(side*.29,.35,1.65),(side*.297,.369,1.80),.062,.042,pewter,torso,8)
    head=j('Yelpaze vizörü',(0,-.033,1.845),torso)
    slab('Kesik prizma miğfer',(0,-.02,1.867),(.417,.438,.46),pewter,head,31)
    plaque('V yüz koruması',(0,-.24,1.862),[(-.2,.085),(-.113,.164),(0,.073),(.107,.163),(.203,.083),(.156,-.072),(0,-.176),(-.163,-.078)],.105,ink,head)
    plaque('Fırın görüş çizgisi',(0,-.290,1.891),[(-.149,.034),(0,-.008),(.151,.049),(.119,-.024),(0,-.055),(-.122,-.022)],.024,lit,head)
    for side in (-1,1):
        rod('Arkaya yatık siper çatalı',(side*.15,.02,1.97),(side*.27,.145,2.235),.047,.019,russet,head,6)
    legs=[];feet=[];arms=[];elbows=[]
    for sg in (-1,1):
        ax=sg*.145;l=j('Pistonlu bacak '+str(sg),(ax,.025,.92),hip);legs.append(l)
        rod('Üst makas iskeleti',(ax,.025,.88),(ax*1.52,.005,.51),.094,.077,ink,l,8)
        for dx in (-.053,.053):
            rod('Ayarlanabilir bacak pistonu',(ax+dx,-.017,.88),(ax*1.52+dx,-.063,.54),.023,.033,gold,l,6)
        slab('Bakır diz yatağı',(ax*1.52,-.058,.51),(.205,.230,.196),russet,l,72+sg)
        f=j('Alt bacak yayı',(ax*1.52,0,.49),l);feet.append(f)
        rod('Uzun demir incik',(ax*1.52,.01,.51),(ax*1.59,.051,.18),.073,.064,pewter,f,7)
        slab('İki uçlu çizmeli kaide',(ax*1.61,-.084,.09),(.219,.391,.174),ink,f,543+sg,.12*sg)
        for t in (-.053,.053):
            rod('Yaldızlı uç porsiyonu',(ax*1.61+t,-.179,.103),(ax*1.61+t,-.268,.042),.031,.020,white,f,5)
        sh=sg*.39;a=j('Askı omuzu '+str(sg),(sh,.047,1.58),torso);arms.append(a)
        slab('Asimetrik omuz başı',(sh*1.10,.032,1.59),(.32 if sg<0 else .39,.38,.302),russet if sg<0 else pewter,a,256+sg,.21*sg)
        rod('Kaz ayağı üst kolu',(sh*1.08,.02,1.52),(sh*1.36,-.068,1.29),.104,.082,ink,a,8)
        e=j('Çelik dirsek mafsalı '+str(sg),(sh*1.35,-.056,1.29),a);elbows.append(e)
        slab('Dar pistonlu eldiven',(sh*1.39,-.21,1.13),(.19,.39,.207),pewter,e,39+sg)
        if sg<0:
            # Compact fork buckler for readable asymmetry, separate from the blade.
            plaque('İkiye çatallı parmak siperi',(sh*1.44,-.434,1.187),[(-.17,-.173),(-.167,.222),(-.045,.297),(0,.138),(.073,.26),(.148,.216),(.154,-.175),(0,-.246)],.103,russet,e)
            plaque('Kalın koyu siper oluğu',(sh*1.44,-.448,1.187),[(-.039,-.14),(-.059,.10),(0,.148),(.066,.105),(.041,-.132),(0,-.171)],.024,ink,e)
        else:
            # Swept fictional fantasy blade, not a straight human soldier sword silhouette.
            xx=sh*1.50
            rod('Kanca bıçağın pirinç kabzası',(xx,-.32,1.005),(xx,-.383,1.287),.053,.053,gold,e,8)
            outline=[(-.034,-.016),(.110,-.016),(.195,.24),(.257,.57),(.253,.84),(.122,.968),(.156,.68),(.092,.466),(-.012,.314)]
            plaque('Geri kavisli demir kanca bıçak',(xx,-.403,1.17),outline,.079,pewter,e)
            edge=[(.106,-.014),(.194,.24),(.257,.57),(.253,.84),(.122,.968),(.221,.81),(.209,.562),(.157,.253),(.067,.028)]
            plaque('Parlak ince tek dış hat',(xx,-.414,1.17),edge,.023,white,e)
    return r,{'hip':hip,'torso':torso,'head':head,'legs':legs,'feet':feet,'arms':arms,'elbows':elbows},3.30
def setup_anim(role,v):
    r=v['root'];h=v['hip'];b=v['torso'];head=v['head'];nxt=1;clips={}
    for act,n in {'idle':29,'walk':29,'attack':29,'hit':15,'death':29}.items():
        clips[act]=(nxt,n)
        for i in range(13):
            t=i/12;w=sin(t*math.tau);walk=w if act=='walk' else 0
            atk=sin(math.pi*t) if act=='attack' else 0; swing=atk*math.cos(math.pi*t);hit=sin(math.pi*t) if act=='hit' else 0;dead=t if act=='death' else 0
            f=nxt+round((n-1)*t)
            r.location=(.023*walk+.13*atk,-.237*atk+.105*hit,.075*abs(walk)-.41*dead);r.rotation_euler=(-.08*atk+.26*hit+.85*dead,.45*dead,.06*walk+.62*dead)
            h.rotation_euler=(.012*w,.105*walk,.14*walk)
            b.rotation_euler=(.033*w-.19*atk,.24*swing-.16*hit,.30*swing-.27*dead)
            head.rotation_euler=(.08*atk-.085*w,.08*hit,-.063*w+.165*dead)
            for sg,l,foot,a,e in zip((-1,1),v['legs'],v['feet'],v['arms'],v['elbows']):
                l.rotation_euler=(.40*sg*walk-.11*atk+.28*dead,-.19*sg*dead,.052*sg*walk)
                foot.rotation_euler=(-.33*abs(walk)-.022*w+.45*dead,.04*sg*walk,.05*sg*dead)
                a.rotation_euler=(-.38*sg*walk-.67*atk*sg-.34*dead,.82*swing*sg+.16*hit,.47*atk*sg+.62*dead*sg)
                e.rotation_euler=(-.12*sg*walk-.57*atk+.44*dead,.53*swing*sg,.27*atk*sg)
                for o in (l,foot,a,e):o.keyframe_insert(data_path='rotation_euler',frame=f)
            for o in (r,h,b,head):o.keyframe_insert(data_path='rotation_euler',frame=f)
            r.keyframe_insert(data_path='location',frame=f)
        nxt+=n+1
    return clips
render=base.split('def run(',1)[1].split("names=[(n,'npc')",1)[0]
render=render.replace("r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)","r,rig,orth=create(name)").replace(".56 if role in ('pet','wolf')","1.14 if role in ('pet','wolf')")
exec('def run('+render)
run('demir-nobetcisi','wolf')
