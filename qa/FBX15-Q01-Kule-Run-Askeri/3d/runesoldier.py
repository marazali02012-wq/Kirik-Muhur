"""Original two-legged amber-script custodian for the Tower. No borrowed asset."""
from pathlib import Path
src=Path(__file__).with_name('ancient.py').read_text()
exec(src[:src.index('def ancient(')])
def create(name):
    sage=mat('Koyu toprak yeşili elbise',(.21,.39,.30))
    moss=mat('Açık yeşim kenarı',(.46,.70,.48),.10)
    cherry=mat('Kiremit kırmızısı seramik',(.77,.28,.22),.18)
    ivory=mat('Antik krem yazıt taşı',(.98,.89,.66))
    copper=mat('Altın bakır kabartma',(.94,.67,.32),.35)
    teal=mat('Rün çekirdeği',(.69,1,.73))
    dusk=mat('Göz ve doku girintisi',(.16,.20,.23))
    n=teal.node_tree.nodes.get('Principled BSDF');n.inputs['Emission Color'].default_value=teal.diffuse_color;n.inputs['Emission Strength'].default_value=.75
    r=j('Rün Askeri kök mafsalı',(0,0,0))
    hip=j('Çift etekli bel dönüşü',(0,.035,.97),r)
    body=j('Kırmızı levhalı gövde',(0,.018,1.25),hip)
    rings('Yeşim kenarlı yazıt elbisesi',[(.82,0,.072,.249,.198),(.97,0,.04,.261,.188),(1.22,0,.045,.269,.192),(1.47,0,.001,.366,.205),(1.58,0,-.015,.31,.189),(1.67,0,-.033,.215,.149)],sage,body,11)
    for i in range(3):
        z=1.18+i*.118
        plaque('Kemerden yükselen kiremit zırh',(0,-.205,z),[(-.29,.065),(-.192,.092),(0,.057),(.23,.108),(.309,.035),(.22,-.067),(0,-.087),(-.24,-.051)],.09,cherry,body)
    rings('Köşeli krem omuz yakası',[(1.54,0,.01,.364,.212),(1.607,0,-.012,.355,.198),(1.663,0,-.029,.29,.171)],ivory,body,9)
    plaque('Göğüste yıldırım yazısı',(0,-.248,1.344),[(.031,.180),(-.074,.028),(-.008,.040),(-.049,-.143),(.093,.023),(.025,.01)],.045,copper,body)
    h=j('Çan alınlığı',(0,-.01,1.78),body)
    slab('Urna başı kırmızı taş',(.009,-.02,1.877),(.408,.389,.425),cherry,h,351)
    slab('Üst çan kubbesi',(.018,.038,2.035),(.464,.37,.254),copper,h,171,.13)
    for sg in (-1,1):
        rod('Başlık kabartma yaka boynuzu',(sg*.165,.078,2.06),(sg*.31,.154,2.254),.052,.021,ivory,h,7)
    plaque('İki gözenekli antik yazıt maskesi',(0,-.26,1.865),[(-.184,.076),(-.135,.166),(.125,.164),(.174,.112),(.149,-.044),(.091,-.156),(-.088,-.157),(-.158,-.035)],.081,ivory,h)
    for sg in (-1,1):
        plaque('Koyu yatık göz yeri',(sg*.077,-.275,1.879),[(-.06,.036),(.055,.014),(.055,-.028),(-.06,-.018)],.035,dusk,h)
        rod('Yeşil rün gözü',(sg*.077-.031,-.298,1.884),(sg*.077+.03,-.300,1.882),.016,.013,teal,h,6)
    rod('Başlığın dik gözyaşı sembolü',(0,-.285,1.933),(.008,-.289,2.025),.018,.010,cherry,h,5)
    tails=[];legs=[];feet=[];arms=[];elbows=[]
    for sg in (-1,1):
        side=j('Yan açılır etek parçası '+str(sg),(sg*.18,.034,.91),hip);tails.append(side)
        plaque('Ayrık yeşim etek kanadı',(sg*.216,-.151,.75),[(-.105,.289),(.100,.254),(.149,-.135),(.093,-.348),(-.092,-.36),(-.137,-.121)],.30,sage,side)
        plaque('Kiremit uçlu dış etek levhası',(sg*.215,-.169,.683),[(-.073,.177),(.076,.159),(.095,-.139),(.045,-.225),(-.056,-.201),(-.094,-.101)],.051,cherry,side)
        rod('Yeşim etek kenarı kabartması',(sg*.288,-.192,.876),(sg*.319,-.178,.554),.021,.013,ivory,side,5)
        l=j('Hikâye nöbeti uyluğu '+str(sg),(sg*.155,.042,.84),hip);legs.append(l)
        rod('Koyu zırhlı bacak',(sg*.157,.054,.84),(sg*.231,-.030,.50),.105,.081,dusk,l,8)
        f=j('İncik ve bot mafsalı '+str(sg),(sg*.231,-.027,.51),l);feet.append(f)
        slab('Eğimli alt bacak seramiği',(sg*.235,-.025,.34),(.188,.239,.333),sage,f,203+sg,.16*sg)
        slab('Antik kalın devlet pabucu',(sg*.232,-.106,.087),(.233,.373,.172),ivory if sg>0 else moss,f,205+sg,.09*sg)
        a=j('Çan omuz fosforu '+str(sg),(sg*.37,-.002,1.515),body);arms.append(a)
        slab('Geniş kiremit omuz kabuğu',(sg*.394,.001,1.524),(.352,.355,.297),cherry,a,61+sg,.23*sg)
        rod('Gölgeli üst kol',(sg*.399,-.013,1.473),(sg*.505,-.072,1.233),.097,.071,sage,a,8)
        e=j('Yazıt kumanda eli '+str(sg),(sg*.493,-.055,1.256),a);elbows.append(e)
        slab('Kalın pirinç bilekli uzun önkol',(sg*.551,-.164,1.111),(.204,.441,.213),copper,e,276+sg,.27*sg)
        slab('Oyuk seramik eldiven',(sg*.551,-.302,1.045),(.211,.192,.201),ivory,e,157+sg,.24*sg)
    # Three asymmetric book pages open independently around one keeper hand.
    book=j('Askıda mühür kitabı',(.585,-.363,1.393),elbows[1])
    plaque('Çatallı bakır kitap omurgası',(.585,-.404,1.452),[(-.058,-.225),(-.102,.154),(-.041,.292),(.086,.216),(.091,-.108),(.043,-.229)],.115,copper,book)
    pages=[]
    for i,sg in enumerate((-1,1)):
        cx=.585+sg*.047;p=j('Mühür kitabı kanadı '+str(i+1),(cx,-.399,1.46),book);pages.append(p)
        pattern=[(-.026,-.214),(-.022,.214),(.15,.173),(.255,.225),(.252,-.165),(.12,-.214)]
        if sg<0:pattern=[(-x,z) for x,z in pattern][::-1]
        plaque('Uçan mermer kitap kapağı',(cx,-.437,1.485),pattern,.113,ivory,p)
        for q in range(3):
            zz=1.438+q*.097;rod('Kabartmalı yazıt çizgisi',(cx+sg*.045,-.456,zz),(cx+sg*(.167+.013*q),-.458,zz+.027),.016,.013,teal if q==1 else cherry,p,5)
    seal=j('Ayrık rün kıvılcımı',(.627,-.408,1.93),book)
    ico('Parlak uçan yazıt kıvılcımı',(.627,-.408,1.93),(.097,.073,.117),teal,seal,1)
    return r,{'hip':hip,'body':body,'head':h,'tails':tails,'arms':arms,'elbows':elbows,'legs':legs,'feet':feet,'book':book,'pages':pages,'seal':seal},3.39
def setup_anim(role,v):
    r=v['root'];h=v['hip'];b=v['body'];m=v['head'];book=v['book'];seal=v['seal'];start=1;clips={}
    for act,n in {'idle':29,'walk':29,'attack':29,'hit':15,'death':29}.items():
        clips[act]=(start,n)
        for i in range(13):
            t=i/12;w=sin(math.tau*t);p=sin(math.pi*t);walk=w if act=='walk' else 0
            atk=p if act=='attack' else 0;hit=p if act=='hit' else 0;dead=t if act=='death' else 0
            f=start+round((n-1)*t)
            r.location=(.042*walk,-.158*atk+.095*hit,.057*abs(walk)-.38*dead)
            r.rotation_euler=(-.23*atk+.30*hit+.78*dead,.48*dead,.055*walk+.54*dead)
            h.rotation_euler=(.046*w,.12*walk,.11*walk)
            b.rotation_euler=(.041*w-.09*atk,.13*atk-.14*hit,.18*walk+.25*dead)
            m.rotation_euler=(.075*w+.13*hit,.10*atk,.042*walk)
            book.rotation_euler=(.16*w-.37*atk,.20*w+.68*atk,.46*dead)
            seal.scale=(1+.49*atk-.66*dead,)*3
            seal.rotation_euler=(.18*w,1.11*atk+.20*w,-.68*dead)
            for sg,l,ft,a,e,tails,pages in zip((-1,1),v['legs'],v['feet'],v['arms'],v['elbows'],v['tails'],v['pages']):
                l.rotation_euler=(.43*sg*walk-.14*atk+.21*dead,.15*sg*dead,.035*sg*walk)
                ft.rotation_euler=(-.31*abs(walk)+.35*dead,.04*sg*walk,0)
                a.rotation_euler=(-.27*sg*walk-.89*atk+.22*hit,.22*atk*sg,.29*atk*sg-.52*dead*sg)
                e.rotation_euler=(-.14*sg*walk-.42*atk+.49*dead,.24*atk,.22*atk*sg)
                tails.rotation_euler=(.16*sg*walk+.19*atk-.37*dead,.12*sg*walk,.045*sg*w)
                pages.rotation_euler=(-.09*w-.14*atk,.18*sg*w-.97*sg*atk,.25*sg*dead)
                for o in (l,ft,a,e,tails,pages):o.keyframe_insert(data_path='rotation_euler',frame=f)
            for o in (r,h,b,m,book,seal):o.keyframe_insert(data_path='rotation_euler',frame=f)
            r.keyframe_insert(data_path='location',frame=f);seal.keyframe_insert(data_path='scale',frame=f)
        start+=n+1
    return clips
render=base.split('def run(',1)[1].split("names=[(n,'npc')",1)[0]
render=render.replace("r,rig,orth=person(name) if role=='npc' else animal(name) if role in ('pet','wolf') else golem(name)","r,rig,orth=create(name)").replace(".56 if role in ('pet','wolf')","1.13 if role in ('pet','wolf')")
exec('def run('+render)
run('kule-run-askeri','wolf')
